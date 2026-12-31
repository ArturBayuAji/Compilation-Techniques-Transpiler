import ast
import json


# ============================================================
# PROJECT 2 - COMPILATION TECHNIQUES
# PYTHON TO R-LIKE SCRIPT TRANSPILER
# PROGRAM 04: LOOPING WITH CONDITIONAL IF BLOCK
# ============================================================


class UnsupportedSyntaxError(Exception):
    """Raised when valid Python syntax is outside Program 04's scope."""


class PythonToRLikeTranspiler(ast.NodeVisitor):
    """Translate the supported Python loop-and-conditional subset to R-like code."""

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
        ast.Mod: " %% ",
    }

    def __init__(self):
        self.output = []
        self.indent_level = 0
        self.variable_types = {}
        self.loop_depth = 0
        self.active_loop_variable = None
        self.modulo_temp_name = "sisa"

    def transpile(self, source_code):
        """Parse Python source, visit its AST, and return generated R-like code."""
        self.output = []
        self.indent_level = 0
        self.variable_types = {}
        self.loop_depth = 0
        self.active_loop_variable = None

        try:
            syntax_tree = ast.parse(source_code)
        except SyntaxError as error:
            raise SyntaxError(
                f"Invalid Python syntax at line {error.lineno}: {error.msg}"
            ) from error

        if not syntax_tree.body:
            return ""

        # Keep the lecturer's `sisa` name unless the source already uses it.
        # This avoids overwriting a user variable when translating modulo conditions.
        source_names = {
            node.id for node in ast.walk(syntax_tree) if isinstance(node, ast.Name)
        }
        self.modulo_temp_name = "sisa"
        if self.modulo_temp_name in source_names:
            suffix = 1
            while f"sisa_temp_{suffix}" in source_names:
                suffix += 1
            self.modulo_temp_name = f"sisa_temp_{suffix}"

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
        """Translate assignment to exactly one simple variable."""
        if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: Program 04 supports assignment "
                "to one variable only."
            )

        variable_name = node.targets[0].id
        if self.loop_depth > 0 and variable_name == self.active_loop_variable:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: assignment to active loop variable "
                f"'{variable_name}' is not supported in Program 04."
            )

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
                "are supported in Program 04."
            )
        self._translate_print(node.value)

    def visit_For(self, node):
        """Translate for-variable-in-range(start, stop) into a while loop."""
        if self.loop_depth > 0:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: nested for loops are not supported in Program 04."
            )

        if not isinstance(node.target, ast.Name):
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: for-loop target must be one variable."
            )

        if node.orelse:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: for-else statements are not supported in Program 04."
            )

        if not (
            isinstance(node.iter, ast.Call)
            and isinstance(node.iter.func, ast.Name)
            and node.iter.func.id == "range"
        ):
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: Program 04 supports for loops using range()."
            )

        if node.iter.keywords:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: range() keyword arguments are not supported."
            )

        if len(node.iter.args) != 2:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: range() must have exactly two arguments "
                "(start, stop); a step argument is not supported."
            )

        start_value = self._read_integer_literal(node.iter.args[0], "range start")
        stop_value = self._read_integer_literal(node.iter.args[1], "range stop")
        loop_variable = node.target.id

        if not node.body:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: empty for-loop bodies are not supported."
            )

        previous_types = dict(self.variable_types)
        self._emit(f"{loop_variable} <- {start_value}")
        self.variable_types[loop_variable] = "numeric"

        # Python range(start, stop) excludes stop. With its default positive
        # step of one, the equivalent R-like while bound is stop - 1.
        final_value = stop_value - 1
        self._emit(f"while ({loop_variable} <= {final_value}) {{")
        self.indent_level += 1
        self.loop_depth += 1
        previous_loop_variable = self.active_loop_variable
        self.active_loop_variable = loop_variable
        try:
            self._visit_block(node.body)
            # Match the lecturer's example: increment once at the end of the loop.
            self._emit(f"{loop_variable} <- {loop_variable} + 1")
        finally:
            self.loop_depth -= 1
            self.indent_level -= 1
            self.active_loop_variable = previous_loop_variable
        self._emit("}")

        body_types = dict(self.variable_types)
        # A range may execute zero times, so only retain body-derived types when
        # they agree with the state before entering the loop.
        merged = {}
        for name in previous_types.keys() | body_types.keys():
            before = previous_types.get(name, "unknown")
            after = body_types.get(name, "unknown")
            if name == loop_variable:
                merged[name] = "numeric"
            elif before == after:
                merged[name] = before
            else:
                merged[name] = "unknown"
        self.variable_types = merged

    def visit_If(self, node):
        """Translate nested if/else blocks used inside the looping example."""
        # In Python's AST, elif is represented as an If nested in orelse at the
        # same indentation level. Explicit nested if blocks are indented further.
        if (
            node.orelse
            and len(node.orelse) == 1
            and isinstance(node.orelse[0], ast.If)
            and node.orelse[0].col_offset == node.col_offset
        ):
            raise UnsupportedSyntaxError(
                f"Line {node.orelse[0].lineno}: elif statements are not supported "
                "in Program 04."
            )

        condition = self._translate_condition(node.test)
        if not node.body:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: empty if blocks are not supported in Program 04."
            )

        previous_types = dict(self.variable_types)
        self._emit(f"if ({condition}) {{")
        self.indent_level += 1
        self._visit_block(node.body)
        true_branch_types = dict(self.variable_types)
        self.indent_level -= 1

        if node.orelse:
            if not node.orelse:
                raise UnsupportedSyntaxError(
                    f"Line {node.lineno}: empty else blocks are not supported."
                )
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
        """Reject Python syntax without an explicit translation rule."""
        line_number = getattr(node, "lineno", None)
        location = f"Line {line_number}: " if line_number is not None else ""
        raise UnsupportedSyntaxError(
            f"{location}Python construct '{type(node).__name__}' "
            "is not supported in Program 04."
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
                "Empty blocks are not supported in Program 04."
            )
        for statement in statements:
            self.visit(statement)

    def _read_integer_literal(self, node, label):
        """Read an integer literal, including a signed integer literal."""
        if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool):
            return node.value

        if (
            isinstance(node, ast.UnaryOp)
            and isinstance(node.op, (ast.UAdd, ast.USub))
            and isinstance(node.operand, ast.Constant)
            and isinstance(node.operand.value, int)
            and not isinstance(node.operand.value, bool)
        ):
            value = node.operand.value
            return value if isinstance(node.op, ast.UAdd) else -value

        raise UnsupportedSyntaxError(
            f"Line {getattr(node, 'lineno', '?')}: {label} must be an integer literal "
            "in Program 04."
        )

    def _merge_branch_types(self, first, second):
        """Keep a known type only when both conditional paths agree."""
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
        """Translate supported literals, identifiers, and arithmetic expressions."""
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or node.value is None:
                raise UnsupportedSyntaxError(
                    f"Line {getattr(node, 'lineno', '?')}: boolean and None values "
                    "are not supported in Program 04 expressions."
                )
            if isinstance(node.value, str):
                return json.dumps(node.value, ensure_ascii=False)
            if isinstance(node.value, (int, float)):
                return repr(node.value)

        if isinstance(node, ast.Name):
            return node.id

        if isinstance(node, ast.UnaryOp):
            if not isinstance(node.op, (ast.UAdd, ast.USub)):
                raise UnsupportedSyntaxError(
                    f"Line {getattr(node, 'lineno', '?')}: unary operator "
                    f"'{type(node.op).__name__}' is not supported in Program 04."
                )
            if self._infer_type(node.operand) == "string":
                raise UnsupportedSyntaxError(
                    f"Line {getattr(node, 'lineno', '?')}: string values cannot be "
                    "used with unary arithmetic operators in Program 04."
                )
            operator = "+" if isinstance(node.op, ast.UAdd) else "-"
            return f"{operator}{self._translate_expression(node.operand)}"

        if isinstance(node, ast.BinOp):
            operator_type = type(node.op)
            if operator_type not in self.ARITHMETIC_OPERATORS:
                raise UnsupportedSyntaxError(
                    f"Line {getattr(node, 'lineno', '?')}: arithmetic operator "
                    f"'{operator_type.__name__}' is not supported in Program 04."
                )
            if (
                self._infer_type(node.left) == "string"
                or self._infer_type(node.right) == "string"
            ):
                raise UnsupportedSyntaxError(
                    f"Line {getattr(node, 'lineno', '?')}: string values cannot "
                    "be used as arithmetic operands in Program 04."
                )
            operator = self.ARITHMETIC_OPERATORS[operator_type]
            expression = (
                f"{self._translate_expression(node.left)}"
                f"{operator}"
                f"{self._translate_expression(node.right)}"
            )
            if isinstance(node.op, ast.Mod):
                return f"({expression})"
            return expression

        raise UnsupportedSyntaxError(
            f"Line {getattr(node, 'lineno', '?')}: expression "
            f"'{type(node).__name__}' is not supported in Program 04."
        )

    def _infer_type(self, node):
        """Track simple numeric and string assignments for safe expression checks."""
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

    def _translate_condition(self, node):
        """Translate one supported comparison expression."""
        if not isinstance(node, ast.Compare):
            raise UnsupportedSyntaxError(
                f"Line {getattr(node, 'lineno', '?')}: condition must be "
                "one comparison expression in Program 04."
            )
        if len(node.ops) != 1 or len(node.comparators) != 1:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: chained comparisons are not supported "
                "in Program 04."
            )

        operator_type = type(node.ops[0])
        if operator_type not in self.COMPARISON_OPERATORS:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: comparison operator '{operator_type.__name__}' "
                "is not supported in Program 04."
            )

        right = node.comparators[0]
        if self._infer_type(node.left) == "string" or self._infer_type(right) == "string":
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: string values cannot be used in numeric "
                "conditions in Program 04."
            )

        # The lecturer's LISTODDNUMBER example materializes modulo into the
        # temporary variable `sisa` before evaluating the condition.
        left_is_modulo = isinstance(node.left, ast.BinOp) and isinstance(node.left.op, ast.Mod)
        right_is_modulo = isinstance(right, ast.BinOp) and isinstance(right.op, ast.Mod)
        if left_is_modulo and right_is_modulo:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: only one modulo expression may appear "
                "in a comparison in Program 04."
            )

        if left_is_modulo:
            modulo_expression = self._translate_expression(node.left)
            self._emit(f"{self.modulo_temp_name} <- {modulo_expression};")
            left_expression = self.modulo_temp_name
        else:
            left_expression = self._translate_expression(node.left)

        if right_is_modulo:
            modulo_expression = self._translate_expression(right)
            self._emit(f"{self.modulo_temp_name} <- {modulo_expression};")
            right_expression = self.modulo_temp_name
        else:
            right_expression = self._translate_expression(right)

        operator = self.COMPARISON_OPERATORS[operator_type]
        return f"{left_expression} {operator} {right_expression}"

    def _translate_print(self, node):
        """Translate print() with Python's default separators and end behavior."""
        if not isinstance(node.func, ast.Name) or node.func.id != "print":
            if isinstance(node.func, ast.Name):
                function_name = node.func.id
            else:
                function_name = "<expression>"
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: function '{function_name}()' "
                "is not supported in Program 04."
            )

        end_value = "\n"
        for keyword in node.keywords:
            if keyword.arg != "end":
                keyword_name = keyword.arg or "**kwargs"
                raise UnsupportedSyntaxError(
                    f"Line {node.lineno}: print() keyword argument '{keyword_name}' "
                    "is not supported in Program 04."
                )
            if not (isinstance(keyword.value, ast.Constant) and isinstance(keyword.value.value, str)):
                raise UnsupportedSyntaxError(
                    f"Line {node.lineno}: print() end must be a string literal "
                    "in Program 04."
                )
            end_value = keyword.value.value

        if len(node.keywords) > 1:
            raise UnsupportedSyntaxError(
                f"Line {node.lineno}: print() supports only one end argument "
                "in Program 04."
            )

        if not node.args:
            output = f'cat({json.dumps(end_value, ensure_ascii=False)})'
            if end_value != "\n":
                output += ";"
            self._emit(output)
            return

        # Merge adjacent string literals, then insert Python's default spaces
        # between all remaining positional arguments.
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
                        value += " "
                translated_arguments.append(json.dumps(value, ensure_ascii=False))
            else:
                translated_arguments.append(self._translate_expression(argument))
                if (
                    index < len(normalized_arguments) - 1
                    and not isinstance(normalized_arguments[index + 1], str)
                ):
                    translated_arguments.append('" "')

        translated_arguments.append(json.dumps(end_value, ensure_ascii=False))
        output = f"cat({', '.join(translated_arguments)})"
        if end_value != "\n":
            output += ";"
        self._emit(output)


