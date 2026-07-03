from datetime import date


def parse_date_optional(valor: str) -> date | None:
    return date.fromisoformat(valor) if valor else None
