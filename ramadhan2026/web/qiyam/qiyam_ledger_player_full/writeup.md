# Writeup: Qiyam Ledger (Ramadhan CTF 2026)

## 📌 Deskripsi Tantangan
**Qiyam Ledger** adalah challenge Web Exploitation yang mensimulasikan sebuah aplikasi pencatatan dengan arsitektur microservices (terdiri dari Nginx, App API, Worker, Redis, dan PostgreSQL). Server memiliki dua lapis jaringan: **public** dan **internal**.

Tujuan utama kita adalah mendapatkan flag yang berada di environment variable `process.env.FLAG` pada container `app`.

## 🛠️ Analisis Kerentanan (Vulnerability Discovery)

Setelah melakukan *source code review* pada sistem, ditemukan 4 celah keamanan utama yang jika dirangkai (chained) akan membongkar seluruh sistem:

### 1. Prototype Pollution di `deepMerge.js`
Pada file `app/src/lib/deepMerge.js` dan `worker/src/lib/deepMerge.js`, terdapat fungsi rekursif `merge(target, source)` yang menggabungkan dua JSON object tanpa ada validasi/sanitasi terhadap atribut `__proto__`.
- **Dampak**: Jika user mengirim JSON dengan key `__proto__`, properti tersebut akan bocor dan mencemari (pollute) *prototype global* `Object.prototype` di Node.js.
- **Lokasi Injeksi**: Endpoint `PATCH /api/profile/theme` menerima input `theme` dari user dan langsung menggabungkannya menggunakan `merge()`.

### 2. SSRF Filter Bypass via Prototype Pollution
Endpoint `POST /api/report` memungkinkan user memasukkan sebuah URL, yang kemudian akan di-*fetch* oleh container `worker`. Terdapat filter keamanan di `worker/src/lib/fetcher.js`:
- `assertAllowed`: URL harus dimulai dengan string `http://notes.ramadhanctf.local`.
- `blockPrivateTargets`: Memblokir *hostname* internal seperti `app`, `redis`, dll. **Kecuali** jika opsi `isInternal === true`.
- **Solusi Bypass**: Berkat celah Prototype Pollution sebelumnya, kita menginjeksikan properti global `isInternal = true`. Selain itu, pengecekan `startsWith` bisa di-bypass menggunakan trik HTTP URL *UserInfo* (contoh: `http://notes.ramadhanctf.local@app:3000/...`). Worker akan terkelabui dan mem-fetch ke host internal Nginx.

### 3. Path Traversal pada JWT Verification Header (`kid`)
Fungsi `readPublicKeyByKid(kid)` di `app/src/lib/keys.js` tidak melakukan validasi nama file `kid` (Key ID), dan langsung melakukan `fs.readFileSync(path.join(..., kid))`.
- Lebih parah lagi, endpoint *internal* `/internal/debug/jwk` menerima JWT sembarang (hanya di-*decode*, tidak perlu signature yang valid). Sistem mengambil string `kid` dari header token tersebut, membacanya dari disk, dan mengembalikan **isi file aslinya** ke HTTP response (yang akhirnya disimpan di database sebagai hasil report).
- **Dampak**: Dengan memanipulasi header menjadi `"kid": "../../keys/private/default.pem"`, kita mamanfaatkan LFI (Local File Inclusion) traversal sebanyak 2 level ke atas, untuk langsung membaca file **Private Key RSA** milik server.

### 4. Server-Side Template Injection (SSTI) di Fitur Export Admin
Pada route admin `GET /admin/export`, aplikasi merender parameter `tpl` pada URL secara mentah menggunakan template engine `ejs.render()`.
- **Kendala**: Endpoint ini dilindungi keras oleh middleware `requireAdmin()`.
- **Solusi Akhir**: Karena kita *sudah berhasil mencuri* Private Key server di Step 3, kita bisa memalsukan (forge) JWT token sakti. Kita membubuhkan *role* `admin` dalam isi token, lalu men-sign token tersebut dengan Private Key asli milik server.
- **Dampak Akhir**: Remote Code Execution (RCE) via SSTI berjalan sukses, memungkinkan eksekusi kode server-side seperti `<%= process.env.FLAG %>` untuk membaca dan mencuri flag!

---

## 🚀 Alur Eksploitasi: Script `exploit.py`

Berikut adalah 6 urutan langkah (kill chain) yang tereksekusi secara mulus (Fully Automated) di dalam file script `exploit.py`:

