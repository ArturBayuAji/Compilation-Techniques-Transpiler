# Phase 2 Specification — Python to R-Like Script Transpiler

**Project:** Compilation Techniques — Project 2  
**Repository:** `Compilation-Techniques-Transpiler`  
**Development branch:** `feature/phase2-python-to-r-like`  
**Status:** Specification draft v0.1 — before implementation

## 1. Objective and scope

Build a source-to-source transpiler that accepts Python source code and generates the corresponding R-like Script required by Project 2. The initial supported scope consists of the four assignment examples:

1. Simple Statement
2. Simple Arithmetic Expression
3. Simple Conditional IF with Block
4. Simple Looping with Conditional IF Block

The transpiler translates source code; it does not execute the Python program and does not execute the generated R-like program.

## 2. Agreed translation conventions

### 2.1 `print()` to `cat()`

Python `print()` is translated to R-like `cat()` consistently across all four programs.

| Python input | R-like output | Rule |
|---|---|---|
| `print("Hello, world!")` | `cat("Hello, world!", "\n")` | Default `print()` ending is newline. |
| `print("Num1 is", num1)` | `cat("Num1 is ", num1, "\n")` | Preserve the default space separator between arguments. |
| `print(oddnum, end=" ")` | `cat(oddnum, " ");` | Use the requested space ending; do not append newline. |
| `print()` | `cat("\n")` | Preserve the blank-line behavior of Python `print()` (implementation convention). |

String contents and letter casing should be preserved. A separator space may be added where needed to preserve Python's default `sep=" "` behavior. The transpiler must not invent extra output statements such as `cat("Thanks")` when they are absent from the Python input.

### 2.2 Assignment

Python assignment `=` is translated to R-like assignment `<-`.

Examples:

- `num1 = 10` → `num1 <- 10`
- `sum = num1 + num2` → `sum <- num1+num2`

### 2.3 Arithmetic and comparison operators

| Python | R-like | Notes |
|---|---|---|
| `+` | `+` | Addition |
| `/` | `/` | Division |
| `%` | `%%` | Modulo |
| `>` | `>` | Greater than |
| `!=` | `!=` | Not equal |

### 2.4 Conditional blocks

Python `if condition:` and its indentation-based body are translated to `if (condition) { ... }`. An `else:` branch becomes `} else { ... }`. The AST body and `orelse` lists determine block membership; indentation is not parsed manually.

### 2.5 Loop translation

The required Python example uses `for num in range(1, 101):`. It is translated to a counter-based R-like `while` loop:

```r
num<-1
while (num <= 100) {
    ...
    num <- num + 1
}
```

Python's `range()` stop value is exclusive. The initial implementation will support the assignment's two-argument form `range(start, stop)` with integer literal bounds and the default step of 1. General `range()` steps are outside the initial required scope.

For the assignment's modulo condition, the target example introduces the temporary variable `sisa`:

```r
sisa <- (num %% 2)
if (sisa != 0) {
    ...
}
```

The initial implementation will reproduce that target pattern for the required looping example.

## 3. AST-based architecture

Use Python's built-in `ast` module as the source parser and a custom class derived from `ast.NodeVisitor` to traverse the parsed syntax tree. This follows the AST/NodeVisitor approach demonstrated in the lecturer's Hands-On case study.

Proposed pipeline:

1. Read Python source text from an input file.
2. Call `ast.parse(source_text)` to parse Python syntax into an AST.
3. Traverse AST nodes using the custom transpiler visitor.
4. Generate R-like lines with controlled indentation and block formatting.
5. Return or print the generated R-like source code.
6. Report syntax errors and unsupported constructs clearly.

### 3.1 Required AST node coverage

| Python AST node | Purpose in the required examples |
|---|---|
| `Module` | Root of the Python source file |
| `Expr` | Standalone expression or function call |
| `Call` | `print(...)` and `range(...)` calls |
| `Name` | Variable and function names |
| `Constant` | Integer and string literals |
| `Assign` | Variable assignments |
| `BinOp` | Arithmetic expressions |
| `Add` | Addition operator |
| `Div` | Division operator |
| `Mod` | Modulo operator |
| `Compare` | Comparison expressions |
| `Gt` | Greater-than operator |
| `NotEq` | Not-equal operator |
| `If` | Conditional statement and else branch |
| `For` | Required `for range(...)` loop |

