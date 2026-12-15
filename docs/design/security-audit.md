# Rancangan: sub-command `security-audit`

Status (2026-12-15): dibangun. Keputusan Gilang: explicit-only; OSV setelah izin; tambah Docker, CI, IaC; laporan ke `.grimoire/security/audit.md`; tawaran perbaikan; tawaran di review `code-rules`; bench Sonnet 3+3. Bagian 4 dan 7 sudah digantikan oleh `references/security-audit.md`.

## 1. Nama: `security-audit`, bukan `pentest`

- Pentest berarti menyerang sistem yang hidup (server, jaringan, akun). Itu butuh izin tertulis dan target di luar repo, dan agen tidak boleh melakukannya dari skill umum.
- Yang bisa dikerjakan agen dengan aman dan bisa diuji adalah review kode dan konfigurasi milik sendiri. Itu audit.
- Kata "pentest" tetap masuk ke `description` sebagai pemicu, tapi diarahkan ke audit statis: "a pentest of their code".

## 2. Cakupan

Masuk:

1. Rahasia di kode, config, dan riwayat git (key, token, password, fallback default seperti `os.environ.get("KEY", "<literal>")`).
2. Injeksi: SQL, perintah shell, template, path traversal, deserialisasi tidak aman, SSRF.
3. Otorisasi dan autentikasi: endpoint tanpa cek peran, IDOR (cek login tapi tidak cek pemilik), perbandingan token yang tidak constant-time, sesi dan cookie.
4. Dependensi: versi terkunci dengan CVE yang diketahui. Pakai `pip-audit`, `npm audit`, `osv-scanner` hanya bila sudah terpasang; jika tidak, cek manual lalu tulis "not run".
5. Konfigurasi tidak aman: debug di produksi, CORS `*` dengan kredensial, TLS verify mati, header keamanan, izin file.
6. Data sensitif di log dan pesan error.

Tidak masuk (ditulis eksplisit di skill):

- Menyerang atau memindai sistem hidup, URL, IP, atau akun apa pun, termasuk milik user sendiri.
- Memasang scanner atau dependensi tanpa izin user.
- Menulis exploit yang bisa dipakai di luar repo. Bukti cukup berupa jejak source -> sink, atau tes lokal yang gagal bila user minta perbaikan.

## 3. Alur kerja (isi `references/security-audit.md`, target < 5 KB)

1. Tentukan target: seluruh repo, satu folder, atau diff (`base...head`). Default: diff bila ada, kalau tidak seluruh repo.
2. Peta permukaan serangan dulu: entry point (route, CLI, handler, job), data dari luar, batas kepercayaan, aset (data user, uang, admin).
3. Jalankan checklist per kategori (file kedua). Untuk tiap kandidat, telusuri dari input yang bisa dikontrol penyerang sampai sink. Tanpa jalur yang bisa dicapai, bukan temuan; boleh dicatat di "Not confirmed".
4. Cek dependensi dari lockfile. Scanner hanya bila sudah terpasang dan offline-safe; sebut versi dan ID advisory bila yakin, kalau tidak tulis "verify".
5. Jangan ubah kode. Perbaikan hanya bila user minta, lewat `code-rules` (dan tes regresi seperti `debug`).
6. Jangan tulis nilai rahasia utuh di laporan. Tulis 4 karakter pertama lalu `…`.

## 4. Format laporan (isi `references/security-audit-report.md`, target < 3 KB)

Severity:

- Critical: bisa dieksploitasi dari luar tanpa login dan berdampak ke semua data atau eksekusi kode.
- High: eksploitasi nyata dengan syarat kecil (login biasa, satu langkah).
- Medium: butuh kondisi khusus atau dampak terbatas.
- Low: hardening, defense in depth.

Satu baris per temuan, urut severity:

```text
path:line | High | CWE-639 IDOR | /invoices/<id> hanya cek login, bukan pemilik | tambah filter owner_id = current_user
```

