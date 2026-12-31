import ast
import json


# ============================================================
# PROJECT 2 - COMPILATION TECHNIQUES
# PYTHON TO R-LIKE SCRIPT TRANSPILER
# PROGRAM 03: SIMPLE CONDITIONAL IF WITH BLOCK
# ============================================================


class UnsupportedSyntaxError(Exception):
    """Raised when valid Python syntax is outside Program 03's scope."""


class PythonToRLikeTranspiler(ast.NodeVisitor):
    """Translate the supported Program 03 Python statements to R-like code."""

    COMPARISON_OPERATORS = {
        ast.Gt: ">",
        ast.Lt: "<",
        ast.GtE: ">=",
        ast.LtE: "<=",
        ast.Eq: "==",
        ast.NotEq: "!=",
    }

    ARITHMETIC_OPERATORS = {
        ast.Add: "+",
        ast.Div: " / ",
    }

    def __init__(self):
        self.output = []
        self.indent_level = 0
        self.variable_types = {}

    def transpile(self, source_code):
        """Parse Python source code, visit its AST, and return R-like code."""
        self.output = []
        self.indent_level = 0
        self.variable_types = {}

        try:
            syntax_tree = ast.parse(source_code)
        except SyntaxError as error:
            raise SyntaxError(
                f"Invalid Python syntax at line {error.lineno}: {error.msg}"
            ) from error

        if not syntax_tree.body:
            return ""

        self.output.append("#R version 3.4.4")
        self.visit(syntax_tree)
        return "\n".join(self.output)

    # --------------------------------------------------------
    # Statement visitors
    # --------------------------------------------------------

    def visit_Module(self, node):
        """Translate top-level statements in their original order."""
        for statement in node.body:
            self.visit(statement)

    def visit_Assign(self, node):
        """Translate a single-variable assignment."""
        if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: Program 03 supports assignment "
                "to one variable only."
            )

        variable_name = node.targets[0].id
        expression = self._translate_expression(node.value)
        value_type = self._infer_type(node.value)
        suffix = ";" if self.indent_level > 0 else ""

        self._emit(f"{variable_name} <- {expression}{suffix}")
        self.variable_types[variable_name] = value_type

    def visit_Expr(self, node):
        """Translate standalone print() calls only."""
        if not isinstance(node.value, ast.Call):
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: only standalone print() calls "
                "are supported in Program 03."
            )

        self._translate_print(node.value)

    def visit_If(self, node):
        """Translate a simple if statement and its optional else block."""
        condition = self._translate_condition(node.test)
        previous_types = dict(self.variable_types)

        self._emit(f"if ({condition}) {{")
        self.indent_level += 1
        self._visit_block(node.body)
        true_branch_types = dict(self.variable_types)
        self.indent_level -= 1

        if node.orelse:
            self._emit("} else {")
            self.indent_level += 1
            self.variable_types = dict(previous_types)
            self._visit_block(node.orelse)
            false_branch_types = dict(self.variable_types)
            self.indent_level -= 1
            self._emit("}")
            self.variable_types = self._merge_branch_types(
                true_branch_types, false_branch_types
            )
        else:
            self._emit("}")
            self.variable_types = self._merge_branch_types(
                true_branch_types, previous_types
            )

    def generic_visit(self, node):
        """Reject syntax nodes that do not have an explicit translation rule."""
        line_number = getattr(node, "lineno", None)
        location = f"Line {line_number}: " if line_number is not None else ""
        raise UnsupportedSyntaxError(
            f"{location}Python construct '{type(node).__name__}' "
            "is not supported in Program 03."
        )

    # --------------------------------------------------------
    # Translation helpers
    # --------------------------------------------------------

    def _emit(self, code):
        indentation = "    " * self.indent_level
        self.output.append(f"{indentation}{code}")

    def _visit_block(self, statements):
        if not statements:
            raise UnsupportedSyntaxError(
                "Empty conditional blocks are not supported in Program 03."
            )

        for statement in statements:
            if isinstance(statement, ast.If):
                raise UnsupportedSyntaxError(
                    f"Line {statement.lineno}: nested if/elif statements "
                    "are not supported in Program 03."
                )
            self.visit(statement)

    def _merge_branch_types(self, first, second):
        """Keep a known variable type only when both paths agree."""
        merged = {}
        for name in first.keys() | second.keys():
            first_type = first.get(name, "unknown")
            second_type = second.get(name, "unknown")
            if first_type == second_type:
                merged[name] = first_type
            else:
                merged[name] = "unknown"
        return merged

    def _translate_expression(self, node):
        """Translate numeric expressions, string literals, and identifiers."""
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or node.value is None:
                raise UnsupportedSyntaxError(
                    f"Line {getattr(node, 'lineno', '?')}: boolean and None "
                    "values are not supported in Program 03 expressions."
                )
            if isinstance(node.value, (int, float, str)):
                if isinstance(node.value, str):
                    return json.dumps(node.value, ensure_ascii=False)
                return repr(node.value)

        if isinstance(node, ast.Name):
            return node.id

        if isinstance(node, ast.UnaryOp):
            if not isinstance(node.op, (ast.UAdd, ast.USub)):
                raise UnsupportedSyntaxError(
                    f"Line {getattr(node, 'lineno', '?')}: unary operator "
                    f"'{type(node.op).__name__}' is not supported in Program 03."
                )
            if self._infer_type(node.operand) == "string":
                raise UnsupportedSyntaxError(
                    f"Line {getattr(node, 'lineno', '?')}: string values cannot "
                    "be used with unary arithmetic operators in Program 03."
                )
            operator = "+" if isinstance(node.op, ast.UAdd) else "-"
            return f"{operator}{self._translate_expression(node.operand)}"

        if isinstance(node, ast.BinOp):
            operator_type = type(node.op)
            if operator_type not in self.ARITHMETIC_OPERATORS:
                raise UnsupportedSyntaxError(
                    f"Line {getattr(node, 'lineno', '?')}: arithmetic operator "
                    f"'{operator_type.__name__}' is not supported in Program 03."
                )
            if (
                self._infer_type(node.left) == "string"
                or self._infer_type(node.right) == "string"
            ):
                raise UnsupportedSyntaxError(
                    f"Line {getattr(node, 'lineno', '?')}: string values cannot "
                    "be used as arithmetic operands in Program 03."
                )
            operator = self.ARITHMETIC_OPERATORS[operator_type]
            return (
                f"{self._translate_expression(node.left)}"
                f"{operator}"
                f"{self._translate_expression(node.right)}"
            )

        raise UnsupportedSyntaxError(
            f"Line {getattr(node, 'lineno', '?')}: expression '{type(node).__name__}' "
            "is not supported in Program 03."
        )

    def _infer_type(self, node):
        """Track simple string/numeric assignments to reject invalid operations."""
        if isinstance(node, ast.Constant):
            if isinstance(node.value, str):
                return "string"
            if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                return "numeric"
            return "unknown"

        if isinstance(node, ast.Name):
            return self.variable_types.get(node.id, "unknown")

        if isinstance(node, ast.UnaryOp):
            return self._infer_type(node.operand)

        if isinstance(node, ast.BinOp):
            left_type = self._infer_type(node.left)
            right_type = self._infer_type(node.right)
            if left_type == "string" or right_type == "string":
                return "unknown"
            if left_type == "numeric" and right_type == "numeric":
                return "numeric"
            return "unknown"

        return "unknown"

    def _translate_condition(self, node):
        """Translate one supported numeric comparison (not a chained comparison)."""
        if not isinstance(node, ast.Compare):
            raise UnsupportedSyntaxError(
                f"Line {getattr(node, 'lineno', '?')}: condition must be "
                "one comparison expression in Program 03."
            )

        if len(node.ops) != 1 or len(node.comparators) != 1:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: chained comparisons are not supported "
                "in Program 03."
            )

        operator_type = type(node.ops[0])
        if operator_type not in self.COMPARISON_OPERATORS:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: comparison operator '{operator_type.__name__}' "
                "is not supported in Program 03."
            )

        right = node.comparators[0]
        if self._infer_type(node.left) == "string" or self._infer_type(right) == "string":
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: string values cannot be used in numeric "
                "conditions in Program 03."
            )

        left_expression = self._translate_expression(node.left)
        right_expression = self._translate_expression(right)
        operator = self.COMPARISON_OPERATORS[operator_type]
        return f"{left_expression} {operator} {right_expression}"

    def _translate_print(self, node):
        """Translate print() with positional arguments and default newline."""
        if not isinstance(node.func, ast.Name) or node.func.id != "print":
            function_name = (
                node.func.id if isinstance(node.func, ast.Name) else "<expression>"
            )
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: function '{function_name}()' "
                "is not supported in Program 03."
            )

        if node.keywords:
            keyword_name = node.keywords[0].arg or "**kwargs"
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: print() keyword argument '{keyword_name}' "
                "is not supported in Program 03."
            )

        if not node.args:
            self._emit('cat("\\n")')
            return

        # Merge adjacent string literals first so print("A", "B") receives
        # exactly one separator instead of two after conversion to cat().
        normalized_arguments = []
        for argument in node.args:
            if (
                isinstance(argument, ast.Constant)
                and isinstance(argument.value, str)
                and normalized_arguments
                and isinstance(normalized_arguments[-1], str)
            ):
                normalized_arguments[-1] += " " + argument.value
            elif isinstance(argument, ast.Constant) and isinstance(argument.value, str):
                normalized_arguments.append(argument.value)
            else:
                normalized_arguments.append(argument)

        translated_arguments = []
        for index, argument in enumerate(normalized_arguments):
            if isinstance(argument, str):
                value = argument
                if len(normalized_arguments) > 1:
                    if index > 0:
                        value = " " + value
                    if index < len(normalized_arguments) - 1:
                        value = value + " "
                translated_arguments.append(json.dumps(value, ensure_ascii=False))
            else:
                translated_arguments.append(self._translate_expression(argument))

                # R-like cat() does not insert Python print()'s default space
                # between adjacent non-string arguments. Add it explicitly.
                if (
                    index < len(normalized_arguments) - 1
                    and not isinstance(normalized_arguments[index + 1], str)
                ):
                    translated_arguments.append('" "')

        translated_arguments.append('"\\n"')
        self._emit(f"cat({', '.join(translated_arguments)})")


