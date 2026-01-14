from __future__ import annotations

from typing import Any


def parse_literal(token: str) -> Any:
    """
    Parse a literal from user input.
    Rules (simplified):
    - strings MUST be in double quotes: "Sergei"
    - bool: true/false (case-insensitive)
    - int: digits with optional leading '-'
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
            sign, rest = token[0], token[1:]
            if rest.isdigit():
                return int(token)
        if token.isdigit():
            return int(token)
    except ValueError:
        pass

    raise ValueError(f'Некорректное значение: "{token}". Попробуйте снова.')


def _split_commas_preserve_quotes(line: str) -> list[str]:
    """
    Split by commas respecting double quotes and preserving them.
    Example: '"Sergei", 28, true' -> ['"Sergei"', '28', 'true']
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
    """Parse values inside VALUES(...)."""
    parts = _split_commas_preserve_quotes(inner)
    return [parse_literal(p) for p in parts]


def parse_set_clause(expr: str) -> dict[str, Any]:
    """Parse SET clause: 'age = 29, name = \"Sergei\"' -> {'age': 29, 'name': 'Sergei'}"""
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
    """Parse WHERE clause: 'age = 28' -> {'age': 28}. Only single condition supported."""
    if "=" not in expr:
        raise ValueError('Некорректное значение: "where". Попробуйте снова.')
    left, right = expr.split("=", 1)
    col = left.strip()
    if not col:
        raise ValueError('Некорректное значение: "where". Попробуйте снова.')
    return {col: parse_literal(right.strip())}


