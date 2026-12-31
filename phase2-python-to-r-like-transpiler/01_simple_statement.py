import ast
import json


# ============================================================
# PROJECT 2 - COMPILATION TECHNIQUES
# PYTHON TO R-LIKE SCRIPT TRANSPILER
# PROGRAM 01: SIMPLE STATEMENT
# ============================================================


class UnsupportedSyntaxError(Exception):
    """Raised when valid Python syntax is outside Program 01's scope."""


# ============================================================
# 1. TRANSPILER CLASS
# ============================================================

class PythonToRLikeTranspiler(ast.NodeVisitor):
    """Translate the supported Program 01 Python statements to R-like code."""

    def __init__(self):
        self.output = []

    def transpile(self, source_code):
        """Parse Python source, visit its AST, and return generated R-like code."""
        self.output = []

        try:
            syntax_tree = ast.parse(source_code)
        except SyntaxError as error:
            raise SyntaxError(
                f"Invalid Python syntax at line {error.lineno}: {error.msg}"
            ) from error

        self.visit(syntax_tree)
        return "\n".join(self.output)

    def visit_Module(self, node):
        """Translate each top-level statement in its original order."""
        for statement in node.body:
            self.visit(statement)

    def visit_Expr(self, node):
        """Program 01 accepts standalone print() calls only."""
        if not isinstance(node.value, ast.Call):
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: only standalone print() calls "
                "are supported in Program 01."
            )

        self.visit(node.value)

    def visit_Call(self, node):
        """Translate a supported Python print() call into an R-like cat() call."""
        if not isinstance(node.func, ast.Name) or node.func.id != "print":
            if isinstance(node.func, ast.Name):
                function_name = node.func.id
            else:
                function_name = "<expression>"

            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: function '{function_name}()' "
                "is not supported in Program 01."
            )

        if node.keywords:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: keyword arguments in print() "
                "are not supported in Program 01."
            )

        # Python print() with no arguments outputs a newline.
        # R-like cat() needs that newline to be written explicitly.
        if len(node.args) == 0:
            self.output.append('cat("\\n")')
            return

        # Program 01 supports exactly one string-literal argument.
        if len(node.args) != 1:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: Program 01 supports print() "
                "with zero or one argument only."
            )

        argument = node.args[0]
        if not (
            isinstance(argument, ast.Constant)
            and isinstance(argument.value, str)
        ):
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: print() argument must be a string literal "
                "in Program 01."
            )

        # Serialize the actual string value with quotes and escaped characters.
        string_literal = json.dumps(argument.value, ensure_ascii=False)

        # Python print() adds a newline by default; append it for R-like cat().
        self.output.append(f'cat({string_literal}, "\\n")')

    def generic_visit(self, node):
        """Reject syntax nodes that do not have an explicit translation rule."""
        line_number = getattr(node, "lineno", None)
        location = f"Line {line_number}: " if line_number is not None else ""

        raise UnsupportedSyntaxError(
            f"{location}Python construct '{type(node).__name__}' "
            "is not supported in Program 01."
        )


# ============================================================
# 2. SAMPLE PYTHON INPUTS
# ============================================================

# Main example from the lecturer's Project 2 assignment.
source_code = '''print("Hello, world!")'''

# Test 2: More than one standalone print() statement.
source_code2 = '''print("First statement")
print("Second statement")'''

# Test 3: Empty print() statement.
source_code3 = '''print()'''

# Test 4: Python string written with single quotes.
source_code4 = """print('Hello from single quotes')"""

# Test 5: A string containing double quotes.
source_code5 = r'''print("He said: \"Hello!\"")'''

# Test 6: A string containing Windows-style backslashes.
source_code6 = r'''print("C:\\Users\\Student")'''

# Test 7: A string containing an escaped newline.
source_code7 = r'''print("Line 1\nLine 2")'''

# Test 8: Comments and blank lines should not produce output.
source_code8 = '''# This is a Python comment

print("After the comment")

# Another comment'''

# Test 9: Empty source code should produce empty output.
source_code9 = ''''''

# Test 10: Multiple arguments are outside Program 01's scope.
source_code10 = '''print("Hello", "World")'''

# Test 11: A variable argument is outside Program 01's scope.
source_code11 = '''print(message)'''

