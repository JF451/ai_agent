# calculator/main.pyimport sys
import sys
from pkg.calculator import evaluate


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py '<expression>'")
        sys.exit(1)

    expression = sys.argv[1]

    try:
        result = evaluate(expression)
        print(result)
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()