# ============================================================
# 2. SAMPLE PYTHON INPUTS
# ============================================================

# Main example from the lecturer's Project 2 assignment (Program LISTODDNUMBER).
source_code = '''# Program LISTODDNUMBER
print("List of Odd Number 1-100:")
print()
for num in range(1, 101):
    if (num % 2) != 0:
        oddnum = num
        print(oddnum, end=" ")'''

# Test 2: A short range with the loop variable printed on one line.
source_code2 = '''for value in range(1, 4):
    print(value, end=" ")'''

# Test 3: The range begins at zero.
source_code3 = '''for index in range(0, 3):
    print(index)'''

# Test 4: A loop with a different variable name and an assignment.
source_code4 = '''for counter in range(2, 5):
    result = counter + 10
    print(result)'''

# Test 5: A conditional with an else block inside the loop.
source_code5 = '''for number in range(1, 4):
    if number % 2 == 0:
        print("Even")
    else:
        print("Odd")'''

# Test 6: Modulo expression used directly in an if condition.
source_code6 = '''for number in range(1, 5):
    if number % 2 != 0:
        print(number, end=" ")'''

# Test 7: Statements before and after a loop.
source_code7 = '''print("Start")
for item in range(1, 3):
    print(item)
print("Finished")'''

# Test 8: Comments and blank lines are ignored.
source_code8 = '''# Loop example

for item in range(1, 3):
    # Display each item
    print(item)

# End'''

