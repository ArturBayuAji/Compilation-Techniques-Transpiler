# Phase 2 — Python to R-Like Script Transpiler

Phase 2 implements an AST-based source-to-source transpiler from a supported subset of Python into the R-like scripting syntax required by Compilation Techniques Project 2. The four program implementations are kept in separate files and are also available through one Streamlit web interface.

## Project structure

```text
phase2-python-to-r-like-transpiler/
├── README.md
├── requirements.txt
├── streamlit_app.py
├── 01_simple_statement.py
├── 02_arithmetic_expression.py
├── 03_conditional_if_block.py
└── 04_looping_if_block.py
```

## Requirements

- Python 3.11 or newer
- Streamlit (installed from this directory's `requirements.txt`)

From the repository root, install the Phase 2 web dependency:

```powershell
python -m pip install -r .\phase2-python-to-r-like-transpiler\requirements.txt
```

## Run the individual program tests

Run each program from the repository root:

```powershell
python .\phase2-python-to-r-like-transpiler\01_simple_statement.py
python .\phase2-python-to-r-like-transpiler\02_arithmetic_expression.py
python .\phase2-python-to-r-like-transpiler\03_conditional_if_block.py
python .\phase2-python-to-r-like-transpiler\04_looping_if_block.py
```

Each file includes its own test cases and test runner.

## Run the integration smoke tests

The integration tests confirm that the web interface can load and invoke all four transpiler implementations:

```powershell
python .\phase2-python-to-r-like-transpiler\streamlit_app.py --test
```

Expected result: **4/4 integration tests passed**.

## Launch the Streamlit web app

From the repository root:

```powershell
python -m streamlit run .\phase2-python-to-r-like-transpiler\streamlit_app.py
```

Streamlit will display a local URL in the terminal. Open that URL in a browser. Choose one of the four programs, edit or replace the sample Python source, and select **Transpile to R-Like**. The generated code can be copied from the output panel or downloaded as an `.R` text file.

Press `Ctrl+C` in the terminal to stop the local web server.

## Supported program scope

| Program | Main supported constructs |
|---|---|
| 01 — Simple Statement | Standalone `print()` with zero or one string-literal argument |
| 02 — Arithmetic Expression | Single-variable assignment, numeric `+` and `/`, and `print()` with multiple arguments |
| 03 — Conditional IF with Block | Assignment, one supported comparison per condition, `if`, optional `else`, and `print()` |
| 04 — Looping with Conditional IF Block | `for` over `range(start, stop)` with integer literals and default step 1, modulo, nested `if`/`else`, and `print(end=...)` |

Syntax outside each program's supported subset is reported as an error. The web interface invokes the existing Program 01–04 classes; it does not duplicate or replace their translation logic.

## Important behavior

- Python `print()` is translated into R-like `cat()` with the appropriate separator and ending.
- Python assignment `=` is translated to `<-`.
- Python modulo `%` is translated to R modulo `%%` in Program 04.
- Python `range(start, stop)` excludes `stop`; the supported loop translation uses a counter-based `while` loop.
- This project translates source code only. It does not execute the input Python program or the generated R-like program.
