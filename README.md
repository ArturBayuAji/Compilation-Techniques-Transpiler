# Compilation Techniques — R-Like Language Toolchain

Repository ini berisi dua tahap proyek mata kuliah **Compilation Techniques**. Kedua tahap menggunakan subset bahasa R-like yang ditentukan dalam contoh tugas, tetapi memiliki fungsi yang berbeda:

1. **Phase 1 — R-Like Script Lexical Analyzer**: membaca source code R-like dan menghasilkan token menggunakan Python PLY (`ply.lex`).
2. **Phase 2 — Python to R-Like Script Transpiler**: menerjemahkan subset source code Python menjadi R-like Script menggunakan Python Abstract Syntax Tree (AST). Empat program tersedia sebagai modul terpisah dan melalui antarmuka web Streamlit.

Phase 1 dipertahankan sebagai baseline yang terpisah. Phase 2 menggunakan AST untuk melakukan source-to-source translation dan tidak mengubah implementasi Phase 1.

## Repository structure

```text
Compilation-Techniques-Transpiler/
├── .gitignore
├── README.md
├── requirements.txt                  # Dependency Phase 1: PLY
├── docs/
│   ├── git-workflow.md
│   ├── phase1/
│   │   └── README.md
│   └── phase2/
│       └── phase2-specification.md
├── phase1-lexical-analyzer/
│   ├── README.md
│   ├── 01_simple_statement.py
│   ├── 02_arithmetic_expression.py
│   ├── 03_conditional_if_block.py
│   └── 04_simple_looping_if_block.py
└── phase2-python-to-r-like-transpiler/
    ├── README.md
    ├── requirements.txt              # Dependency Phase 2: Streamlit
    ├── streamlit_app.py
    ├── 01_simple_statement.py
    ├── 02_arithmetic_expression.py
    ├── 03_conditional_if_block.py
    └── 04_looping_if_block.py
```

## Requirements

- Python 3.11 or newer is recommended for the project environment.
- `pip` for installing Python packages.
- Phase 1 uses `ply==3.11` from the root `requirements.txt`.
- Phase 2 uses the Python standard library `ast` and Streamlit from `phase2-python-to-r-like-transpiler/requirements.txt`.

## Setup — Windows PowerShell

Run these commands from the repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -r .\phase2-python-to-r-like-transpiler\requirements.txt
```

If the Python Launcher (`py`) is unavailable, use a `python` executable that points to Python 3.11 or newer:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -r .\phase2-python-to-r-like-transpiler\requirements.txt
```

## Phase 1 — R-Like Script Lexical Analyzer

Run each lexer from the repository root:

```powershell
python .\phase1-lexical-analyzer\01_simple_statement.py
python .\phase1-lexical-analyzer\02_arithmetic_expression.py
python .\phase1-lexical-analyzer\03_conditional_if_block.py
python .\phase1-lexical-analyzer\04_simple_looping_if_block.py
```

Phase 1 performs lexical analysis for the R-like subset used in the four assignment examples. It identifies tokens such as identifiers, numbers, strings, keywords, operators, delimiters, and newlines, and reports lexical errors. It does not execute the R-like source or perform full syntactic/semantic validation.

See [`phase1-lexical-analyzer/README.md`](phase1-lexical-analyzer/README.md) and [`docs/phase1/README.md`](docs/phase1/README.md) for Phase 1 details.

## Phase 2 — Python to R-Like Script Transpiler

Phase 2 translates four supported categories of Python source code:

| Program | Supported scope |
|---|---|
| 01 — Simple Statement | Standalone `print()` with zero or one string-literal argument |
| 02 — Arithmetic Expression | Single-variable assignment, numeric addition and division, and `print()` with multiple arguments |
| 03 — Conditional IF with Block | Assignment, supported single-comparison conditions, `if`/optional `else`, and `print()` |
| 04 — Looping with Conditional IF Block | `for` with `range(start, stop)` using integer literals and default step 1, modulo, nested `if`/`else`, and `print(end=...)` |

The transpilers use `ast.parse()` and AST node visitors. Each program is maintained as a separate Python file with its own sample inputs and test runner. Syntax outside the defined subset is reported as an error rather than silently ignored.

### Run individual program tests

```powershell
python .\phase2-python-to-r-like-transpiler\01_simple_statement.py
python .\phase2-python-to-r-like-transpiler\02_arithmetic_expression.py
python .\phase2-python-to-r-like-transpiler\03_conditional_if_block.py
python .\phase2-python-to-r-like-transpiler\04_looping_if_block.py
```

### Run integration tests

```powershell
python .\phase2-python-to-r-like-transpiler\streamlit_app.py --test
```

The integration smoke tests verify that the application can load and invoke each of the four transpiler modules.

### Launch the Streamlit web interface

```powershell
python -m streamlit run .\phase2-python-to-r-like-transpiler\streamlit_app.py
```

Open the local URL printed in the terminal. Select one of the four programs, enter or edit Python source code, and choose **Transpile to R-Like**. The generated output can be copied from the code panel or downloaded as an `.R` file. Press `Ctrl+C` in the terminal to stop the application.

**Important:** The application translates source code only. It does not execute the input Python program or the generated R-like program. Each program supports a defined subset of Python syntax; consult [`phase2-python-to-r-like-transpiler/README.md`](phase2-python-to-r-like-transpiler/README.md) and [`docs/phase2/phase2-specification.md`](docs/phase2/phase2-specification.md) for details.

## Git workflow

Branching, commit conventions, Phase 1 tag information, and push instructions are documented in [`docs/git-workflow.md`](docs/git-workflow.md).