# ============================================================
# 2. SAMPLE PYTHON INPUTS
# ============================================================

# Main example from the lecturer's Project 2 assignment (Program BIGNUMBER).
source_code = '''# Program BIGNUMBER
num1 = 10
num2 = 20
if num1 > num2:
    bignum = num1
    print("Big Number is", bignum)
else:
    bignum = num2
    print("Big Number is", bignum)'''

# Test 2: The true branch is selected by a less-than comparison.
source_code2 = '''low = 5
high = 12
if low < high:
    print("Low is smaller")'''

# Test 3: An if statement without an else block.
source_code3 = '''score = 90
if score >= 75:
    print("Passed")'''

# Test 4: Equality comparison with an else block.
source_code4 = '''code = 200
if code == 200:
    print("OK")
else:
    print("Not OK")'''

# Test 5: Not-equal comparison.
source_code5 = '''value = 10
if value != 0:
    print("Non-zero")'''

# Test 6: Assignment and print statements before and inside a conditional.
source_code6 = '''first = 10
second = 20
print("Checking values")
if first < second:
    result = first
    print("Selected", result)
else:
    result = second
    print("Selected", result)'''

# Test 7: Multiple statements inside each branch.
source_code7 = '''number = 8
if number > 0:
    label = "Positive"
    print(label)
    print("Value is", number)
else:
    label = "Not positive"
    print(label)'''

