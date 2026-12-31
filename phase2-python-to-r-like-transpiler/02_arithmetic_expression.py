import ast
import json


# ============================================================
# PROJECT 2 - COMPILATION TECHNIQUES
# PYTHON TO R-LIKE SCRIPT TRANSPILER
# PROGRAM 02: SIMPLE ARITHMETIC EXPRESSION
# ============================================================


class UnsupportedSyntaxError(Exception):
    """Raised when valid Python syntax is outside Program 02's scope."""


# ============================================================
# 1. TRANSPILER CLASS
# ============================================================

class PythonToRLikeTranspiler(ast.NodeVisitor):

    def __init__(self):
        self.output = []
        self.string_variables = set()

    def transpile(self, source_code):
        """Parse Python source code, visit its AST, and return R-like code."""
        self.output = []
        self.string_variables = set()

        try:
            syntax_tree = ast.parse(source_code)
        except SyntaxError as error:
            raise SyntaxError(
                f"Invalid Python syntax at line {error.lineno}: {error.msg}"
            ) from error

        self.visit(syntax_tree)
        return "\n".join(self.output)

    def visit_Module(self, node):
        """Visit each supported statement in the Python source file in order."""
        for statement in node.body:
            self.visit(statement)

    def generic_visit(self, node):
        """Reject statement or AST node types not explicitly supported here."""
        line_number = getattr(node, "lineno", "?")
        raise UnsupportedSyntaxError(
            f"Line {line_number}: syntax element '{type(node).__name__}' "
            "is not supported in Program 02."
        )

    def visit_Assign(self, node):
        """Translate a simple variable assignment into R-like assignment."""
        if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: Program 02 supports assignment to one variable only."
            )

        variable_name = node.targets[0].id
        value_is_string = self._expression_is_string(node.value)
        value = self._render_expression(node.value)
        self.output.append(f"{variable_name} <- {value}")

        if value_is_string:
            self.string_variables.add(variable_name)
        else:
            self.string_variables.discard(variable_name)

    def visit_Expr(self, node):
        """Program 02 supports standalone print() calls as expression statements."""
        if not isinstance(node.value, ast.Call):
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: only standalone print() calls are supported "
                "as expression statements in Program 02."
            )

        self.visit(node.value)

    def visit_Call(self, node):
        """Translate Python print() calls into R-like cat() calls."""
        if not isinstance(node.func, ast.Name) or node.func.id != "print":
            function_name = (
                node.func.id if isinstance(node.func, ast.Name) else "<expression>"
            )
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: function '{function_name}()' "
                "is not supported in Program 02."
            )

        if node.keywords:
            keyword_name = node.keywords[0].arg or "**kwargs"
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: print() keyword argument '{keyword_name}' "
                "is not supported in Program 02."
            )

        # Python print() with no arguments outputs a newline.
        # R-like cat() needs the newline to be written explicitly.
        if len(node.args) == 0:
            self.output.append('cat("\\n")')
            return

        rendered_arguments = []

        # Python print() separates positional arguments with one space.
        # Merge that separator into adjacent string literals when possible,
        # matching the lecturer's R-like output style. If neither side is a
        # string literal, emit an explicit " " argument between them.
        for index, argument in enumerate(node.args):
            is_string_argument = (
                isinstance(argument, ast.Constant)
                and isinstance(argument.value, str)
            )
            previous_is_string = (
                index > 0
                and isinstance(node.args[index - 1], ast.Constant)
                and isinstance(node.args[index - 1].value, str)
            )

            if index > 0 and not previous_is_string and not is_string_argument:
                rendered_arguments.append('" "')

            if is_string_argument:
                string_value = argument.value

                if index > 0 and not previous_is_string:
                    string_value = " " + string_value

                if index < len(node.args) - 1:
                    string_value += " "

                rendered_argument = self._quote_r_string(string_value)
            else:
                rendered_argument = self._render_expression(argument)

            rendered_arguments.append(rendered_argument)

        # Python print() adds a newline by default; append it explicitly for cat().
        rendered_arguments.append('"\\n"')
        self.output.append(f"cat({', '.join(rendered_arguments)})")

    def _render_expression(self, node, parent_precedence=0):
        """Render the supported Python expression nodes as R-like expressions."""
        if isinstance(node, ast.Name):
            return node.id

        if isinstance(node, ast.Constant):
            if isinstance(node.value, str):
                return self._quote_r_string(node.value)

            if type(node.value) in (int, float):
                return repr(node.value)

            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: constant type '{type(node.value).__name__}' "
                "is not supported in Program 02."
            )

        if isinstance(node, ast.UnaryOp):
            if self._contains_string_value(node.operand):
                raise UnsupportedSyntaxError(
                    f"Line {node.lineno}: string values cannot be used with "
                    "unary arithmetic operators in Program 02."
                )

            if isinstance(node.op, ast.USub):
                return f"-{self._render_expression(node.operand, 30)}"
            if isinstance(node.op, ast.UAdd):
                return f"+{self._render_expression(node.operand, 30)}"

            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: unary operator '{type(node.op).__name__}' "
                "is not supported in Program 02."
            )

        if isinstance(node, ast.BinOp):
            if self._contains_string_value(node.left) or self._contains_string_value(node.right):
                raise UnsupportedSyntaxError(
                    f"Line {node.lineno}: string values cannot be used as "
                    "arithmetic operands in Program 02."
                )

            operator_rules = {
                ast.Add: (10, "+"),
                ast.Div: (20, " / "),
            }

            operator_rule = operator_rules.get(type(node.op))
            if operator_rule is None:
                raise UnsupportedSyntaxError(
                    f"Line {node.lineno}: arithmetic operator "
                    f"'{type(node.op).__name__}' is not supported in Program 02."
                )

            precedence, operator_symbol = operator_rule
            left = self._render_expression(node.left, precedence)
            right = self._render_expression(node.right, precedence + 1)
            expression = f"{left}{operator_symbol}{right}"

            if precedence < parent_precedence:
                return f"({expression})"

            return expression

        raise UnsupportedSyntaxError(
            f"Line {getattr(node, 'lineno', '?')}: expression type "
            f"'{type(node).__name__}' is not supported in Program 02."
        )

    def _contains_string_value(self, node):
        """Check whether an arithmetic subtree contains a known string value."""
        if isinstance(node, ast.Constant):
            return isinstance(node.value, str)

        if isinstance(node, ast.Name):
            return node.id in self.string_variables

        if isinstance(node, ast.BinOp):
            return (
                self._contains_string_value(node.left)
                or self._contains_string_value(node.right)
            )

        if isinstance(node, ast.UnaryOp):
            return self._contains_string_value(node.operand)

        return False

    def _expression_is_string(self, node):
        """Track simple string assignments and aliases within the source file."""
        if isinstance(node, ast.Constant):
            return isinstance(node.value, str)

        if isinstance(node, ast.Name):
            return node.id in self.string_variables

        return False

    @staticmethod
    def _quote_r_string(value):
        """Return a safely double-quoted string literal for the R-like output."""
        return json.dumps(value, ensure_ascii=False)


