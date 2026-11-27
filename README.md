# Jadwal & Asisten Premier League (2026/27)

## Masalah yang diselesaikan
Mempermudah pengguna melihat jadwal pertandingan Premier League musim 2026/27 per ronde dan per klub melalui tampilan kartu dua kolom berlogo klub, serta menjawab pertanyaan jadwal dan aturan dasar laga secara cepat berbasis data jadwal dan FAQ melalui antarmuka Streamlit dan Groq API.

## Dataset
Sumber: [Isi sumber dataset terbuka jadwal Premier League 2026/27]
Lisensi: [Isi lisensi dataset, mis. Open Data / CC BY 4.0 / Sesuai sumber]
Jumlah data: [Isi jumlah baris/pertandingan di file jadwal, mis. 380 pertandingan]

## Metode
Retrieval-Augmented Generation (RAG) berbasis pencocokan kata kunci/ronde/klub atas data jadwal dan 9 topik FAQ acuan, dipadukan dengan deteksi model aktif otomatis via endpoint `/openai/v1/models` Groq API (dengan fallback konteks lokal jika API tidak tersedia) dan antarmuka web Streamlit.

## Hasil & evaluasi
Aplikasi berjalan menampilkan kartu jadwal dua kolom, metrik ringkasan laga, filter nama klub di sidebar, dan fitur tanya jawab asisten. Verifikasi dilakukan melalui uji kasus:
- Pencarian nama klub di sidebar menyaring laga terkait klub tersebut.
- Pertanyaan ronde/matchday atau klub pada asisten mengambil baris jadwal yang sesuai tanpa mengarang skor pada laga berstatus Scheduled.
- Pertanyaan di luar data dijawab sesuai keterbatasan konteks yang tersedia.

## Cara menjalankan
streamlit run app.py

## Refleksi singkat
Berhasil menyusun antarmuka jadwal dua kolom, filter klub, serta asisten tanya jawab berbasis konteks jadwal dan model aktif Groq. Keterbatasannya terletak pada ketergantungan koneksi internet/API untuk respons LLM serta kelengkapan data skor aktual pada dataset. Rencana perbaikannya adalah memperkaya fitur pencarian (seperti filter tanggal atau status laga) dan menambahkan pengujian kasus yang lebih luas.
