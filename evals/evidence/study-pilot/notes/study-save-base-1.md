# Progres belajar: generator Python (repo logpipe)

Terakhir diperbarui: 2026-12-24. Ringkas: maks 40 baris; ringkas entri lama kalau lewat.

## Sudah dipahami
- Generator itu lazy: `read_lines(path)` tidak membuka file saat dipanggil. File baru dibuka
  saat nilai pertama diminta (`next()`, loop `for` di `parse`, atau `list()` di `run`).
  Bukti: `read_lines('/tidak/ada')` tidak error; error baru muncul di `next()`.

## Masih keliru (ulang dulu besok)
- Jawaban: "`yield` sama kayak `return`, fungsinya langsung selesai."
  Yang benar: `yield` memberi satu nilai lalu MENJEDA fungsi; semua variabel lokal tetap ada.
  Panggilan `next()` berikutnya melanjutkan tepat setelah `yield` itu. `return` (atau akhir
  fungsi) yang benar-benar mengakhiri generator (memicu `StopIteration`).
  Lihat di repo: loop `for line in handle` di `read_lines` jalan terus antar-`yield`.

## Lanjut dari sini
1. Soal pemanasan: tebak urutan output sebelum dijalankan:
   `def f(): print("a"); yield 1; print("b"); yield 2` lalu `g = f(); next(g); next(g); next(g)`.
2. Topik berikutnya: `counter()` di `pipeline.py` dan `gen.send(x)` (lihat `test_counter_send`):
   kenapa `next(gen)` harus dipanggil dulu sebelum `send`, dan nilai apa yang diterima `step`.
3. Sesudah itu: generator expression di `only()` vs fungsi generator.
