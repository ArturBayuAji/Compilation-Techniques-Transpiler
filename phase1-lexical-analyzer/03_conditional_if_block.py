# ============================================================
# PROJECT 1 - COMPILATION TECHNIQUES
# R-LIKE SCRIPT LEXICAL ANALYZER
# PROGRAM 03: SIMPLE CONDITIONAL IF WITH BLOCK
#
# Input:
#   if (num1 > num2) {
#       bignum <- num1;
#       cat("Big Number is ", bignum, "\n")
#   } else {
#       bignum <- num2;
#       cat("Big Number is ", bignum, "\n")
#   }
# ============================================================

import ply.lex as lex


# ------------------------------------------------------------
# 1. TOKEN DEFINITIONS
# ------------------------------------------------------------

reserved = {
    'if': 'IF',
    'else': 'ELSE',
}

tokens = (
    'ID',
    'NUMBER',
    'STRING',
    'IF',
    'ELSE',
    'ASSIGN',
    'PLUS',
    'DIVIDE',
    'GT',
    'LPAREN',
    'RPAREN',
    'LBRACE',
    'RBRACE',
    'COMMA',
    'SEMICOLON',
    'NEWLINE',
)


# ------------------------------------------------------------
# 2. REGULAR EXPRESSION RULES
# ------------------------------------------------------------

# Assignment operator
def t_ASSIGN(t):
    r'<-'
    return t


# Comparison operator
t_GT = r'>'


# Arithmetic operators
t_PLUS = r'\+'
t_DIVIDE = r'/'


# Parentheses, braces, comma, and semicolon
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_LBRACE = r'\{'
t_RBRACE = r'\}'
t_COMMA = r','
t_SEMICOLON = r';'


# String literal
def t_STRING(t):
    r'"([^"\\\r\n]|\\.)*"'
    return t


# Integer literal
def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t


# Identifier and reserved-word recognition
def t_ID(t):
    r'[A-Za-z][A-Za-z0-9_]*'
    t.type = reserved.get(t.value, 'ID')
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

source_code = '''#R version 3.4.4
num1 <- 10
num2 <- 20
if (num1>num2) {
bignum <- num1;
cat("Big Number is ", bignum, "\\n")
} else {
bignum <- num2;
cat("Big Number is ", bignum, "\\n")
}
'''

# Reset the line counter and provide source code to the lexer.
lexer.lineno = 1
lexer.input(source_code)

print("=" * 65)
print("R-LIKE SCRIPT - CONDITIONAL IF WITH BLOCK LEXICAL ANALYZER")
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
