"""Streamlit interface for the four Python-to-R-like transpilers.

The existing Program 01-04 files remain the only translation engines.
This file loads the selected implementation and provides a web interface.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any


BASE_DIR = Path(__file__).resolve().parent

PROGRAMS: dict[str, dict[str, str]] = {
    "01": {
        "label": "Program 01 — Simple Statement",
        "filename": "01_simple_statement.py",
        "description": "Translate standalone print() statements with string literals.",
        "scope": "print() with zero or one string-literal argument.",
        "example": 'print("Hello, world!")',
    },
    "02": {
        "label": "Program 02 — Arithmetic Expression",
        "filename": "02_arithmetic_expression.py",
        "description": "Translate assignments, addition, division, and print() calls.",
        "scope": "Single-variable assignment, +, /, numeric expressions, and print() arguments.",
        "example": (
            'num1 = 10\n'
            'num2 = 20\n'
            'total = num1 + num2\n'
            'average = total / 2\n'
            'print("Total is", total)\n'
            'print("Average is", average)'
        ),
    },
    "03": {
        "label": "Program 03 — Conditional IF with Block",
        "filename": "03_conditional_if_block.py",
        "description": "Translate if/else blocks with supported comparisons and statements.",
        "scope": "Single comparison conditions, if/else blocks, assignment, and print().",
        "example": (
            'num1 = 10\n'
            'num2 = 20\n'
            'if num1 > num2:\n'
            '    bignum = num1\n'
            '    print("Big Number is", bignum)\n'
            'else:\n'
            '    bignum = num2\n'
            '    print("Big Number is", bignum)'
        ),
    },
    "04": {
        "label": "Program 04 — Looping with Conditional IF Block",
        "filename": "04_looping_if_block.py",
        "description": "Translate for-range loops into while loops, including nested if blocks.",
        "scope": "range(start, stop) with integer literals, modulo, nested if/else, and print(end=...).",
        "example": (
            'print("List of Odd Number 1-100:")\n'
            'print()\n'
            'for num in range(1, 101):\n'
            '    if (num % 2) != 0:\n'
            '        oddnum = num\n'
            '        print(oddnum, end=" ")'
        ),
    },
}

_MODULE_CACHE: dict[str, ModuleType] = {}


def load_program_module(program_id: str) -> ModuleType:
    """Load one existing Program 01-04 module without running its test suite."""
    if program_id not in PROGRAMS:
        raise ValueError(f"Unknown program ID: {program_id}")

    if program_id in _MODULE_CACHE:
        return _MODULE_CACHE[program_id]

    source_path = BASE_DIR / PROGRAMS[program_id]["filename"]
    if not source_path.is_file():
        raise FileNotFoundError(f"Required transpiler file was not found: {source_path}")

    module_name = f"phase2_program_{program_id}"
    spec = importlib.util.spec_from_file_location(module_name, source_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load transpiler module: {source_path.name}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    _MODULE_CACHE[program_id] = module
    return module


def transpile_source(program_id: str, source_code: str) -> str:
    """Run the selected program's existing AST-based transpiler."""
    module = load_program_module(program_id)
    transpiler = module.PythonToRLikeTranspiler()
    return transpiler.transpile(source_code)


INTEGRATION_TESTS: list[dict[str, str]] = [
    {
        "name": "Program 01 — Simple Statement",
        "program_id": "01",
        "source": 'print("Hello, world!")',
        "expected": 'cat("Hello, world!", "\\n")',
    },
    {
        "name": "Program 02 — Arithmetic Expression",
        "program_id": "02",
        "source": 'first = 10\nsecond = 20\ntotal = first + second\nprint("Total is", total)',
        "expected": 'first <- 10\nsecond <- 20\ntotal <- first+second\ncat("Total is ", total, "\\n")',
    },
    {
        "name": "Program 03 — Conditional IF with Block",
        "program_id": "03",
        "source": 'value = 10\nif value > 0:\n    print("Positive")\nelse:\n    print("Not positive")',
        "expected": (
            '#R version 3.4.4\n'
            'value <- 10\n'
            'if (value > 0) {\n'
            '    cat("Positive", "\\n")\n'
            '} else {\n'
            '    cat("Not positive", "\\n")\n'
            '}'
        ),
    },
    {
        "name": "Program 04 — Looping with Conditional IF Block",
        "program_id": "04",
        "source": 'for num in range(1, 4):\n    if num % 2 != 0:\n        print(num, end=" ")',
        "expected": (
            '#R version 3.4.4\n'
            'num <- 1\n'
            'while (num <= 3) {\n'
            '    sisa <- (num %% 2);\n'
            '    if (sisa != 0) {\n'
            '        cat(num, " ");\n'
            '    }\n'
            '    num <- num + 1\n'
            '}'
        ),
    },
]


