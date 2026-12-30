# ============================================================
# PROJECT 1 - COMPILATION TECHNIQUES
# R-LIKE SCRIPT LEXICAL ANALYZER
# PROGRAM 01: SIMPLE STATEMENT
#
# Input:
#   print("Hello, world!")
#   cat("Thanks")
# ============================================================

import ply.lex as lex


# ------------------------------------------------------------
# 1. TOKEN DEFINITIONS
# ------------------------------------------------------------

tokens = (
    'ID',
    'STRING',
    'LPAREN',
    'RPAREN',
    'NEWLINE',
)


# ------------------------------------------------------------
# 2. REGULAR EXPRESSION RULES
# ------------------------------------------------------------

# Parentheses
t_LPAREN = r'\('
t_RPAREN = r'\)'


# String literal
def t_STRING(t):
    r'"([^"\\\r\n]|\\.)*"'
    return t


# Identifier (variable or function name)
def t_ID(t):
    r'[A-Za-z][A-Za-z0-9_]*'
    return t


# Newline
def t_NEWLINE(t):
    r'\r\n|\r|\n'
    t.lexer.lineno += 1
    return t


# ------------------------------------------------------------
# 3. IGNORED CHARACTERS
# ------------------------------------------------------------

t_ignore = ' \t\f'


# ------------------------------------------------------------
# 4. LEXICAL ERROR HANDLING
# ------------------------------------------------------------

def t_error(t):

    # Detect an unterminated string.
    if t.value[0] == '"':
        line_end = len(t.value)

        for i, char in enumerate(t.value):
            if char in '\r\n':
                line_end = i
                break

        print(
            f"Lexical Error: Unterminated string "
            f"at line {t.lexer.lineno}"
        )

        # Skip the malformed string but preserve the newline.
        t.lexer.skip(line_end)

    else:
        print(
            f"Lexical Error: Illegal character "
            f"{t.value[0]!r} at line {t.lexer.lineno}"
        )

        t.lexer.skip(1)


# ------------------------------------------------------------
# 5. BUILD LEXER
# ------------------------------------------------------------

def build_lexer():
    return lex.lex()


# ------------------------------------------------------------
# 6. MAIN PROGRAM
# ------------------------------------------------------------

lexer = build_lexer()

source_code = '''print("Hello, world!")
cat("Thanks")
'''

# Reset the line counter and provide source code to the lexer.
lexer.lineno = 1
lexer.input(source_code)

print("=" * 65)
print("R-LIKE SCRIPT - SIMPLE STATEMENT LEXICAL ANALYZER")
print("=" * 65)

print("\nSOURCE CODE:")
print(source_code)

print("GENERATED TOKENS:")
print("-" * 65)

while True:
    tok = lexer.token()

    if not tok:
        break

    print(
        f"Token: {tok.type:<10} "
        f"Value: {tok.value!r:<24} "
        f"Line: {tok.lineno}"
    )

print("-" * 65)
print("LEXICAL ANALYSIS COMPLETED.")
