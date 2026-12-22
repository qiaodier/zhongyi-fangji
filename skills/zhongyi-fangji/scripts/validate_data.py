#!/usr/bin/env python3
"""Check the bundled dataset against the project's published schema contract."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


SKILL_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = SKILL_DIR / "data" / "formulas.json"
SCHEMA_PATH = SKILL_DIR / "schema" / "formula.schema.json"

ROOT_KEYS = {"schema_version", "scope_note", "sources", "formulas"}
SOURCE_KEYS = {"id", "title", "period", "note"}
REQUIRED_FORMULA_KEYS = {
    "id",
    "name",
    "aliases",
    "category",
    "source_works",
    "traditional_actions",
    "traditional_pattern",
    "traditional_indications",
    "keywords",
}
OPTIONAL_FORMULA_KEYS = {
    "safety_notes",
    "original_dose",
    "modern_ref_dose",
    "role",
    "caution",
}
CATEGORIES = {
    "解表", "清热", "泻下", "和解", "温里", "补益", "利水渗湿", "理血",
    "安神", "化痰", "祛湿", "祛风湿", "消食", "固涩", "理气", "开窍",
    "治燥", "止血", "治风",
}
SLUG_PATTERN = re.compile(r"^[a-z0-9-]+$")


def _fail(message: str) -> None:
    raise ValueError(message)


def _check_string(value: Any, label: str) -> None:
    if not isinstance(value, str) or not value.strip():
        _fail(f"{label} must be a non-empty string")


def _check_unique_strings(values: Any, label: str, minimum: int = 0) -> None:
    if not isinstance(values, list) or len(values) < minimum:
        _fail(f"{label} must be a list with at least {minimum} item(s)")
    if any(not isinstance(value, str) or not value.strip() for value in values):
        _fail(f"{label} must contain non-empty strings")
    if len(values) != len(set(values)):
        _fail(f"{label} contains duplicate values")


def validate(data: dict[str, Any], schema: dict[str, Any]) -> int:
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        _fail("schema must declare JSON Schema Draft 2020-12")
    if not isinstance(data, dict) or set(data) != ROOT_KEYS:
        _fail(f"dataset keys must be exactly: {', '.join(sorted(ROOT_KEYS))}")
    if data["schema_version"] != "1.0":
        _fail("schema_version must be 1.0")
    _check_string(data["scope_note"], "scope_note")

    sources = data["sources"]
    if not isinstance(sources, list) or not sources:
        _fail("sources must be a non-empty list")
    source_ids: set[str] = set()
    for index, source in enumerate(sources):
        label = f"sources[{index}]"
        if not isinstance(source, dict) or not set(source).issubset(SOURCE_KEYS):
            _fail(f"{label} has invalid fields")
        if not {"id", "title", "period"}.issubset(source):
            _fail(f"{label} is missing a required field")
        for field in ("id", "title", "period"):
            _check_string(source[field], f"{label}.{field}")
        if not SLUG_PATTERN.fullmatch(source["id"]):
            _fail(f"{label}.id must contain lowercase letters, digits, or hyphens")
        if source["id"] in source_ids:
            _fail(f"duplicate source id: {source['id']}")
        source_ids.add(source["id"])
        if "note" in source:
            _check_string(source["note"], f"{label}.note")

    formulas = data["formulas"]
    if not isinstance(formulas, list) or len(formulas) < 30:
        _fail("formulas must contain at least 30 entries")
    formula_ids: set[str] = set()
    formula_names: set[str] = set()
    formula_aliases: set[str] = set()
    for index, formula in enumerate(formulas):
        label = f"formulas[{index}]"
        if not isinstance(formula, dict) or not REQUIRED_FORMULA_KEYS.issubset(formula):
            _fail(f"{label} is missing one or more required fields")
        if set(formula) - REQUIRED_FORMULA_KEYS - OPTIONAL_FORMULA_KEYS:
            _fail(f"{label} contains fields not declared in the schema")
        for field in ("id", "name", "traditional_actions", "traditional_pattern"):
            _check_string(formula[field], f"{label}.{field}")
        if not SLUG_PATTERN.fullmatch(formula["id"]):
            _fail(f"{label}.id must contain lowercase letters, digits, or hyphens")
        if formula["id"] in formula_ids:
            _fail(f"duplicate formula id: {formula['id']}")
        if formula["name"] in formula_names:
            _fail(f"duplicate formula name: {formula['name']}")
        if formula["name"] in formula_aliases:
            _fail(f"formula name collides with an existing alias: {formula['name']}")
        formula_ids.add(formula["id"])
        formula_names.add(formula["name"])
        if formula["category"] not in CATEGORIES:
            _fail(f"{label}.category is not in the schema enum")
        _check_unique_strings(formula["aliases"], f"{label}.aliases")
        for alias in formula["aliases"]:
            if alias in formula_names or alias in formula_aliases:
                _fail(f"duplicate or colliding formula alias: {alias}")
            formula_aliases.add(alias)
        _check_unique_strings(
            formula["traditional_indications"],
            f"{label}.traditional_indications",
            minimum=2,
        )
        if "safety_notes" in formula:
            _check_unique_strings(formula["safety_notes"], f"{label}.safety_notes", minimum=1)
        if "original_dose" in formula and formula["original_dose"] is not None:
            _check_string(formula["original_dose"], f"{label}.original_dose")
        if "modern_ref_dose" in formula:
            _check_string(formula["modern_ref_dose"], f"{label}.modern_ref_dose")
        if "role" in formula and formula["role"] not in {None, "君", "臣", "佐", "使", "佐使"}:
            _fail(f"{label}.role is not a supported role")
        if "caution" in formula and formula["caution"] != (
            "仅供中医药文化学习参考，不可作为临床诊断或自行抓药依据。"
        ):
            _fail(f"{label}.caution must use the shared caution text")
        if any(key in formula for key in ("original_dose", "modern_ref_dose", "role")):
            required_reference_fields = {"original_dose", "modern_ref_dose", "role", "caution"}
            if not required_reference_fields.issubset(formula):
                _fail(f"{label} must include separated dose, role, and caution fields together")
        _check_unique_strings(formula["keywords"], f"{label}.keywords", minimum=2)
        _check_unique_strings(formula["source_works"], f"{label}.source_works", minimum=1)
        unknown_sources = set(formula["source_works"]) - source_ids
        if unknown_sources:
            _fail(f"{label} references unknown source ids: {', '.join(sorted(unknown_sources))}")

    return len(formulas)


def main() -> int:
    try:
        with SCHEMA_PATH.open(encoding="utf-8") as handle:
            schema = json.load(handle)
        with DATA_PATH.open(encoding="utf-8") as handle:
            data = json.load(handle)
        count = validate(data, schema)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        return 1

    print(
        f"Validation passed: {count} formula records, "
        f"{len(data['sources'])} source works, schema version {data['schema_version']}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
