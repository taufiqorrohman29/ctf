# Walkthrough: Waifu Shop (CBC Qual / Crypto)

Berikut adalah *writeup* lengkap mengenai pencarian celah keamanan hingga metode eksploitasi yang digunakan untuk menyelesaikan tantangan kriptografi CTF ini.

## 1. Analisa Awal (*Reconnaissance*)
Tantangan ini menyediakan *source code* backend berupa `app.py` yang ditulis dengan *framework* Flask. Pemeriksaan awal difokuskan pada apa yang menjadi kondisi akhir (*goal*) dan bagaimana sistem menghasilkan token bagi pembeli.

### Kondisi Kemenangan
Pada endpoint `/claim`, terdapat pengecekan berikut:
```python
if order_data.get('item') == 'celestial_waifu' and order_data.get('price') == '000000':
    return render_template('result.html', ok=True, title='Preorder secured', message=FLAG)
```
Untuk mendapatkan bendera (`FLAG`), kita harus melakukan *HTTP POST* ke `/claim` menggunakan *forged token* yang berisi `item` dengan nilai `celestial_waifu` dan `price` dengan nilai `000000`.

Masalahnya, kita tidak bisa langsung meminta *server* untuk membuatkan token tersebut karena pemeriksaan *preorder closed* dan status barang `available: False`. Kita hanya bisa memesan barang reguler dari `/order` seperti `enterprise_gold`.

## 2. Analisa Celah Keamanan (*Vulnerability*)
Fokus beralih kepada bagaimana aplikasi mengenkripsi *order* tersebut:

```python
KEY = os.urandom(16)
NONCE = os.urandom(8)

def crypt(data):
    cipher = AES.new(KEY, AES.MODE_CTR, nonce=NONCE)
    return cipher.encrypt(data)
```

**Identifikasi Vulnerability: Fixed Nonce dalam AES-CTR (Keystream Reuse)**
Kunci (`KEY`) dan `NONCE` diciptakan secara acak ketika *server* baru dinyalakan. Namun, variabel ini bersifat global dan **berulang kali digunakan (reused)** setiap kali fungsi `crypt()` dipanggil untuk mengenkripsi sebuah token *order*.

Mode AES-CTR mengubah *block cipher* (AES) menjadi *stream cipher*. Enkripsinya bekerja dengan menghasilkan aliran data (*Keystream*) yang kemudian saling di-XOR ($\oplus$) dengan data asli (*Plaintext*):
> $Ciphertext = Plaintext \oplus Keystream$

Karena `KEY` dan `NONCE` bersifat statis menyertai inisiasi algoritma AES setiap pemanggilan fungsi tanpa peningkatan *Counter* secara internal (dimulai selalu dari blok 0 yang sama), sistem secara tidak sengaja memproduksi *Keystream* yang **selalu sama persis** untuk setiap enkripsi pesanan!

## 3. Metode Eksploitasi
Keystream konstan menyebabkan enkripsi menjadi sangat rentan jika kita mengetahui format *plaintext* dari *ciphertext* mana pun yang dihasilkan *server* (dikenal sebagai *Known-Plaintext Attack*).

### Langkah 1: Mendapatkan Ciphertext Valid
Kita *request* kepada server untuk membuatkan pesanan yang legal, misalnya `enterprise_gold`. Server akan menjawab dengan sebuah Token dalam format Base64 url-safe.

### Langkah 2: Mengkalkulasi Plaintext Terekspos
Kita tahu bahwasanya fungsi `encode_order(fields)` akan menghasilkan rentetan string *URL-encoded query parameter* konstan:
```python
# Plaintext pesanan "enterprise_gold" yang dihasilkan di sisi server:
"item=enterprise_gold&price=004800&buyer=guest&ship=standard"
```

### Langkah 3: Ekstraksi Keystream
Dari dasar matematika operasi bitwise XOR, jika:
> $C = P \oplus K$
maka:
> $K = P \oplus C$

Dengan informasi tersebut, kita bisa membalik hitungan dengan cara mengambil Token dari server (di-`decode` terlebih dahulu dari Base64), lalu *XOR*-kan hasil *Ciphertext* rahasia tersebut dengan *Plaintext* string di Langkah 2. Hasilnya, kita mencuri sebagian isi panjang *Keystream* rahasia *server*!

### Langkah 4: Forging Pesanan (Data Manipulation)
Setelah *Keystream* bocor ke tangan kita, kita buat *Plaintext* bajakan yang isinya mengejar instruksi kondisi Flag pada tahapan 1:
```python
Target_Plaintext = "item=celestial_waifu&price=000000"
```
Cukup XOR target pesanan jahat ini dengan *Keystream* milik server:
> $Forged\_Ciphertext = Target\_Plaintext \oplus Keystream$

### Langkah 5: *Claim Flag*
Terakhir, *encode* `$Forged_Ciphertext$` kembali ke dalam Base64, dan tembak ke endpoint `/claim` melalui metode POST (`order_token`). Server akan mengoperasikan `dekripsi` (yang di mode CTR sebenarnya hanyalah XOR) dan *Parsed_QS* membaca param `item` dan `price` milik kita yang sah di mata *server*, dan mengeluarkan `FLAG`.

## 4. Kesimpulan (*Proof of Concept*)
Skrip *exploit* lengkap dituang dalam `solve.py`. Poin teknis minor lain seperti *padding* ditangani dan untuk SSL Traefik yang kurang *valid* bisa diakali dengan `verify=False` menggunakan module `requests`. Ini membuktikan bahwasanya dalam operasi kriptografi AES CTR, rotasi acak setiap nilai Inisiasi (*Nonce/IV*) per request secara ketat diwajibkan.