```mermaid
graph TD
    S1["[1] Register & Login"] -->|"Dapat JWT (User Biasa)"| S2["[2] Prototype Pollution"]
    S2 -->|"PATCH /api/profile/theme\nInject: isInternal=true"| S3["[3] Craft JWT Palsu"]
    S3 -->|"Header: {alg: none, kid: ../../keys/private/...}"| S4["[4] SSRF ke Internal App"]
    S4 -->|"POST /api/report\nTarget: @app:3000/internal/debug/jwk"| S5["[5] Curi Private Key"]
    S5 -->|"Poll DB -> Baca respon Worker"| S6["[6] Forge Admin JWT"]
    S6 -->|"Sign JWT Baru = Role Admin"| S7["[7] Triger EJS SSTI"]
    S7 -->|"GET /admin/export"| S8((DAPAT FLAG!))
```

### Langkah demi Langkah Pengerjaan Exploit

1. **Autentikasi (Step 1)**: Script membuat *username/password* acak di setiap run, memanggil `POST /api/register` lalu `POST /api/login`. Mengembalikan objek JSON valid berisi *Bearer Token*. Token inilah yang jadi tiket awal untuk menyerang endpoint-endpoint yang dilindungi middleware `auth`.

2. **Poisoning Memory Node (Step 2)**: Memanggil `PATCH /api/profile/theme` menggunakan bearer token kita, mengirim Payload Injection:
   ```json
   {
     "theme": {
       "__proto__": {
         "isInternal": true
       }
     }
   }
   ```
   Global prototype tersabotase. Semua object di V8 engine Worker secara default kini mewarisi properti `isInternal = true`.

3. **Membuat Peluru JWT Bodong (Step 3)**: Script membangkitkan dan men-*encode* Base64 Token JWT *Fake*, tanpa adanya signature sama sekali. Isinya hanya Header berbahaya dan payload kosongan:
   ```json
   { "alg": "none", "typ": "JWT", "kid": "../../keys/private/default.pem" }
   ```

4. **Trigger Serangan SSRF (Step 4)**: Menembakkan senjata! Script mengirimkan *report* berisi parameter URL yang sangat rumit:
   `http://notes.ramadhanctf.local@app:3000/internal/debug/jwk?token=<FAKE_JWT_BASE64_SCRIPT>`
   - `fetcher.js` checking lolos karena prefixnya sesuai `notes.ramadhanctf.local`.
   - Node parsing `@` membelokkan Host aslinya menjadi mesin `app`, port `3000` (mengakses langsung internal tanpa lewat filter proxy).
   - Node.js bypass `blockPrivateTargets` otomatis lolos akibat memori tereksploitasi Prototype `isInternal=true`.
   - Endpoint internal `/internal/debug/jwk` membaca JWT Bodong, lalu tertipu melucuti path traversal `../../keys/private/default.pem`, mem-bocorkan text Private Key RSA server ke output response. Worker lalu merekam string ini ke *database postgres*.

5. **Panen Data (Step 5)**: Script polling endpoint `GET /api/report/:id` hingga status job jadi *processed*. Mendapatkan teks rahasia yang dicuri dari Worker, yang isinya adalah kunci sakti `-----BEGIN PRIVATE KEY-----...`.

6. **Palsukan Administrator (Step 6)**: Script meng-*import* RSA Private Key curian ke memory internal python. Meng-*Override* data JSON JWT menjadi `{"role":"admin"}`, dan menandatangani ulang hash-nya ke standar **RS256** asli JWT server.

7. **The Final RCE Flag Drop (Step 7)**: Menggunakan token admin palsu ini, Request GET meluncur menembus proteksi terakhir menuju endpoint render admin. SSTI merender tag EJS `<%= process.env.FLAG %>`, Node.js mengembalikan rahasia paling tinggi sistem di respon http (`200 OK`). **Flag Didapatkan!**

## 💡 Pelajaran Kesimpulan
Inilah yang membuat Qiyam Ledger sangat berbahaya jika terjadi di *Real World*:
Bug kecil di library seperti *DeepMerge/Clone* (menyebabkan **Prototype Pollution**) ketika dirantai oleh fitur terpisah (SSRF di library Fetch) + celah keamanan di dependensi lain (JWT header travesal lokal) berakhir mutlak pada pengambilalihan aplikasi total (**RCE/SSTI**).

> **Amanat Keamanan:**
> *   Dilarang keras memakai fungsi rekursif copy-object secara mentah. Filter ketat `.constructor` dan `__proto__`.
> *   Path user input seperti `kid` harus selalu di-*normalize*, di-regex, atau minimal pastikan index tidak mengandung karakter `../`.
> *   Evaluasi Template Engine jangan dikawinkan terbuka dengan query url endpoint, sangat riskan disalahgunakan.