# Test 8: Arithmetic expression used in a comparison.
source_code8 = '''value = 10
if value + 2 > 10:
    print("Above ten")
else:
    print("Ten or below")'''

# Test 9: Division expression in a branch assignment.
source_code9 = '''total = 30
count = 3
if total / count >= 10:
    average = total / count
    print("Average", average)
else:
    print("Average is below ten")'''

# Test 10: Empty source code.
source_code10 = ''''''

# Test 11: Comments and blank lines.
source_code11 = '''# Comment before assignments

left = 4
right = 9

# Compare values
if left < right:
    print("Left is smaller")

# End of program'''

# Test 12: Empty print statement in a conditional block.
source_code12 = '''value = 1
if value > 0:
    print()'''

# Test 13: Unsupported multiplication in an assignment.
source_code13 = '''value = 2 * 3
if value > 0:
    print(value)'''

# Test 14: Unsupported subtraction in an expression.
source_code14 = '''value = 10
if value - 1 > 0:
    print(value)'''

# Test 15: Unsupported function call.
source_code15 = '''value = 10
if value > 0:
    display(value)'''

# Test 16: Unsupported print() keyword argument.
source_code16 = '''value = 10
if value > 0:
    print(value, sep="-")'''

# Test 17: Chained assignment is unsupported.
source_code17 = '''first = second = 10
if first > 0:
    print(first)'''

# Test 18: Nested if statements are outside Program 03's scope.
source_code18 = '''value = 10
if value > 0:
    if value > 5:
        print("Large")'''

# Test 19: elif is represented as a nested if and is unsupported.
source_code19 = '''value = 10
if value > 20:
    print("Large")
elif value > 5:
    print("Medium")
else:
    print("Small")'''