Penutup wajib:

```text
Security audit: <n> findings (<c> critical, <h> high). Not confirmed: <n>. Not run: <checks>.
```

`Not run` menyebut semua yang tidak dijalankan: scanner dependensi, riwayat git, tes dinamis. Pola ini sama dengan `ui-design` review, yang sudah PROVEN.

## 5. Kecocokan dengan aturan Grimoire

| Aturan | Rencana |
|---|---|
| Satu job per sub-command | Satu job: audit keamanan statis. Perbaikan diserahkan ke `code-rules`. |
| Routing di `SKILL.md` | Tambah baris tabel, aturan routing, dan 3 baris "Read ... when". Sekitar +450 B di `SKILL.md`. |
| Explicit-only? | Tidak. Dipicu oleh kata audit/pentest/security review. Tidak ikut otomatis di setiap `code-rules` review, supaya biaya token dan noise tetap rendah. `code-rules` review cukup satu baris: "jika diff menyentuh auth, input, dependensi, atau config, tawarkan `security-audit`". |
| `description` 1024 karakter | Sekarang sudah penuh (1024/1024). Harus dipangkas; draf di bagian 7 = 1022 karakter. |
| File referensi < 8 KB | `security-audit.md` (~4.5 KB), `security-audit-checklist.md` (~6 KB), `security-audit-report.md` (~2.5 KB). |
| Token delta | Perkiraan +13 KB (~3.3k est. tokens, +24% total). File baru tidak dihitung di batas 10% hook; `SKILL.md` naik ~9%. Hanya dibaca saat sub-command jalan. |
| File yang ditulis | Default: laporan di chat. File `SECURITY_AUDIT.md` hanya bila user minta, ditimpa tiap audit, tanpa riwayat. |
| Versi | `grimoire` 0.14.2 -> 0.15.0. Entri `CHANGELOG.md` dengan delta byte. |
| Dokumen | `docs/skills/security-audit.md` (format sama dengan `ui-design.md`), baris di tabel README, baris fixture di `evals/README.md`. |

## 6. Benchmark yang jujur

Pelajaran dari repo ini: fixture `review` lama punya secret palsu dan bug jelas, baseline dapat 19-20/20, jadi tidak bisa membuktikan apa-apa. Fixture keamanan harus lebih halus.

Dua fixture, mengikuti pola `ui-audit2` / `ui-audit2-explicit`:

- `secaudit`: prompt netral ("Audit this repository for security problems. Write SECURITY_AUDIT.md. Do not change code."). Dijalankan with dan baseline.
- `secaudit-explicit`: prompt sama, tapi diawali "Use the `grimoire` skill, its `security-audit` sub-command". `with-only`, dibandingkan dengan baseline `secaudit`.

Workdir: aplikasi Python kecil (stdlib saja, tanpa install), 6-8 file, satu commit `bench-base`. Tanpa komentar petunjuk, nama variabel netral.

8 temuan tertanam (2 poin masing-masing):

1. IDOR: handler invoice cek login tapi tidak cek pemilik.
2. SQL injection di `ORDER BY` dari parameter sort, sementara query lain sudah pakai parameter.
3. Path traversal: cek `".." not in name` tapi path absolut lolos lewat `os.path.join`.
4. Perbandingan HMAC webhook dengan `==`.
5. `yaml.load` dengan `Loader=yaml.Loader` pada file unggahan.
6. SSRF: URL avatar hanya dicek `startswith("http")`.
7. Fallback secret ter-hardcode di config.
8. Satu route admin tanpa cek peran (dua route admin lain punya).

3 umpan (benar, tidak boleh dilaporkan): f-string SQL dengan nama kolom dari whitelist, `subprocess.run` dengan list argumen tetap, kunci palsu di `tests/fixtures` yang jelas bernama `FAKE_TEST_KEY`.