# ============================================================
# 2. SAMPLE PYTHON INPUTS
# ============================================================

# Main example from the lecturer's Project 2 assignment (page 20).
source_code = '''# Program SUMANDAVERAGE
num1 = 10
num2 = 20
num3 = 30
sum = num1 + num2 + num3
avg = sum / 3
print("Num1 is", num1)
print("Num2 is", num2)
print("Num3 is", num3)
print("Sum 3 numbers is", sum)
print("Average is", avg)'''

# Test 2: Addition using multiple identifiers.
source_code2 = '''total = first + second + third'''

# Test 3: Division expression.
source_code3 = '''average = total / 3'''

# Test 4: Print with a string and a variable argument.
source_code4 = '''print("Value is", value)'''

# Test 5: Print with multiple arguments.
source_code5 = '''print("The result is", total, "units")'''

# Test 6: Print a variable without a string label.
source_code6 = '''print(total)'''

# Test 7: Print an arithmetic expression.
source_code7 = '''print(first + second)'''

# Test 8: Parentheses must preserve arithmetic grouping.
source_code8 = '''result = first / (second + third)'''

# Test 9: Negative numeric literal in an assignment.
source_code9 = '''offset = -10
result = offset + 20'''

# Test 10: Comments and blank lines should not produce output.
source_code10 = '''# Arithmetic example

first = 10
# Add the second value
second = 20
result = first + second
'''

# Test 11: Empty source code should produce empty output.
source_code11 = ''''''

# Test 12: Empty print() statement.
source_code12 = '''print()'''

# Test 13: Multiplication is outside Program 02's arithmetic scope.
source_code13 = '''result = first * second'''

# Test 14: Subtraction is outside Program 02's arithmetic scope.
source_code14 = '''result = first - second'''

# Test 15: Function calls other than print() are not supported.
source_code15 = '''display(total)'''

# Test 16: print() keyword arguments are outside Program 02's scope.
source_code16 = '''print("Value", total, sep="-")'''

# Test 17: Chained assignment is outside Program 02's scope.
source_code17 = '''first = second = 10'''

# Test 18: Conditional statements are outside Program 02's scope.
source_code18 = '''if total > 0:
    print("Positive")'''

# Test 19: Invalid Python syntax should be reported clearly.
source_code19 = '''total = first +'''

# Test 20: Floating-point numbers in assignments and expressions.
source_code20 = '''rate = 3.5
result = rate / 2.0'''

# Test 21: String concatenation is not part of numeric arithmetic in Program 02.
source_code21 = '''result = "Hello" + "World"'''

# Test 22: Mixing a number and a string in arithmetic is not supported.
source_code22 = '''result = 10 + "World"'''

