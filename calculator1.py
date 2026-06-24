import tkinter as tk
import re
import ast
import operator


# ---------- Safe calculation functions ----------
allowed_operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def safe_calculate(expression):
    """
    Safely evaluates basic mathematical expressions.
    Supports: +, -, *, /, %, **, brackets and decimals.
    """

    # Remove commas used as thousand separators
    expression = expression.replace(",", "")

    # Change calculator symbols into Python operators
    expression = expression.replace("×", "*")
    expression = expression.replace("÷", "/")
    expression = expression.replace("^", "**")

    # Convert percentage written after a number:
    # Example: 50% becomes (50/100)
    expression = re.sub(r"(\d+(\.\d+)?)%", r"(\1/100)", expression)

    tree = ast.parse(expression, mode="eval")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Invalid value")

        if isinstance(node, ast.BinOp):
            left = evaluate(node.left)
            right = evaluate(node.right)
            operation = allowed_operators.get(type(node.op))

            if operation is None:
                raise ValueError("Invalid operation")

            if isinstance(node.op, ast.Div) and right == 0:
                raise ZeroDivisionError("Cannot divide by zero")

            return operation(left, right)

        if isinstance(node, ast.UnaryOp):
            operation = allowed_operators.get(type(node.op))

            if operation is None:
                raise ValueError("Invalid operation")

            return operation(evaluate(node.operand))

        raise ValueError("Invalid expression")

    return evaluate(tree)


# ---------- Calculator button functions ----------
def add_to_display(value):
    display.insert(tk.END, value)


def clear_display():
    display.delete(0, tk.END)


def backspace():
    current_text = display.get()
    display.delete(0, tk.END)
    display.insert(0, current_text[:-1])


def calculate_result():
    expression = display.get().strip()

    if not expression:
        return

    try:
        result = safe_calculate(expression)

        # Remove unnecessary .0 from whole-number answers
        if isinstance(result, float) and result.is_integer():
            result = int(result)

        clear_display()
        display.insert(0, str(result))

    except ZeroDivisionError:
        clear_display()
        display.insert(0, "Error: Cannot divide by zero")

    except Exception:
        clear_display()
        display.insert(0, "Error: Invalid expression")


# ---------- Window setup ----------
root = tk.Tk()
root.title("Basic Calculator")
root.geometry("400x570")
root.resizable(False, False)

# Display box
display = tk.Entry(
    root,
    font=("Arial", 24),
    justify="right",
    bd=10,
    relief=tk.GROOVE
)
display.grid(row=0, column=0, columnspan=4, padx=15, pady=20, sticky="nsew")

# Button layout
buttons = [
    ("C", 1, 0, clear_display),
    ("⌫", 1, 1, backspace),
    ("(", 1, 2, lambda: add_to_display("(")),
    (")", 1, 3, lambda: add_to_display(")")),

    ("7", 2, 0, lambda: add_to_display("7")),
    ("8", 2, 1, lambda: add_to_display("8")),
    ("9", 2, 2, lambda: add_to_display("9")),
    ("÷", 2, 3, lambda: add_to_display("÷")),

    ("4", 3, 0, lambda: add_to_display("4")),
    ("5", 3, 1, lambda: add_to_display("5")),
    ("6", 3, 2, lambda: add_to_display("6")),
    ("×", 3, 3, lambda: add_to_display("×")),

    ("1", 4, 0, lambda: add_to_display("1")),
    ("2", 4, 1, lambda: add_to_display("2")),
    ("3", 4, 2, lambda: add_to_display("3")),
    ("-", 4, 3, lambda: add_to_display("-")),

    ("0", 5, 0, lambda: add_to_display("0")),
    (".", 5, 1, lambda: add_to_display(".")),
    (",", 5, 2, lambda: add_to_display(",")),
    ("+", 5, 3, lambda: add_to_display("+")),

    ("%", 6, 0, lambda: add_to_display("%")),
    ("^", 6, 1, lambda: add_to_display("^")),
    ("=", 6, 2, calculate_result),
]

# Create calculator buttons
for text, row, column, command in buttons:
    if text == "=":
        button = tk.Button(
            root,
            text=text,
            font=("Arial", 18, "bold"),
            command=command,
            height=2
        )
        button.grid(row=row, column=column, columnspan=2, padx=5, pady=5, sticky="nsew")

    else:
        button = tk.Button(
            root,
            text=text,
            font=("Arial", 18, "bold"),
            command=command,
            height=2
        )
        button.grid(row=row, column=column, padx=5, pady=5, sticky="nsew")

# Make all rows and columns resize neatly
for i in range(7):
    root.grid_rowconfigure(i, weight=1)

for i in range(4):
    root.grid_columnconfigure(i, weight=1)

# Press Enter to calculate
root.bind("<Return>", lambda event: calculate_result())

root.mainloop()