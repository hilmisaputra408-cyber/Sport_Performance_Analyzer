# SPORT PERFORMANCE ANALYZER — Fitness & Kebugaran

Aplikasi pembelajaran untuk mencatat hasil tes kebugaran, melihat ringkasan, dan memantau perkembangan peserta.

## Cara menjalankan (Windows)

1. Instal Python 3.10 atau lebih baru dari https://www.python.org/downloads/
2. Ekstrak folder proyek.
3. Buka folder `Sport_Performance_Analyzer`.
4. Klik address bar File Explorer, ketik `cmd`, lalu tekan Enter.
5. Jalankan perintah berikut:

```bash
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Jika perintah `py` tidak tersedia, coba ganti `py` dengan `python`.

Aplikasi akan terbuka di browser, biasanya pada alamat `http://localhost:8501`.

## Fitur

- Dashboard ringkasan peserta dan hasil tes
- Input data peserta dan tes push-up, sit-up, squat, plank, serta lari
- Penyimpanan lokal menggunakan SQLite
- Riwayat, filter peserta, dan ekspor CSV
- Grafik perkembangan dan saran latihan umum

## Catatan akademik

Skor 0–100 pada versi ini adalah indeks ilustratif sederhana untuk demonstrasi, bukan standar medis atau norma kebugaran tervalidasi. Waktu lari hanya dapat dibandingkan jika jarak dan protokol tes sama. Untuk penilaian resmi, tetapkan protokol dan norma yang sesuai usia/jenis kelamin serta lakukan pengujian validitas dan reliabilitas.

Data disimpan di `sport_performance.db` dalam folder aplikasi.
