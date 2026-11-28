# API Rental Kendaraan

REST API sederhana (Python + Flask) untuk mengelola penyewaan motor dan mobil.
Data disimpan sementara di memori, sehingga kembali ke awal saat aplikasi dimulai ulang.

## Identitas
- Nama : (isi)
- NIM  : (isi)
- Kelas: (isi)
- Repositori: (isi link)
- Video: (isi link Google Drive)

## Menjalankan dengan Docker
    docker build -t rental-api .
    docker run --rm -p 5000:5000 rental-api

## Endpoint
| Method | URL | Body JSON |
|---|---|---|
| GET | /vehicles (opsional ?available=true) | - |
| GET | /vehicles/{id} | - |
| POST | /vehicles | {"type": "motor", "name": "...", "plate": "...", "daily_rate": 80000} |
| PUT | /vehicles/{id}/rent | {"renter": "...", "days": 3} |
| PUT | /vehicles/{id}/return | - |
| DELETE | /vehicles/{id} | - |

## Aturan biaya
Biaya = tarif harian x jumlah hari. Mobil mendapat diskon 10% untuk sewa 7 hari atau lebih.

## Kode error
400 input salah, 404 tidak ditemukan, 405 method salah, 409 data bentrok, 500 kesalahan server.
