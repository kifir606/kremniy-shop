from .seed_data import format_value


def make_row(key: str, label: str, unit: str, better, values: list) -> dict:
    texts = [format_value(value, unit) for value in values]
    numbers = [value for value in values if isinstance(value, (int, float))]
    best = [False] * len(values)
    if better and len(values) > 1 and len(set(numbers)) > 1:
        target = max(numbers) if better == "max" else min(numbers)
        best = [value == target for value in values]
    return {"key": key, "label": label, "values": texts, "best": best, "differs": len(set(texts)) > 1}


def build_comparison(products: list, spec_definitions: list) -> list:
    rows = [make_row("price", "Цена", "₽", "min", [product["price"] for product in products])]
    for spec in spec_definitions:
        rows.append(make_row(spec["key"], spec["label"], spec["unit"], spec["better"],
                             [product["specs"].get(spec["key"]) for product in products]))
    return rows
