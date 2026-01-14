from __future__ import annotations

from typing import Any


def parse_literal(token: str) -> Any:
    """Parse a literal token from user input.

    Supported literals:
    - strings in double quotes: "Sergei"
    - booleans: true/false (case-insensitive)
    - integers: 0, 28, -5

    Args:
        token: Raw token from user input.

    Returns:
        Parsed Python value (str, bool or int).

    Raises:
        ValueError: If token cannot be parsed.
    """
    token = token.strip()
    if len(token) >= 2 and token[0] == '"' and token[-1] == '"':
        return token[1:-1]

    low = token.lower()
    if low == "true":
        return True
    if low == "false":
        return False

    try:
        if token.startswith(("+", "-")):
            rest = token[1:]
            if rest.isdigit():
                return int(token)
        if token.isdigit():
            return int(token)
    except ValueError:
        pass

    raise ValueError(f'Некорректное значение: "{token}". Попробуйте снова.')


def _split_commas_preserve_quotes(line: str) -> list[str]:
    """Split a comma-separated list preserving quoted substrings.

    Args:
        line: Raw comma-separated expression.

    Returns:
        List of tokens with surrounding quotes preserved for strings.
    """
    out: list[str] = []
    buf: list[str] = []
    in_quotes = False

    for ch in line:
        if ch == '"':
            in_quotes = not in_quotes
            buf.append(ch)
            continue
        if ch == "," and not in_quotes:
            token = "".join(buf).strip()
            out.append(token)
            buf = []
            continue
        buf.append(ch)

    token = "".join(buf).strip()
    out.append(token)

    if len(out) == 1 and out[0] == "":
        return []
    return out


def parse_values(inner: str) -> list[Any]:
    """Parse values inside VALUES(...).

    Args:
        inner: Content inside parentheses.

    Returns:
        List of parsed values.

    Raises:
        ValueError: If any value token is invalid.
    """
    parts = _split_commas_preserve_quotes(inner)
    return [parse_literal(p) for p in parts]


def parse_set_clause(expr: str) -> dict[str, Any]:
    """Parse SET clause into a dict.

    Example:
        age = 29, name = "Sergei" -> {"age": 29, "name": "Sergei"}

    Args:
        expr: Raw expression after keyword SET.

    Returns:
        Dict mapping column name to parsed value.

    Raises:
        ValueError: If expression format is invalid.
    """
    assignments = _split_commas_preserve_quotes(expr)
    result: dict[str, Any] = {}
    for a in assignments:
        if "=" not in a:
            raise ValueError('Некорректное значение: "set". Попробуйте снова.')
        left, right = a.split("=", 1)
        col = left.strip()
        if not col:
            raise ValueError('Некорректное значение: "set". Попробуйте снова.')
        result[col] = parse_literal(right.strip())
    return result


def parse_where_clause(expr: str) -> dict[str, Any]:
    """Parse WHERE clause into a dict with a single equality condition.

    Example:
        age = 28 -> {"age": 28}

    Args:
        expr: Raw expression after keyword WHERE.

    Returns:
        Dict with single condition.

    Raises:
        ValueError: If expression format is invalid.
    """
    if "=" not in expr:
        raise ValueError('Некорректное значение: "where". Попробуйте снова.')
    left, right = expr.split("=", 1)
    col = left.strip()
    if not col:
        raise ValueError('Некорректное значение: "where". Попробуйте снова.')
    return {col: parse_literal(right.strip())}


