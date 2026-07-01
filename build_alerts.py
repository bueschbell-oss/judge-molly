#!/usr/bin/env python3
"""
build_alerts.py  --  generate an alerts.json from RDKit's built-in filter catalogs.

Runs where RDKit is installed (not in the browser). Writes alerts_generated.json
so it never overwrites your hand-curated alerts.json. You then decide what to
keep / merge.

    python build_alerts.py

Adjust via the constants below. Intended for RDKit >= 2022. If a given RDKit
version does not expose an entry as SMARTS, that entry is skipped and counted.
"""

import json
import datetime

from rdkit import Chem
from rdkit.Chem import FilterCatalog
from rdkit.Chem.FilterCatalog import FilterCatalogParams

# --- Configuration -----------------------------------------------------------
# catalog -> (default severity, category label)
CATALOGS = {
    "PAINS":  ("medium", "PAINS"),
    "BRENK":  ("medium", "Brenk"),
    "NIH":    ("medium", "NIH"),
    # "ZINC": ("low", "ZINC"),   # uncomment if wanted
}
OUT = "alerts_generated.json"
# ----------------------------------------------------------------------------


def smarts_from_entry(entry):
    """Try to recover a SMARTS string from a catalog entry."""
    try:
        fm = entry.GetFilterMatcher()
    except Exception:
        return None
    # simple SMARTS matchers expose the query mol via GetPattern()
    if hasattr(fm, "GetPattern"):
        try:
            patt = fm.GetPattern()
            if patt is not None:
                s = Chem.MolToSmarts(patt)
                if s:
                    return s
        except Exception:
            pass
    return None


def build():
    alerts = []
    seen = set()
    skipped = 0

    for name, (severity, category) in CATALOGS.items():
        params = FilterCatalogParams()
        params.AddCatalog(getattr(FilterCatalogParams.FilterCatalogs, name))
        catalog = FilterCatalog.FilterCatalog(params)

        n = catalog.GetNumEntries()
        got = 0
        for i in range(n):
            entry = catalog.GetEntryWithIdx(i)
            desc = ""
            try:
                desc = entry.GetDescription() or ""
            except Exception:
                pass
            smarts = smarts_from_entry(entry)
            if not smarts or smarts in seen:
                if not smarts:
                    skipped += 1
                continue
            seen.add(smarts)
            got += 1
            alerts.append({
                "id": "%s_%d" % (name.lower(), i),
                "name": desc if desc else "%s %d" % (name, i),
                "smarts": smarts,
                "severity": severity,
                "category": category,
                "comment": "Auto-generated from RDKit %s catalog. Description: %s" % (name, desc or "-"),
            })
        print("%-6s: %d entries, %d exported as SMARTS" % (name, n, got))

    data = {
        "meta": {
            "name": "Judge Molly - structural alerts (generated)",
            "version": "generated-1",
            "updated": datetime.date.today().isoformat(),
            "note": "Auto-generated from RDKit filter catalogs. Revise severity/comment as needed.",
        },
        "alerts": alerts,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("-> wrote %d rules to %s (%d entries without SMARTS skipped)"
          % (len(alerts), OUT, skipped))


if __name__ == "__main__":
    build()