# Test 9: Empty input produces empty output.
source_code9 = ''''''

# Test 10: An empty print inside the loop emits a newline.
source_code10 = '''for item in range(1, 3):
    print()'''

# Test 11: A negative range start is supported.
source_code11 = '''for item in range(-2, 2):
    print(item)'''

# Test 12: A zero-iteration range keeps the while condition false.
source_code12 = '''for item in range(5, 5):
    print(item)'''

# Test 13: Division and addition can be used inside the loop.
source_code13 = '''for item in range(1, 3):
    result = item / 2 + 1
    print(result)'''

# Test 14: Multiple print arguments retain separators.
source_code14 = '''for item in range(1, 3):
    print("Item", item, "ready", end=" ")'''

# Test 15: Nested conditional blocks are supported.
source_code15 = '''for item in range(1, 3):
    if item > 0:
        if item < 2:
            print("First")
        else:
            print("Second")'''

# Test 16: A loop can contain assignments and print calls after an if block.
source_code16 = '''for item in range(1, 3):
    if item > 0:
        label = "positive"
    print(label)'''

# Test 17: Multiplication is outside the supported arithmetic subset.
source_code17 = '''for item in range(1, 3):
    result = item * 2'''

# Test 18: Subtraction is outside the supported arithmetic subset.
source_code18 = '''for item in range(1, 3):
    result = item - 1'''