# Test 12: Invalid Python syntax should be reported clearly.
source_code12 = '''print("Hello"'''

# Test 13: Standalone assignments are not supported in Program 01.
source_code13 = '''value = 10'''

# Test 14: Conditional statements are not supported in Program 01.
source_code14 = '''if True:
    print("Hello")'''


# ============================================================
# 3. RUN PROGRAM 01 TEST CASES
# ============================================================

test_cases = [
    {
        "name": "Assignment example",
        "source": source_code,
        "expected": 'cat("Hello, world!", "\\n")',
    },
    {
        "name": "Multiple print statements",
        "source": source_code2,
        "expected": 'cat("First statement", "\\n")\n'
                    'cat("Second statement", "\\n")',
    },
    {
        "name": "Empty print statement",
        "source": source_code3,
        "expected": 'cat("\\n")',
    },
    {
        "name": "Single-quoted Python string",
        "source": source_code4,
        "expected": 'cat("Hello from single quotes", "\\n")',
    },
    {
        "name": "Double quotes inside string",
        "source": source_code5,
        "expected": 'cat("He said: \\"Hello!\\"", "\\n")',
    },
    {
        "name": "Backslashes inside string",
        "source": source_code6,
        "expected": 'cat("C:\\\\Users\\\\Student", "\\n")',
    },
    {
        "name": "Escaped newline inside string",
        "source": source_code7,
        "expected": 'cat("Line 1\\nLine 2", "\\n")',
    },
    {
        "name": "Comments and blank lines",
        "source": source_code8,
        "expected": 'cat("After the comment", "\\n")',
    },
    {
        "name": "Empty source code",
        "source": source_code9,
        "expected": "",
    },
    {
        "name": "Multiple print arguments (not supported)",
        "source": source_code10,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Variable argument (not supported)",
        "source": source_code11,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Invalid Python syntax",
        "source": source_code12,
        "expected_error": SyntaxError,
    },
    {
        "name": "Standalone assignment (not supported)",
        "source": source_code13,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Conditional statement (not supported)",
        "source": source_code14,
        "expected_error": UnsupportedSyntaxError,
    },
]


def run_tests():
    """Run all Program 01 tests and print a consistent test report."""
    passed = 0
    failed = 0

    print("=" * 70)
    print("PYTHON TO R-LIKE SCRIPT TRANSPILER - PROGRAM 01: SIMPLE STATEMENT")
    print("=" * 70)

    for index, test_case in enumerate(test_cases, start=1):
        print(f"\nTEST {index}: {test_case['name']}")
        print("-" * 70)
        print("PYTHON SOURCE CODE:")
        print(test_case["source"] if test_case["source"] else "(empty source)")

        transpiler = PythonToRLikeTranspiler()

        try:
            actual_output = transpiler.transpile(test_case["source"])

            if "expected_error" in test_case:
                failed += 1
                print("\nGENERATED R-LIKE CODE:")
                print(actual_output if actual_output else "(empty output)")
                print("\nRESULT: FAIL")
                print(
                    "Expected error: "
                    f"{test_case['expected_error'].__name__}, but no error occurred."
                )
                continue

            print("\nGENERATED R-LIKE CODE:")
            print(actual_output if actual_output else "(empty output)")

            if actual_output == test_case["expected"]:
                passed += 1
                print("\nRESULT: PASS")
            else:
                failed += 1
                print("\nRESULT: FAIL")
                print("EXPECTED OUTPUT:")
                print(test_case["expected"] if test_case["expected"] else "(empty output)")

        except Exception as error:
            if "expected_error" in test_case and isinstance(
                error, test_case["expected_error"]
            ):
                passed += 1
                print("\nEXPECTED ERROR:")
                print(error)
                print("\nRESULT: PASS")
            else:
                failed += 1
                print("\nUNEXPECTED ERROR:")
                print(f"{type(error).__name__}: {error}")
                print("\nRESULT: FAIL")

    total = len(test_cases)

    print("\n" + "=" * 70)
    print("PROGRAM 01 TEST SUMMARY")
    print("=" * 70)
    print(f"Total tests : {total}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print(
        "OVERALL RESULT: "
        + ("ALL TESTS PASSED" if failed == 0 else "SOME TESTS FAILED")
    )
    print("=" * 70)

    return failed == 0


if __name__ == "__main__":
    run_tests()