# Test 20: Chained comparisons are unsupported.
source_code20 = '''value = 10
if 0 < value < 20:
    print("In range")'''

# Test 21: Boolean conditions are outside the supported condition subset.
source_code21 = '''value = 10
if value > 0 and value < 20:
    print("In range")'''

# Test 22: Unsupported comparison operator.
source_code22 = '''value = 10
if value in [10, 20]:
    print("Found")'''

# Test 23: String values cannot be used in numeric conditions.
source_code23 = '''message = "Hello"
if message > "A":
    print("Compared")'''

# Test 24: Empty conditional block using pass is unsupported.
source_code24 = '''value = 10
if value > 0:
    pass'''

# Test 25: Invalid Python syntax.
source_code25 = '''value = 10
if value >:
    print(value)'''

# Test 26: Boolean literal assignment is unsupported.
source_code26 = '''ready = True
if ready:
    print("Ready")'''

# Test 27: Assignment to an attribute is unsupported.
source_code27 = '''value = 10
if value > 0:
    result.value = value'''

# Test 28: A string variable may be printed in a branch.
source_code28 = '''message = "Hello"
if 1 < 2:
    print(message)
else:
    print("Other")'''

# Test 29: Adjacent string arguments receive exactly one print separator.
source_code29 = '''value = 10
if value > 0:
    print("Hello", "World")'''


# Test 30: Multiple variable arguments retain Python's default separators.
source_code30 = '''first = 10
second = 20
third = 30
if first < second:
    print(first, second, third)'''

# Test 31: Mixed non-string arguments retain separators.
source_code31 = '''first = 10
second = 20
if first < second:
    print(first, 99, second)'''


# ============================================================
# 3. RUN PROGRAM 03 TEST CASES
# ============================================================