def run_integration_tests() -> bool:
    """Smoke-test that all four existing transpilers load and work together."""
    passed = 0
    failed = 0

    print("=" * 72)
    print("PHASE 2 INTEGRATION TESTS — PYTHON TO R-LIKE TRANSPILER")
    print("=" * 72)

    for index, test_case in enumerate(INTEGRATION_TESTS, start=1):
        print(f"\nTEST {index}: {test_case['name']}")
        print("-" * 72)
        try:
            actual = transpile_source(test_case["program_id"], test_case["source"])
        except Exception as error:  # Report integration failures with their details.
            failed += 1
            print(f"ERROR: {type(error).__name__}: {error}")
            print("RESULT: FAIL")
            continue

        if actual == test_case["expected"]:
            passed += 1
            print("RESULT: PASS")
        else:
            failed += 1
            print("RESULT: FAIL")
            print("EXPECTED OUTPUT:")
            print(test_case["expected"])
            print("ACTUAL OUTPUT:")
            print(actual)

    print("\n" + "=" * 72)
    print("PHASE 2 INTEGRATION TEST SUMMARY")
    print("=" * 72)
    print(f"Total tests : {len(INTEGRATION_TESTS)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print("OVERALL RESULT: " + ("ALL TESTS PASSED" if failed == 0 else "SOME TESTS FAILED"))
    print("=" * 72)
    return failed == 0


def main() -> None:
    """Launch the Streamlit web interface."""
    try:
        import streamlit as st
    except ImportError as error:
        raise SystemExit(
            "Streamlit is not installed. Run: "
            "python -m pip install -r phase2-python-to-r-like-transpiler/requirements.txt"
        ) from error

    st.set_page_config(
        page_title="Python to R-Like Transpiler",
        page_icon="🔁",
        layout="wide",
    )

    st.title("Python to R-Like Transpiler")
    st.caption(
        "AST-based source-to-source translation for the four Compilation Techniques Project 2 programs."
    )

    with st.sidebar:
        st.header("Transpiler settings")
        selected_program = st.selectbox(
            "Choose program",
            options=list(PROGRAMS),
            format_func=lambda program_id: PROGRAMS[program_id]["label"],
        )
        configuration = PROGRAMS[selected_program]
        st.markdown(f"**Description**\n\n{configuration['description']}")
        st.markdown(f"**Supported scope**\n\n{configuration['scope']}")
        st.divider()
        st.caption("The transpiler converts source code only. It does not execute Python or R-like code.")

    source_state_key = f"python_source_{selected_program}"
    if source_state_key not in st.session_state:
        st.session_state[source_state_key] = configuration["example"]

    st.subheader(configuration["label"])
    source_column, output_column = st.columns(2, gap="large")

    with source_column:
        st.markdown("#### Python source code")
        source_code = st.text_area(
            "Enter or edit Python source code",
            key=source_state_key,
            height=430,
            label_visibility="collapsed",
            placeholder="Enter Python source code here...",
        )
        run_clicked = st.button(
            "Transpile to R-Like",
            type="primary",
            use_container_width=True,
        )

    results: dict[str, dict[str, Any]] = st.session_state.setdefault("transpile_results", {})

    if run_clicked:
        try:
            generated_code = transpile_source(selected_program, source_code)
            results[selected_program] = {
                "source": source_code,
                "output": generated_code,
                "error": None,
            }
        except Exception as error:
            # Each Program defines its own UnsupportedSyntaxError class. Catching
            # Exception here keeps the UI responsive and shows the diagnostic.
            results[selected_program] = {
                "source": source_code,
                "output": None,
                "error": f"{type(error).__name__}: {error}",
            }

    with output_column:
        st.markdown("#### Generated R-like code")
        current_result = results.get(selected_program)
        if current_result and current_result["source"] == source_code:
            if current_result["error"]:
                st.error(current_result["error"])
            else:
                generated_code = current_result["output"] or ""
                if generated_code:
                    st.code(generated_code, language="r", line_numbers=True)
                else:
                    st.info("The source code is valid and generated an empty output.")
                st.download_button(
                    "Download R-like code",
                    data=generated_code,
                    file_name=f"program_{selected_program}_output.R",
                    mime="text/plain",
                    use_container_width=True,
                )
        else:
            st.info("Your generated R-like code will appear here after transpilation.")

    st.divider()
    st.caption(
        "Note: each program supports a defined subset of Python syntax. "
        "Unsupported constructs are reported instead of being silently ignored."
    )


if __name__ == "__main__":
    if "--test" in sys.argv[1:]:
        raise SystemExit(0 if run_integration_tests() else 1)
    main()
