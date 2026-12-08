"""Deterministic eligibility engine.

Each scheme has a list of rules. A rule is either a condition
``{"field", "op", "value"}`` or ``{"any": [conditions...]}``. All rules must hold.
Evaluation is three-valued: True / False / None (we don't know yet), which is
what lets the dialogue manager decide which question to ask next.
"""
from __future__ import annotations

from dataclasses import dataclass, field

OPS = {
    "eq": lambda a, b: a == b,
    "ne": lambda a, b: a != b,
    "in": lambda a, b: a in b,
    "gte": lambda a, b: a >= b,
    "lte": lambda a, b: a <= b,
}
_OP_TEXT = {"eq": "=", "ne": "!=", "in": "in", "gte": ">=", "lte": "<="}


def eval_rule(rule: dict, profile: dict) -> bool | None:
    if "any" in rule:
        results = [eval_rule(r, profile) for r in rule["any"]]
        if any(r is True for r in results):
            return True
        if all(r is False for r in results):
            return False
        return None
    value = profile.get(rule["field"])
    if value is None:
        return None
    return bool(OPS[rule["op"]](value, rule["value"]))


def missing_fields(rule: dict, profile: dict) -> list[str]:
    if "any" in rule:
        if eval_rule(rule, profile) is not None:
            return []
        out: list[str] = []
        for r in rule["any"]:
            out += [f for f in missing_fields(r, profile) if f not in out]
        return out
    return [rule["field"]] if profile.get(rule["field"]) is None else []


def describe(rule: dict) -> str:
    if "any" in rule:
        return " or ".join(describe(r) for r in rule["any"])
    return f"{rule['field']} {_OP_TEXT[rule['op']]} {rule['value']}"


@dataclass
class Result:
    scheme_id: str
    status: str  # "eligible" | "ineligible" | "unknown"
    missing: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)


def evaluate(scheme: dict, profile: dict) -> Result:
    missing: list[str] = []
    failed: list[str] = []
    for rule in scheme.get("rules", []):
        outcome = eval_rule(rule, profile)
        if outcome is False:
            failed.append(describe(rule))
        elif outcome is None:
            missing += [f for f in missing_fields(rule, profile) if f not in missing]
    status = "ineligible" if failed else ("unknown" if missing else "eligible")
    return Result(scheme["id"], status, missing, failed)


def evaluate_all(schemes: list[dict], profile: dict) -> dict[str, Result]:
    return {s["id"]: evaluate(s, profile) for s in schemes}
