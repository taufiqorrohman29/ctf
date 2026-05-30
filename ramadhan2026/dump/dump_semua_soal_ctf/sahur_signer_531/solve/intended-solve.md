# Intended Solve - Sahur Signer

## 1) Data yang Didapat dari Service

Untuk setiap query signature:

- `h = H(m)`
- `r, s` signature ECDSA
- `hint = k >> b` dengan `b = tail_bits`

Nonce asli:

- `k = (hint << b) + e`
- `0 <= e < 2^b`

## 2) Turunan Persamaan

Dari ECDSA:

- `s = k^{-1}(h + d*r) mod n`

Kalikan `s^{-1}`:

- `k = h*s^{-1} + d*r*s^{-1} mod n`

Definisikan:

- `t = r*s^{-1} mod n`
- `u = (hint << b) - h*s^{-1} mod n`

Maka:

- `t*d - u = e (mod n)` dengan `e` kecil.

Untuk banyak signature, kita punya sistem HNP.

## 3) Bentuk Lattice

Susun vektor:

- `t = (t1, t2, ..., tm)`
- `u = (u1, u2, ..., um)`

Lattice:

- `L = { n*q + d*t | q in Z^m, d in Z }`

Artinya ada vektor lattice yang sangat dekat ke `u`, karena:

- `n*q + d*t - u = e`

dan `e` kecil di semua koordinat.

## 4) Solusi Praktis

1. Bangun generator row-lattice ukuran `(m+1) x m`:
   - `m` baris diagonal `n`
   - 1 baris terakhir berisi `t_i`
2. Ambil basis persegi via `hermite_form`.
3. Lakukan `LLL`.
4. Jalankan `CVP.closest_vector` ke target `u`.
5. Dari vektor terdekat `v`, recover kandidat:
   - `d_i = v_i * t_i^{-1} mod n`
6. Voting mayoritas kandidat, lalu validasi ulang ke semua signature.

## 5) Kenapa Ini Medium

- Peserta harus paham transformasi ECDSA -> HNP.
- Harus implementasi lattice CVP (bukan brute force).
- Harus ambil data real-time dari service remote (otomasi disarankan).

## 6) Toolchain Intended

- `SageMath` untuk aritmetika modular + matrix/HNF
- `fpylll` untuk LLL/CVP
- socket Python standar untuk remote I/O (`nc`-style interaction)

File solver referensi: `solve/solve.sage`.