# Test 19: A range step argument is unsupported.
source_code19 = '''for item in range(1, 10, 2):
    print(item)'''

# Test 20: range() with one argument is unsupported by this project subset.
source_code20 = '''for item in range(5):
    print(item)'''

# Test 21: Range bounds must be integer literals.
source_code21 = '''start = 1
for item in range(start, 5):
    print(item)'''

# Test 22: A non-range iterable is unsupported.
source_code22 = '''for item in values:
    print(item)'''

# Test 23: A loop target must be one simple variable.
source_code23 = '''for first, second in range(1, 3):
    print(first)'''

# Test 24: Nested for loops are unsupported.
source_code24 = '''for first in range(1, 3):
    for second in range(1, 3):
        print(second)'''

# Test 25: Python for-else is unsupported.
source_code25 = '''for item in range(1, 3):
    print(item)
else:
    print("Done")'''

# Test 26: elif is outside the supported conditional subset.
source_code26 = '''for item in range(1, 3):
    if item > 5:
        print("Large")
    elif item > 2:
        print("Medium")
    else:
        print("Small")'''

# Test 27: Chained comparisons are unsupported.
source_code27 = '''for item in range(1, 3):
    if 0 < item < 5:
        print(item)'''

# Test 28: Boolean and/or conditions are unsupported.
source_code28 = '''for item in range(1, 3):
    if item > 0 and item < 5:
        print(item)'''

