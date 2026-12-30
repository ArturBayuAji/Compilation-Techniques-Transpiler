# Phase 2 — Python to R-Like Script Transpiler

**Status: Planned — implementation has not started.**

## Target

Menerima source code Python dan menghasilkan source code R-Like Script untuk empat kategori:

1. Simple Statement
2. Simple Arithmetic Expression
3. Simple Conditional IF with Block
4. Simple Looping with Conditional IF Block

## Proposed Technical Direction

Handout dosen memperlihatkan pendekatan Python AST: parse source Python dengan `ast.parse()`, turunkan/kunjungi node menggunakan subclass `ast.NodeVisitor`, dan bangkitkan source code target dari node yang didukung.

Rencana ini masih akan dirinci menjadi spesifikasi input, aturan transformasi, dan test cases sebelum coding. Scope dibatasi pada konstruksi Python yang ditunjukkan pada Project 2; bukan seluruh bahasa Python.

Phase 1 Lexical Analyzer tetap merupakan program terpisah. Setelah transpiler menghasilkan R-Like Script, lexer Phase 1 dapat dipakai sebagai pemeriksaan token terhadap sebagian output yang didukung.

## Four Required Input Categories

- Simple Statement: contoh `print("Hello, world!")`.
- Simple Arithmetic Expression: assignment, arithmetic expression, dan `print()`.
- Simple Conditional IF with Block: assignment, comparison, `if`/`else`, dan `print()`.
- Simple Looping with Conditional IF Block: `for` dengan `range()`, modulo, nested `if`, dan `print(..., end=...)`.

## Open Specification Note

Pada contoh Simple Statement di slide Project 2, source input yang ditampilkan hanya `print("Hello, world!")`, sedangkan kotak output juga menampilkan `cat("Thanks")`. Baris `cat("Thanks")` tidak memiliki pasangan yang terlihat pada input. Hal ini perlu dikonfirmasi atau diperlakukan sebagai ketidakkonsistenan contoh sebelum aturan transformasi final ditetapkan.
