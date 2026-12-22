#!/usr/bin/env python3
"""Search the bundled educational Chinese formula catalogue."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Optional


SKILL_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = SKILL_DIR / "data" / "formulas.json"


def load_dataset(path: Path = DATA_PATH) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def _query_terms(query: str) -> list[str]:
    for separator in ("，", "、", "；", ";", ","):
        query = query.replace(separator, " ")
    return [part.casefold() for part in query.split() if part.strip()]


def search(
    formulas: list[dict[str, Any]],
    query: str = "",
    category: Optional[str] = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    terms = _query_terms(query)
    ranked: list[tuple[int, dict[str, Any]]] = []

    for formula in formulas:
        if category and formula["category"] != category:
            continue

        name = formula["name"].casefold()
        aliases = [alias.casefold() for alias in formula["aliases"]]
        searchable_fields = [
            name,
            *aliases,
            formula["traditional_actions"].casefold(),
            formula["traditional_pattern"].casefold(),
            *(indication.casefold() for indication in formula["traditional_indications"]),
            *(note.casefold() for note in formula.get("safety_notes", [])),
            *(keyword.casefold() for keyword in formula["keywords"]),
        ]
        matched_terms = [
            term
            for term in terms
            if any(term in field for field in searchable_fields)
        ]
        if terms and not matched_terms:
            continue

        score = 0
        for term in matched_terms:
            if term in name:
                score += 100
            elif any(term in alias for alias in aliases):
                score += 50
            else:
                score += 1
        ranked.append((score, formula))

    ranked.sort(key=lambda pair: (-pair[0], pair[1]["name"]))
    return [formula for _, formula in ranked[:limit]]


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="按方名、别名、方义摘要、证候概述或关键词检索基础方剂。"
    )
    parser.add_argument(
        "query",
        nargs="*",
        help="一个或多个关键词；多个词按 OR 匹配，例如：小柴胡汤 大柴胡汤",
    )
    parser.add_argument("--category", help="限定类别，例如：解表、清热、补益")
    parser.add_argument("--limit", type=int, default=20, help="最多显示条数（默认20）")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出匹配记录")
    args = parser.parse_args(argv)

    if args.limit < 1:
        parser.error("--limit 必须大于 0")

    dataset = load_dataset()
    query = " ".join(args.query)
    if not query and not args.category:
        parser.error("请提供搜索词或使用 --category")

    results = search(dataset["formulas"], query, args.category, args.limit)
    source_titles = {source["id"]: source["title"] for source in dataset["sources"]}

    if args.json:
        payload = []
        for formula in results:
            record = dict(formula)
            record["source_titles"] = [
                source_titles[source_id] for source_id in formula["source_works"]
            ]
            payload.append(record)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    if not results:
        print("没有找到匹配的方剂。")
        return 0

    for index, formula in enumerate(results, start=1):
        source_names = "、".join(
            source_titles[source_id] for source_id in formula["source_works"]
        )
        aliases = f"（别名：{'、'.join(formula['aliases'])}）" if formula["aliases"] else ""
        print(f"{index}. {formula['name']}{aliases}｜类别：{formula['category']}")
        print(f"   {formula['traditional_actions']}")
        print(f"   传统证候概述：{formula['traditional_pattern']}")
        print(f"   传统对应病证/常见表现：{'；'.join(formula['traditional_indications'])}")
        print(f"   古籍来源：{source_names}")
        for note in formula.get("safety_notes", []):
            print(f"   安全提示：{note}")
        if "original_dose" in formula:
            original_dose = formula["original_dose"]
            original_dose = original_dose if original_dose is not None else "null（待核对）"
            print(f"   古籍原书剂量：{original_dose}")
            print(f"   现代学习参考剂量：{formula['modern_ref_dose']}")
        if "caution" in formula:
            print(f"   {formula['caution']}")

    print("提示：仅供传统方剂知识学习，不构成诊断、用药或剂量建议。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