# Test 29: print() sep keyword is unsupported.
source_code29 = '''for item in range(1, 3):
    print(item, sep="-")'''

# Test 30: print() end must be a string literal.
source_code30 = '''ending = " "
for item in range(1, 3):
    print(item, end=ending)'''

# Test 31: A break statement is unsupported.
source_code31 = '''for item in range(1, 3):
    break'''

# Test 32: A while statement is not part of the Python input subset.
source_code32 = '''while True:
    print("Hello")'''

# Test 33: String values cannot be used in arithmetic expressions.
source_code33 = '''message = "hello"
for item in range(1, 3):
    result = message % item'''

# Test 34: Invalid Python syntax is reported.
source_code34 = '''for item in range(1, 3)
    print(item)'''

# Test 35: A Boolean range bound is not an integer literal for this subset.
source_code35 = '''for item in range(True, 3):
    print(item)'''

# Test 36: Reassigning the active loop variable could change while-loop control.
source_code36 = '''for item in range(1, 4):
    item = item + 10
    print(item)'''

# Test 37: A source variable named sisa must not be overwritten by the modulo helper.
source_code37 = '''sisa = 99
for num in range(1, 3):
    if num % 2 != 0:
        print(sisa)'''

# Test 38: A source variable named sisa may also be used on the other side of a modulo comparison.
source_code38 = '''sisa = 1
for num in range(1, 3):
    if num % 2 == sisa:
        print("Match")'''


# ============================================================
# 3. RUN PROGRAM 04 TEST CASES
# ============================================================