test_cases = [
    {
        "name": "Assignment example - BIGNUMBER",
        "source": source_code,
        "expected": (
            '#R version 3.4.4\n'
            'num1 <- 10\n'
            'num2 <- 20\n'
            'if (num1 > num2) {\n'
            '    bignum <- num1;\n'
            '    cat("Big Number is ", bignum, "\\n")\n'
            '} else {\n'
            '    bignum <- num2;\n'
            '    cat("Big Number is ", bignum, "\\n")\n'
            '}'
        ),
    },
    {
        "name": "Less-than comparison without else",
        "source": source_code2,
        "expected": (
            '#R version 3.4.4\nlow <- 5\nhigh <- 12\n'
            'if (low < high) {\n    cat("Low is smaller", "\\n")\n}'
        ),
    },
    {
        "name": "Greater-than-or-equal comparison",
        "source": source_code3,
        "expected": (
            '#R version 3.4.4\nscore <- 90\n'
            'if (score >= 75) {\n    cat("Passed", "\\n")\n}'
        ),
    },
    {
        "name": "Equality comparison with else",
        "source": source_code4,
        "expected": (
            '#R version 3.4.4\ncode <- 200\n'
            'if (code == 200) {\n    cat("OK", "\\n")\n'
            '} else {\n    cat("Not OK", "\\n")\n}'
        ),
    },
    {
        "name": "Not-equal comparison",
        "source": source_code5,
        "expected": (
            '#R version 3.4.4\nvalue <- 10\n'
            'if (value != 0) {\n    cat("Non-zero", "\\n")\n}'
        ),
    },
    {
        "name": "Statements before and inside conditional",
        "source": source_code6,
        "expected": (
            '#R version 3.4.4\nfirst <- 10\nsecond <- 20\n'
            'cat("Checking values", "\\n")\n'
            'if (first < second) {\n'
            '    result <- first;\n'
            '    cat("Selected ", result, "\\n")\n'
            '} else {\n'
            '    result <- second;\n'
            '    cat("Selected ", result, "\\n")\n}'
        ),
    },
    {
        "name": "Multiple statements in conditional branches",
        "source": source_code7,
        "expected": (
            '#R version 3.4.4\nnumber <- 8\n'
            'if (number > 0) {\n'
            '    label <- "Positive";\n'
            '    cat(label, "\\n")\n'
            '    cat("Value is ", number, "\\n")\n'
            '} else {\n'
            '    label <- "Not positive";\n'
            '    cat(label, "\\n")\n}'
        ),
    },
    {
        "name": "Arithmetic expression in condition",
        "source": source_code8,
        "expected": (
            '#R version 3.4.4\nvalue <- 10\n'
            'if (value+2 > 10) {\n'
            '    cat("Above ten", "\\n")\n'
            '} else {\n    cat("Ten or below", "\\n")\n}'
        ),
    },
    {
        "name": "Division in condition and branch assignment",
        "source": source_code9,
        "expected": (
            '#R version 3.4.4\ntotal <- 30\ncount <- 3\n'
            'if (total / count >= 10) {\n'
            '    average <- total / count;\n'
            '    cat("Average ", average, "\\n")\n'
            '} else {\n    cat("Average is below ten", "\\n")\n}'
        ),
    },
    {
        "name": "Empty source code",
        "source": source_code10,
        "expected": "",
    },
    {
        "name": "Comments and blank lines",
        "source": source_code11,
        "expected": (
            '#R version 3.4.4\nleft <- 4\nright <- 9\n'
            'if (left < right) {\n    cat("Left is smaller", "\\n")\n}'
        ),
    },
    {
        "name": "Empty print statement inside conditional",
        "source": source_code12,
        "expected": (
            '#R version 3.4.4\nvalue <- 1\n'
            'if (value > 0) {\n    cat("\\n")\n}'
        ),
    },
    {
        "name": "Multiplication is unsupported",
        "source": source_code13,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Subtraction is unsupported",
        "source": source_code14,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Unsupported function call",
        "source": source_code15,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "print() keyword argument is unsupported",
        "source": source_code16,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Chained assignment is unsupported",
        "source": source_code17,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Nested if is unsupported",
        "source": source_code18,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "elif is unsupported",
        "source": source_code19,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Chained comparison is unsupported",
        "source": source_code20,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Boolean and condition is unsupported",
        "source": source_code21,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Membership comparison is unsupported",
        "source": source_code22,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "String comparison is unsupported",
        "source": source_code23,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Empty conditional block using pass is unsupported",
        "source": source_code24,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Invalid Python syntax",
        "source": source_code25,
        "expected_error": SyntaxError,
    },
    {
        "name": "Boolean assignment is unsupported",
        "source": source_code26,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Attribute assignment is unsupported",
        "source": source_code27,
        "expected_error": UnsupportedSyntaxError,
    },
    {
        "name": "Print a string variable in a conditional",
        "source": source_code28,
        "expected": (
            '#R version 3.4.4\nmessage <- "Hello"\n'
            'if (1 < 2) {\n    cat(message, "\\n")\n'
            '} else {\n    cat("Other", "\\n")\n}'
        ),
    },
    {
        "name": "Adjacent string arguments receive one separator",
        "source": source_code29,
        "expected": (
            '#R version 3.4.4\nvalue <- 10\n'
            'if (value > 0) {\n    cat("Hello World", "\\n")\n}'
        ),
    },
    {
        "name": "Multiple variable arguments retain print separators",
        "source": source_code30,
        "expected": (
            '#R version 3.4.4\nfirst <- 10\nsecond <- 20\nthird <- 30\n'
            'if (first < second) {\n'
            '    cat(first, " ", second, " ", third, "\\n")\n}'
        ),
    },
    {
        "name": "Mixed non-string arguments retain print separators",
        "source": source_code31,
        "expected": (
            '#R version 3.4.4\nfirst <- 10\nsecond <- 20\n'
            'if (first < second) {\n'
            '    cat(first, " ", 99, " ", second, "\\n")\n}'
        ),
    },
]


def run_tests():
    """Run all Program 03 test cases and print a consistent test report."""
    passed = 0
    failed = 0

    print("=" * 70)
    print("PYTHON TO R-LIKE SCRIPT TRANSPILER - PROGRAM 03: CONDITIONAL IF WITH BLOCK")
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
            print("\nEXPECTED ERROR:" if expected_error else "\nUNEXPECTED ERROR:")
            print(error)

            if expected_error and isinstance(error, expected_error):
                passed += 1
                print("\nRESULT: PASS")
            else:
                failed += 1
                print("\nRESULT: FAIL")
                if expected_error:
                    print(f"Expected: {expected_error.__name__}")

        except Exception as error:
            failed += 1
            print("\nUNEXPECTED ERROR:")
            print(f"{type(error).__name__}: {error}")
            print("\nRESULT: FAIL")

    total = passed + failed

    print("\n" + "=" * 70)
    print("PROGRAM 03 TEST SUMMARY")
    print("=" * 70)
    print(f"Total tests : {total}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print(
        "OVERALL RESULT: ALL TESTS PASSED"
        if failed == 0
        else "OVERALL RESULT: SOME TESTS FAILED"
    )
    print("=" * 70)


if __name__ == "__main__":
    run_tests()
