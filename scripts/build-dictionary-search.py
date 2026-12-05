#!/usr/bin/env python3
"""Build the small searchable sidecar from the rich dictionary entries."""

import json
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def normalize(value):
    value = unicodedata.normalize("NFKC", str(value or "")).lower()
    value = "".join(" " if unicodedata.category(char)[0] in "PS" else char for char in value)
    return " ".join(value.split())


def build_entry(entry):
    senses = entry["Senses"]
    preferred = [sense["PreferredTarget"] for sense in senses if sense.get("PreferredTarget")]
    alternates = [item for sense in senses for item in sense.get("AlternateTargets", [])]
    aliases = [item for sense in senses for item in sense.get("SearchAliases", [])]
    prose = []
    for sense in senses:
        prose.extend((sense.get("Explanation"), sense.get("Note"), sense.get("Status")))
        prose.extend(
            occurrence.get("Kwic") or occurrence.get("Snippet") or occurrence.get("Text") or ""
            for occurrence in sense.get("Occurrences", []) if occurrence
        )

    def normalized_list(items):
        return [value for item in items if (value := normalize(item))]

    return {
        "id": entry["Id"],
        "sourceTerm": entry["SourceTerm"],
        "senses": [{"preferredTarget": target} for target in preferred],
        "_dictSearch": {
            "source": normalize(entry["SourceTerm"]),
            "preferred": normalized_list(preferred),
            "alternates": normalized_list(alternates),
            "aliases": normalized_list(aliases),
            "prose": normalize(" \u0001 ".join(str(item) for item in prose if item)),
        },
    }


def main():
    entries = json.loads((ROOT / "termbase.v2.json").read_text(encoding="utf-8-sig"))["Entries"]
    search = {"schemaVersion": 1, "Entries": [build_entry(entry) for entry in entries]}
    (ROOT / "termbase.search.json").write_text(
        json.dumps(search, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(entries)} dictionary search entries")


if __name__ == "__main__":
    main()