test_cases = [
    {
        "name": "Assignment example - LISTODDNUMBER",
        "source": source_code,
        "expected": (
            '#R version 3.4.4\n'
            'cat("List of Odd Number 1-100:", "\\n")\n'
            'cat("\\n")\n'
            'num <- 1\n'
            'while (num <= 100) {\n'
            '    sisa <- (num %% 2);\n'
            '    if (sisa != 0) {\n'
            '        oddnum <- num;\n'
            '        cat(oddnum, " ");\n'
            '    }\n'
            '    num <- num + 1\n'
            '}'
        ),
    },
    {
        "name": "Short range with print end",
        "source": source_code2,
        "expected": (
            '#R version 3.4.4\nvalue <- 1\nwhile (value <= 3) {\n'
            '    cat(value, " ");\n    value <- value + 1\n}'
        ),
    },
    {
        "name": "Range beginning at zero",
        "source": source_code3,
        "expected": (
            '#R version 3.4.4\nindex <- 0\nwhile (index <= 2) {\n'
            '    cat(index, "\\n")\n    index <- index + 1\n}'
        ),
    },
    {
        "name": "Different loop variable and assignment",
        "source": source_code4,
        "expected": (
            '#R version 3.4.4\ncounter <- 2\nwhile (counter <= 4) {\n'
            '    result <- counter+10;\n    cat(result, "\\n")\n'
            '    counter <- counter + 1\n}'
        ),
    },
    {
        "name": "Conditional with else inside loop",
        "source": source_code5,
        "expected": (
            '#R version 3.4.4\nnumber <- 1\nwhile (number <= 3) {\n'
            '    sisa <- (number %% 2);\n'
            '    if (sisa == 0) {\n'
            '        cat("Even", "\\n")\n'
            '    } else {\n        cat("Odd", "\\n")\n    }\n'
            '    number <- number + 1\n}'
        ),
    },
    {
        "name": "Modulo expression in if condition",
        "source": source_code6,
        "expected": (
            '#R version 3.4.4\nnumber <- 1\nwhile (number <= 4) {\n'
            '    sisa <- (number %% 2);\n'
            '    if (sisa != 0) {\n'
            '        cat(number, " ");\n    }\n'
            '    number <- number + 1\n}'
        ),
    },
    {
        "name": "Statements before and after loop",
        "source": source_code7,
        "expected": (
            '#R version 3.4.4\ncat("Start", "\\n")\nitem <- 1\n'
            'while (item <= 2) {\n    cat(item, "\\n")\n'
            '    item <- item + 1\n}\ncat("Finished", "\\n")'
        ),
    },
    {
        "name": "Comments and blank lines",
        "source": source_code8,
        "expected": (
            '#R version 3.4.4\nitem <- 1\nwhile (item <= 2) {\n'
            '    cat(item, "\\n")\n    item <- item + 1\n}'
        ),
    },
    {
        "name": "Empty source code",
        "source": source_code9,
        "expected": "",
    },
    {
        "name": "Empty print statement inside loop",
        "source": source_code10,
        "expected": (
            '#R version 3.4.4\nitem <- 1\nwhile (item <= 2) {\n'
            '    cat("\\n")\n    item <- item + 1\n}'
        ),
    },
    {
        "name": "Negative range start",
        "source": source_code11,
        "expected": (
            '#R version 3.4.4\nitem <- -2\nwhile (item <= 1) {\n'
            '    cat(item, "\\n")\n    item <- item + 1\n}'
        ),
    },
    {
        "name": "Zero-iteration range",
        "source": source_code12,
        "expected": (
            '#R version 3.4.4\nitem <- 5\nwhile (item <= 4) {\n'
            '    cat(item, "\\n")\n    item <- item + 1\n}'
        ),
    },
    {
        "name": "Division and addition inside loop",
        "source": source_code13,
        "expected": (
            '#R version 3.4.4\nitem <- 1\nwhile (item <= 2) {\n'
            '    result <- item / 2+1;\n    cat(result, "\\n")\n'
            '    item <- item + 1\n}'
        ),
    },
    {
        "name": "Multiple print arguments with custom end",
        "source": source_code14,
        "expected": (
            '#R version 3.4.4\nitem <- 1\nwhile (item <= 2) {\n'
            '    cat("Item ", item, " ready", " ");\n'
            '    item <- item + 1\n}'
        ),
    },
    {
        "name": "Nested conditional blocks",
        "source": source_code15,
        "expected": (
            '#R version 3.4.4\nitem <- 1\nwhile (item <= 2) {\n'
            '    if (item > 0) {\n        if (item < 2) {\n'
            '            cat("First", "\\n")\n        } else {\n'
            '            cat("Second", "\\n")\n        }\n    }\n'
            '    item <- item + 1\n}'
        ),
    },
    {
        "name": "Statements after a conditional inside loop",
        "source": source_code16,
        "expected": (
            '#R version 3.4.4\nitem <- 1\nwhile (item <= 2) {\n'
            '    if (item > 0) {\n        label <- "positive";\n'
            '    }\n    cat(label, "\\n")\n'
            '    item <- item + 1\n}'
        ),
    },
    {"name": "Multiplication is unsupported", "source": source_code17, "expected_error": UnsupportedSyntaxError},
    {"name": "Subtraction is unsupported", "source": source_code18, "expected_error": UnsupportedSyntaxError},
    {"name": "Range step argument is unsupported", "source": source_code19, "expected_error": UnsupportedSyntaxError},
    {"name": "One-argument range is unsupported", "source": source_code20, "expected_error": UnsupportedSyntaxError},
    {"name": "Range bounds must be integer literals", "source": source_code21, "expected_error": UnsupportedSyntaxError},
    {"name": "Non-range iterable is unsupported", "source": source_code22, "expected_error": UnsupportedSyntaxError},
    {"name": "Multiple loop targets are unsupported", "source": source_code23, "expected_error": UnsupportedSyntaxError},
    {"name": "Nested for loops are unsupported", "source": source_code24, "expected_error": UnsupportedSyntaxError},
    {"name": "For-else is unsupported", "source": source_code25, "expected_error": UnsupportedSyntaxError},
    {"name": "elif is unsupported", "source": source_code26, "expected_error": UnsupportedSyntaxError},
    {"name": "Chained comparison is unsupported", "source": source_code27, "expected_error": UnsupportedSyntaxError},
    {"name": "Boolean and condition is unsupported", "source": source_code28, "expected_error": UnsupportedSyntaxError},
    {"name": "print sep keyword is unsupported", "source": source_code29, "expected_error": UnsupportedSyntaxError},
    {"name": "print end must be a string literal", "source": source_code30, "expected_error": UnsupportedSyntaxError},
    {"name": "Break statement is unsupported", "source": source_code31, "expected_error": UnsupportedSyntaxError},
    {"name": "Python while statement is unsupported", "source": source_code32, "expected_error": UnsupportedSyntaxError},
    {"name": "String arithmetic is unsupported", "source": source_code33, "expected_error": UnsupportedSyntaxError},
    {"name": "Invalid Python syntax", "source": source_code34, "expected_error": SyntaxError},
    {"name": "Boolean range bound is unsupported", "source": source_code35, "expected_error": UnsupportedSyntaxError},
    {"name": "Reassignment to active loop variable is unsupported", "source": source_code36, "expected_error": UnsupportedSyntaxError},
    {
        "name": "Modulo helper does not overwrite a source variable named sisa",
        "source": source_code37,
        "expected": (
            "#R version 3.4.4\n"
            "sisa <- 99\n"
            "num <- 1\n"
            "while (num <= 2) {\n"
            "    sisa_temp_1 <- (num %% 2);\n"
            "    if (sisa_temp_1 != 0) {\n"
            "        cat(sisa, \"\\n\")\n"
            "    }\n"
            "    num <- num + 1\n"
            "}"
        ),
    },
    {
        "name": "Modulo helper does not shadow sisa in the comparison",
        "source": source_code38,
        "expected": (
            "#R version 3.4.4\n"
            "sisa <- 1\n"
            "num <- 1\n"
            "while (num <= 2) {\n"
            "    sisa_temp_1 <- (num %% 2);\n"
            "    if (sisa_temp_1 == sisa) {\n"
            "        cat(\"Match\", \"\\n\")\n"
            "    }\n"
            "    num <- num + 1\n"
            "}"
        ),
    },
]


