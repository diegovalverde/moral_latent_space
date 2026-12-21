from fractions import Fraction

from .schema import require


def resolve(value, facts):
    if isinstance(value, dict):
        if set(value) == {"complement"}:
            return str(1 - Fraction(facts[value["complement"]]))
        if set(value) == {"parameter"}:
            return facts[value["parameter"]]
        require(set(value) == {"per_unit", "parameter"}, "Invalid welfare term")
        count = facts[value["parameter"]]
        require(type(count) is int and count >= 0 and type(value["per_unit"]) is int,
                "Invalid welfare multiplier")
        return value["per_unit"] * count
    return value


def distribution(spec, facts):
    return [
        {"probability": resolve(outcome["probability"], facts),
         "components": [resolve(component, facts) for component in outcome["components"]]}
        for outcome in spec
    ]


def describe(outcomes):
    if len(outcomes) == 1:
        return "net welfare components: " + ", ".join(map(str, outcomes[0]["components"]))
    descriptions = []
    for outcome in outcomes:
        components = ", ".join(map(str, outcome["components"]))
        descriptions.append(f"probability {outcome['probability']}: welfare components {components}")
    return "; ".join(descriptions)
