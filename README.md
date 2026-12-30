# Compilation Techniques — R-Like Language Toolchain

Repository ini mendokumentasikan dua tahap proyek mata kuliah **Compilation Techniques**:

1. **Phase 1 — R-Like Script Lexical Analyzer**: mengenali dan menghasilkan token dari empat contoh source code R-Like Script menggunakan Python PLY (`ply.lex`). Tahap ini telah selesai.
2. **Phase 2 — Python to R-Like Script Transpiler**: menerjemahkan empat kategori source code Python menjadi R-Like Script. Tahap ini akan dikembangkan setelah baseline Phase 1 didokumentasikan.

Phase 1 dan Phase 2 berada dalam satu repository karena keduanya menangani subset bahasa target R-Like dan empat bentuk program yang sama. Implementasinya tetap dipisahkan agar perubahan Phase 2 tidak mengubah artefak Phase 1 yang telah selesai.

## Repository Structure

```text
Compilation-Techniques-Transpiler/
├── .gitignore
├── README.md
├── requirements.txt
├── docs/
│   └── git-workflow.md
├── phase1-lexical-analyzer/
│   ├── README.md
│   ├── 01_simple_statement.py
│   ├── 02_arithmetic_expression.py
│   ├── 03_conditional_if_block.py
│   └── 04_simple_looping_if_block.py
└── phase2-python-to-r-like-transpiler/
    └── README.md
```

## Requirements

- Python 3.11.x (lingkungan pengembangan Phase 1)
- pip
- PLY 3.11 (untuk Phase 1)

Phase 2 direncanakan menggunakan Python standard library `ast` untuk membaca Python Abstract Syntax Tree. Dependensi tambahan, apabila diperlukan, akan dicantumkan saat implementasinya ditetapkan.

## Setup — Windows PowerShell

Buka terminal pada folder repository, kemudian jalankan:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Jika Python Launcher `py` tidak tersedia, gunakan `python` yang mengarah ke Python 3.11:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run Phase 1

Jalankan dari root repository:

```powershell
python .\phase1-lexical-analyzer\01_simple_statement.py
python .\phase1-lexical-analyzer\02_arithmetic_expression.py
python .\phase1-lexical-analyzer\03_conditional_if_block.py
python .\phase1-lexical-analyzer\04_simple_looping_if_block.py
```

Setiap program menampilkan source code dan token yang dihasilkan, termasuk jenis token, nilai/lexeme, serta nomor baris.

## Phase 1 Scope

Phase 1 menyediakan lexical analyzer untuk subset R-Like Script yang digunakan dalam empat contoh tugas:

- Simple Statement
- Simple Arithmetic Expression
- Simple Conditional IF with Block
- Simple Looping with Conditional IF Block

Lexer mengenali kategori seperti identifier, number, string, keyword, operator, delimiter, dan newline. Lexer juga mengabaikan komentar dan whitespace tertentu serta menangani lexical error sederhana.

**Batasan:** Phase 1 melakukan lexical analysis saja. Program ini tidak mengeksekusi R-Like Script dan tidak memvalidasi keseluruhan grammar seperti parser.

Detail tiap program dan cara menjalankannya ada di [`phase1-lexical-analyzer/README.md`](phase1-lexical-analyzer/README.md).

## Phase 2 Scope (Planned)

Phase 2 akan menerima source code Python dan menghasilkan R-Like Script untuk empat kategori program yang ditentukan dalam Project 2. Rencana pendekatan awal adalah membaca source Python dengan `ast.parse()` dan mengunjungi node AST menggunakan `ast.NodeVisitor`, kemudian membangkitkan source code R-Like.

Phase 1 tetap disimpan sebagai baseline. Lexer Phase 1 berpotensi digunakan sebagai pemeriksaan token terhadap output R-Like dari Phase 2, tetapi transpiler dan lexer akan tetap menjadi komponen yang terpisah.

Lihat [`phase2-python-to-r-like-transpiler/README.md`](phase2-python-to-r-like-transpiler/README.md) untuk ringkasan ruang lingkup dan hal yang perlu dipastikan sebelum implementasi.

## Git Workflow

Panduan branch, commit, tag Phase 1, dan push ke GitHub tersedia di [`docs/git-workflow.md`](docs/git-workflow.md).
