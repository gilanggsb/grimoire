# Progres belajar: generator Python (repo logpipe)

Terakhir: 2026-12-24. Simpan file ini pendek (maks ~40 baris); ringkas bagian lama kalau sudah paham.

## Sudah paham
- Generator itu lazy. `read_lines(path)` belum membuka file waktu dipanggil; file baru dibuka dan dibaca saat ada yang minta nilai pertama (`next()`, loop `for` di `parse`, atau `list()` di `run`). Bukti: `read_lines('/tidak-ada')` tidak error, baru error di `next()`.

## Perlu diluruskan
- Jawaban lama: "`yield` sama dengan `return`, fungsi langsung selesai." Belum tepat.
  - `return` mengakhiri fungsi. `yield` hanya menjeda: nilai dikirim keluar, variabel lokal tetap disimpan, dan fungsi lanjut dari baris setelah `yield` pada `next()` berikutnya.
  - Bukti di repo: `counter()` memakai `yield` di dalam `while True`. Kalau `yield` = `return`, `total` tidak akan bisa naik ke 5 lalu 6 (lihat `test_counter_send`).

## Lanjut besok
1. Cek ulang soal `yield`: tebak urutan output `next(c)`, `c.send(5)`, `next(c)` pada `counter()` sebelum menjalankannya.
2. Lalu: `.send()` (nilai `step` datang dari mana?) dan beda generator expression di `only()` dengan fungsi generator.
3. Setelah itu: kapan file di `read_lines` ditutup (`with` + generator selesai atau `close()`).