The implementation may use helper methods in addition to these visitor methods. Only the syntax constructs required by the four assignment examples are guaranteed initially.

## 4. Program-by-program support matrix

### Program 01 — Simple Statement

**Required input:**

```python
print("Hello, world!")
```

**Expected output under the agreed convention:**

```r
cat("Hello, world!", "\n")
```

Required support: `Module`, `Expr`, `Call`, `Name`, and `Constant`.

### Program 02 — Simple Arithmetic Expression

Required support:

- Integer and string literals
- Identifiers
- Single-target assignment
- Addition and division
- `print()` with multiple arguments and default separator/newline behavior

Expected assignment and output conventions follow Project 2's arithmetic example.

### Program 03 — Simple Conditional IF with Block

Required support:

- Top-level assignments
- `if` with a greater-than comparison
- `else` branch
- Assignments and `print()` calls inside both blocks
- Correct braces and indentation in generated output

### Program 04 — Simple Looping with Conditional IF Block

Required support:

- `for` over `range(start, stop)` with default step 1
- Conversion to `while`
- Counter initialization and increment
- Modulo conversion `%` → `%%`
- Not-equal comparison `!=`
- Nested `if` block
- `print(..., end=" ")` without an automatic newline

## 5. Error handling and unsupported syntax

- Invalid Python syntax should be reported from the `SyntaxError` raised by `ast.parse()` with a useful location/message.
- A valid Python construct outside the supported subset should produce a clear unsupported-construct error rather than silently generating incorrect output.
- The transpiler should not claim to execute either source or target programs.
- Python comments are not represented in the standard AST. Comment preservation is not part of the initial required scope unless separately implemented.

## 6. Command-line interface and deployment plan

The lecturer's assignment demonstrates console execution using a command of the form `python transpile.py input_file.py`. The first implementation milestone will therefore be a working console transpiler.

The assignment brief gives Console Mode a maximum score of 90 and Desktop/Web deployment a maximum score of 100. After the core transpiler works and passes tests, the planned enhancement is a Streamlit interface that accepts Python source text and displays/downloads generated R-like output. The console engine remains the single translation implementation used by both interfaces.

## 7. Relationship with Phase 1

Phase 1 remains a completed, separately versioned R-like lexical analyzer. Phase 2 is a new source-to-source translator and will live in its own directory in the same Git repository.

The Phase 1 lexer may later be used as an optional lexical validation step for generated R-like output. This is not a replacement for syntax validation: recognizing all tokens does not prove that the output is syntactically valid R.

The Phase 1 release tag `phase1-v1.0.0` remains unchanged. Phase 2 development takes place on `feature/phase2-python-to-r-like`.

## 8. Known differences and decisions to verify during implementation

1. The Project 2 Simple Statement slide shows an inconsistent extra `cat("Thanks")` line that has no matching Python input. The implementation will not invent this line; it will translate only the input statement.
2. The arithmetic example appears to vary string capitalization/spacing between input and output. The implementation will preserve the original string literal text and add only the separator needed to preserve Python `print()` behavior.
3. The looping slide includes an empty `print()` in Python input but does not clearly show a separate blank-line command in the target output. The implementation convention is `print()` → `cat("\n")`; this preserves Python behavior and will be verified against the lecturer's expected interpretation if necessary.
4. Some example outputs include `#R version 3.4.4` even though that line is not a direct translation of the Python comment. Automatic version-header insertion is not part of the core translation rules yet and will be kept as an explicit output-format decision, not inferred from arbitrary comments.

## 9. Development and Git workflow

- Keep Phase 1 unchanged on the `main` baseline and preserve its `phase1-v1.0.0` tag.
- Implement Phase 2 on `feature/phase2-python-to-r-like`.
- Work incrementally: specification, basic AST parser, each program's visitor support, CLI, tests, then optional Streamlit deployment.
- Commit each coherent and tested milestone with a descriptive conventional commit message.
- Do not commit `.venv`, caches, generated temporary files, or secrets.