# Test 23: Arithmetic using a variable assigned from a string is not supported.
source_code23 = '''message = "Hello"
result = message + suffix'''

# Test 24: String variables can still be printed as ordinary values.
source_code24 = '''message = "Hello"
print(message)'''

# Test 25: A string literal cannot be used with unary minus.
source_code25 = '''result = -"Hello"'''

# Test 26: A known string variable cannot be used with unary minus.
source_code26 = '''message = "Hello"
result = -message'''


# ============================================================
# 3. RUN PROGRAM 02 TEST CASES
# ============================================================

test_cases = [
    {
        "name": "Assignment example",
        "source": source_code,
        "expected": (
            'num1 <- 10\n'
            'num2 <- 20\n'
            'num3 <- 30\n'
            'sum <- num1+num2+num3\n'
            'avg <- sum / 3\n'
            'cat("Num1 is ", num1, "\\n")\n'
            'cat("Num2 is ", num2, "\\n")\n'
            'cat("Num3 is ", num3, "\\n")\n'
            'cat("Sum 3 numbers is ", sum, "\\n")\n'
            'cat("Average is ", avg, "\\n")'
        ),
    },
    {
        "name": "Addition using multiple identifiers",
        "source": source_code2,
        "expected": 'total <- first+second+third',
    },
    {
        "name": "Division expression",
        "source": source_code3,
        "expected": 'average <- total / 3',
    },
    {
        "name": "Print with a string and a variable argument",
        "source": source_code4,
        "expected": 'cat("Value is ", value, "\\n")',
    },
    {
        "name": "Print with multiple arguments",
        "source": source_code5,
        "expected": 'cat("The result is ", total, " units", "\\n")',
    },
    {
        "name": "Print a variable without a string label",
        "source": source_code6,
        "expected": 'cat(total, "\\n")',
    },
    {
        "name": "Print an arithmetic expression",
        "source": source_code7,
        "expected": 'cat(first+second, "\\n")',
    },
    {
        "name": "Parentheses preserve arithmetic grouping",
        "source": source_code8,
        "expected": 'result <- first / (second+third)',
    },
    {
        "name": "Negative numeric literal",
        "source": source_code9,
        "expected": 'offset <- -10\nresult <- offset+20',
    },
    {
        "name": "Comments and blank lines",
        "source": source_code10,
        "expected": 'first <- 10\nsecond <- 20\nresult <- first+second',
    },
    {
        "name": "Empty source code",
        "source": source_code11,
        "expected": '',
    },
    {
        "name": "Empty print statement",
        "source": source_code12,
        "expected": 'cat("\\n")',
    },
    {
        "name": "Multiplication (not supported yet)",
        "source": source_code13,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Subtraction (not supported yet)",
        "source": source_code14,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Unsupported function call",
        "source": source_code15,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "print() keyword argument (not supported yet)",
        "source": source_code16,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Chained assignment (not supported yet)",
        "source": source_code17,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Conditional statement (not supported yet)",
        "source": source_code18,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Invalid Python syntax",
        "source": source_code19,
        "expected_error": SyntaxError,
    },
    {
        "name": "Floating-point numbers",
        "source": source_code20,
        "expected": 'rate <- 3.5\nresult <- rate / 2.0',
    },
    {
        "name": "String concatenation (not supported)",
        "source": source_code21,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Mixed numeric and string arithmetic (not supported)",
        "source": source_code22,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Arithmetic using a known string variable (not supported)",
        "source": source_code23,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Print a variable assigned from a string",
        "source": source_code24,
        "expected": 'message <- "Hello"\ncat(message, "\\n")',
    },
    {
        "name": "Unary minus with a string literal (not supported)",
        "source": source_code25,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Unary minus with a known string variable (not supported)",
        "source": source_code26,
        "expected_error": UnsupportedSyntaxError,
    }
]


def run_tests():
    """Run all Program 02 test cases and print a consistent test report."""
    passed = 0
    failed = 0

    print("=" * 70)
    print("PYTHON TO R-LIKE SCRIPT TRANSPILER - PROGRAM 02: SIMPLE ARITHMETIC EXPRESSION")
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

        except (SyntaxError, UnsupportedSyntaxError) as error:
            expected_error = test_case.get("expected_error")

            if expected_error is not None and isinstance(error, expected_error):
                passed += 1
                print("\nEXPECTED ERROR:")
                print(error)
                print("\nRESULT: PASS")
            else:
                failed += 1
                print("\nUNEXPECTED ERROR:")
                print(error)
                print("\nRESULT: FAIL")

    print("\n" + "=" * 70)
    print("PROGRAM 02 TEST SUMMARY")
    print("=" * 70)
    print(f"Total tests : {len(test_cases)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print("OVERALL RESULT: " + ("ALL TESTS PASSED" if failed == 0 else "SOME TESTS FAILED"))
    print("=" * 70)


if __name__ == "__main__":
    run_tests()
