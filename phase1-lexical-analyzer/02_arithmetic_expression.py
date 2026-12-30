# ============================================================
# PROJECT 1 - COMPILATION TECHNIQUES
# R-LIKE SCRIPT LEXICAL ANALYZER
# PROGRAM 02: SIMPLE ARITHMETIC EXPRESSION
#
# Input:
#   num1 <- 10
#   num2 <- 20
#   num3 <- 30
#   sum <- num1+num2+num3
#   avg <- sum / 3
#   cat("Average is ", avg, "\n")
# ============================================================

import ply.lex as lex


# ------------------------------------------------------------
# 1. TOKEN DEFINITIONS
# ------------------------------------------------------------

tokens = (
    'ID',
    'NUMBER',
    'STRING',
    'ASSIGN',
    'PLUS',
    'DIVIDE',
    'LPAREN',
    'RPAREN',
    'COMMA',
    'NEWLINE',
)


# ------------------------------------------------------------
# 2. REGULAR EXPRESSION RULES
# ------------------------------------------------------------

# Assignment operator
def t_ASSIGN(t):
    r'<-'
    return t


# Arithmetic operators
t_PLUS = r'\+'
t_DIVIDE = r'/'


# Parentheses and comma
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_COMMA = r','


# String literal
def t_STRING(t):
    r'"([^"\\\r\n]|\\.)*"'
    return t


# Integer literal
def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t


# Identifier
def t_ID(t):
    r'[A-Za-z][A-Za-z0-9_]*'
    return t


# Comments
def t_COMMENT(t):
    r'\#[^\r\n]*'
    pass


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

source_code = '''num1 <- 10
num2 <- 20
num3 <- 30
sum <- num1+num2+num3
avg <- sum / 3
cat("num1 is ", num1, "\\n")
cat("num2 is ", num2, "\\n")
cat("num3 is ", num3, "\\n")
cat("Sum 3 numbers is ", sum, "\\n")
cat("Average is ", avg, "\\n")
'''

# Reset the line counter and provide source code to the lexer.
lexer.lineno = 1
lexer.input(source_code)

print("=" * 65)
print("R-LIKE SCRIPT - SIMPLE ARITHMETIC EXPRESSION LEXICAL ANALYZER")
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