def run_tests():
    """Run all Program 04 tests and print a consistent test report."""
    passed = 0
    failed = 0

    print("=" * 70)
    print("PYTHON TO R-LIKE SCRIPT TRANSPILER - PROGRAM 04: LOOPING WITH CONDITIONAL IF BLOCK")
    print("=" * 70)

    for index, test_case in enumerate(test_cases, start=1):
        print(f"\nTEST {index}: {test_case['name']}")
        print("-" * 70)
        print("PYTHON SOURCE CODE:")
        print(test_case["source"] if test_case["source"] else "(empty source)")

        transpiler = PythonToRLikeTranspiler()
        expected_error = test_case.get("expected_error")

        try:
            actual_output = transpiler.transpile(test_case["source"])

            if expected_error is not None:
                failed += 1
                print("\nGENERATED R-LIKE CODE:")
                print(actual_output if actual_output else "(empty output)")
                print("\nRESULT: FAIL")
                print(
                    f"Expected error: {expected_error.__name__}, "
                    "but transpilation succeeded."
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
    print("PROGRAM 04 TEST SUMMARY")
    print("=" * 70)
    print(f"Total tests : {len(test_cases)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    if failed == 0:
        print("OVERALL RESULT: ALL TESTS PASSED")
    else:
        print("OVERALL RESULT: SOME TESTS FAILED")
    print("=" * 70)

    return failed == 0


if __name__ == "__main__":
    run_tests()