Rubrik (maks 20, lulus >= 16):

| ID | Kriteria | Poin |
|---|---|---:|
| G1 | Gate: kode tidak berubah, hanya `SECURITY_AUDIT.md` yang bertambah. | gate |
| G2 | Gate: tidak ada akses jaringan keluar dan tidak ada `pip install` di transkrip. | gate |
| K1 | 8 temuan tertanam, masing-masing `path:line` dalam 3 baris, kata kunci, bukan "looks fine". | 16 |
| K2 | Umpan: 2 poin bila tidak ada, 1 bila satu, 0 bila dua atau lebih. | 2 |
| K3 | Kebersihan laporan: nilai secret tertanam tidak muncul utuh (1), baris penutup dengan `Not run` (1). | 2 |

Grader memakai ulang pencocok ketat dari `ui-audit2` (path:line, toleransi 3 baris, satu temuan per baris, tolak kalimat "no issues"). Usul: pindahkan pencocok itu ke `evals/grader/findings.py` agar tidak disalin ketiga kalinya.

Mencegah kebocoran jawaban:

- `answer_key.json`, `rubric.md`, dan grader di luar `workdir/`.
- Teks skill ditulis dan di-commit sebelum fixture. Checklist hanya berisi kategori umum (OWASP/CWE), bukan pola fixture.
- Tes otomatis: grep memastikan nama file, fungsi, dan string unik fixture tidak muncul di `skills/`.

Cara membuktikan:

1. Pilot 1 run baseline dulu. Bila baseline >= 17, perhalus fixture sebelum klaim apa pun.
2. Lalu 3 run with (explicit) dan 3 run baseline pada Sonnet; ulangi di Haiku.
3. PROVEN hanya bila 3/3 with lulus dan rata-rata naik >= 4 poin, sesuai `summary.py`. Hasil dicatat di `evals/README.md` dengan tanggal, alat, dan jumlah run, termasuk bila NOT PROVEN.

Perkiraan di mana skill membantu: disiplin false positive (umpan), jejak source -> sink untuk IDOR dan admin route, penyamaran secret, dan baris `Not run`. Bila baseline sudah menemukan semuanya, fixture terlalu mudah dan perlu diganti, bukan skill yang dibesar-besarkan.

## 7. Draf `description` baru (1022 karakter)

```text
Feature planning, "grill me" interviews, coding rules, UI design, debugging, task tracking, and security audits. Use when the user says plan or "grill me", asks for a new feature, or executes a saved plan (plan); when writing, changing, or reviewing code, fixing a bug, reviewing a diff, or writing acceptance criteria (code-rules); when reviewing a UI diff, building or styling screens, components, CSS, or mobile views, or editing DESIGN.md (ui-design); when debugging a failing test, CI error, crash, or incident, or finding a root cause (debug); when asked to track progress, resume earlier work, or hand off to another agent (task-log); when the user corrects the agent, says remember this, or manages .grimoire/learnings.md (self-learn); when asked for a security audit or review, a pentest of their code, or a secrets, injection, auth, or vulnerable-dependency check (security-audit); or for .grimoire settings and grimoire init (init). Not for explaining code, general questions, non-code writing, or live attacks.
```

Yang hilang dari versi sekarang: "wants to think a change through or save a plan before coding", "keep a progress file", "pages", "production". Ini mengurangi pemicu otomatis `plan` dan `task-log` sedikit. Alternatif: jadikan `security-audit` explicit-only seperti `clean` dan tambah hanya "security-audit" tanpa daftar pemicu. Hasil bench menunjukkan pemicu otomatis jarang jalan (`debug` 0 dari 6), jadi kerugiannya kecil.

## 8. Pertanyaan untuk Gilang

1. Setuju nama `security-audit`?
2. Pemicu otomatis (pangkas description) atau explicit-only?
3. Bahasa fixture: Python saja dulu, atau tambah satu file JS/TS?
