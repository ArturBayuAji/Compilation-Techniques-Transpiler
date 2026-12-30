# Phase 1 — R-Like Script Lexical Analyzer

## Tujuan

Membangun lexical analyzer untuk subset R-Like Script menggunakan Python dan PLY (`ply.lex`). Program membaca source code contoh, mengenali lexeme berdasarkan Regular Expression, lalu menghasilkan token.

## Program

| File | Cakupan |
|---|---|
| `01_simple_statement.py` | Pemanggilan fungsi sederhana, identifier, string, dan tanda kurung. |
| `02_arithmetic_expression.py` | Assignment, integer, operasi penjumlahan/pembagian, string, dan pemanggilan `cat()`. |
| `03_conditional_if_block.py` | Keyword `if`/`else`, comparison, braces, assignment, dan statement dalam block. |
| `04_simple_looping_if_block.py` | Keyword `while`, comparison `<=`/`!=`, modulo `%%`, serta conditional IF di dalam loop. |

## Setup

Dari root repository, aktifkan virtual environment dan pasang dependency:

```powershell
python -m pip install -r requirements.txt
```

Dependency Phase 1 adalah `ply==3.11`.

## Menjalankan Program

Semua perintah dijalankan dari root repository:

```powershell
python .\phase1-lexical-analyzer\01_simple_statement.py
python .\phase1-lexical-analyzer\02_arithmetic_expression.py
python .\phase1-lexical-analyzer\03_conditional_if_block.py
python .\phase1-lexical-analyzer\04_simple_looping_if_block.py
```

## Bentuk Output

Setiap program menampilkan:

- Source code yang sedang dianalisis.
- Daftar token yang dihasilkan.
- `Token`: nama kategori token.
- `Value`: nilai lexeme yang ditemukan (angka telah dikonversi ke integer pada aturan `NUMBER`).
- `Line`: nomor baris tempat token ditemukan.

## Batasan

Lexer hanya melakukan lexical analysis. Ia tidak menjalankan program, menghitung hasil ekspresi, atau memvalidasi seluruh struktur sintaksis. Nama fungsi seperti `cat` diperlakukan sebagai `ID` pada subset yang dibuat.
