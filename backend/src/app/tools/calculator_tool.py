
import ast
import operator

from langchain.tools import tool


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def evaluate_node(node):

    if isinstance(node, ast.Constant):

        if type(node.value) not in (int, float):
            raise ValueError("Only numeric values are allowed")

        return node.value

    if isinstance(node, ast.BinOp):

        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported mathematical operator")

        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        if isinstance(node.op, ast.Pow):
            raise ValueError("Power operations are not supported")

        return operation(left, right)

    if isinstance(node, ast.UnaryOp):

        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported unary operator")

        return operation(evaluate_node(node.operand))

    raise ValueError("Invalid mathematical expression")


@tool
def calculator(expression: str) -> str:
    """
    Perform basic mathematical calculations.

    Use this tool when the user asks for arithmetic,
    totals, percentages, division, multiplication,
    subtraction, or addition.

    Supports +, -, *, /, // and %.
    """

    try:

        if len(expression) > 100:
            return "Expression is too long."

        tree = ast.parse(
            expression,
            mode="eval"
        )

        result = evaluate_node(tree.body)

        if isinstance(result, float) and not result.is_integer():
            if not (-1e100 < result < 1e100):
                return "Result is outside the supported range."

        if isinstance(result, int) and result.bit_length() > 256:
            return "Result is outside the supported range."

        return f"Calculation result: {result}"

    except ZeroDivisionError:

        return "Cannot divide by zero."

    except (ValueError, SyntaxError, OverflowError) as error:

        return f"Calculation error: {str(error)}"
