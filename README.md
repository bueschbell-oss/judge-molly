# judge-molly

Rates your molecules (SMILES input).

> **Prototype — work in progress.** Built to test whether the idea works, not
> as a finished tool. The rule set is small and unvalidated, the code is a
> single file, and things may change or break without notice. Use it as a
> demonstration, not as a filter you rely on.

A single-page web tool that screens a structure against a curated set of
structural alerts — reactive groups, toxicophores and common PAINS motifs —
and reports matches together with basic physicochemical descriptors.

**Live: https://bueschbell-oss.github.io/judge-molly/**

Everything runs in the browser via [RDKit.js](https://github.com/rdkit/rdkit-js).
No structure is uploaded anywhere, and no server is involved.

---

## What it does

- Parses a SMILES string and renders the structure
- Matches it against the SMARTS patterns in `alerts.json`
- Highlights matching atoms and bonds in the depiction
- Groups hits by severity (high / medium / low) and shows a short comment per hit
- Reports MW, cLogP, TPSA, HBD, HBA, rotatable bonds and a Lipinski Ro5 flag

Example inputs are available as one-click chips (nitrophenol, acrylamide,
aspirin, quinone, epoxide).

## Scope and limitations

This is a **starter rule set, not a validated filter.** Read before using it
for anything that matters:

- The alerts in `alerts.json` are hand-curated and deliberately small. They are
  not a complete, benchmarked or regulatory-grade set.
- A structural alert is a flag for a chemist to look at, not a verdict. Many
  flagged motifs are perfectly acceptable in context (β-lactams in antibiotics,
  alkyl halides as intermediates, Michael acceptors in targeted covalent
  inhibitors).
- "No hits" means no pattern in the current rule set matched. It does not mean
  the compound is clean.
- The tool replaces neither a medicinal-chemistry review nor a proper
  tox/ADME assessment.

## Adding or changing alerts

No code changes needed — edit `alerts.json` and add an entry:

```json
{
  "id": "my_alert",
  "name": "Short display name",
  "smarts": "[CX3](=[OX1])[F,Cl,Br,I]",
  "severity": "high",
  "category": "Reactive",
  "comment": "One or two sentences explaining why this is flagged."
}
```

Fields:

| Field | Meaning |
|---|---|
| `id` | unique, lowercase, no spaces |
| `name` | shown as the heading of the hit |
| `smarts` | one SMARTS pattern per entry |
| `severity` | `high`, `medium` or `low` — see below |
| `category` | free label, e.g. `Reactive`, `Toxicophore`, `PAINS` |
| `comment` | shown with the hit; say *why* it is flagged |

Severity convention used in the seed set:

- **high** — reactive or genotoxic enough to be disqualifying in most
  discovery settings (epoxide, acyl halide, nitrosamine, peroxide)
- **medium** — warrants attention and context (aniline, Michael acceptor,
  aldehyde, azo)
- **low** — worth noting, frequently acceptable (free thiol, disulfide,
  β-lactam)

Validate new SMARTS before committing, e.g. in Python:

```python
from rdkit import Chem
patt = Chem.MolFromSmarts("[CX3](=[OX1])[F,Cl,Br,I]")
assert patt is not None
Chem.MolFromSmiles("CC(=O)Cl").HasSubstructMatch(patt)  # True
```

An invalid pattern will silently fail to match rather than raise an error in
the browser.

## Generating alerts from RDKit catalogs

`build_alerts.py` exports RDKit's built-in filter catalogs (PAINS, Brenk, NIH)
as SMARTS. It runs locally, not in the browser, and writes
`alerts_generated.json` so it never overwrites the curated file. Merging is
a manual decision.

```bash
pip install rdkit
python build_alerts.py
```

Entries that RDKit does not expose as a SMARTS string are skipped and counted
in the output.

## Running locally

Opening `index.html` by double-click will fail to load `alerts.json` —
browsers block local file access from pages. Serve the folder instead:

```bash
python -m http.server
# then open http://localhost:8000
```

## Files

| File | Purpose |
|---|---|
| `index.html` | the entire application — UI, matching logic, rendering |
| `alerts.json` | the rule set; edit this to change what is flagged |
| `build_alerts.py` | optional helper to export RDKit catalogs as SMARTS |

## Status and reuse

This is a personal prototype, developed occasionally and without a roadmap.
Issues and pull requests are not actively monitored.

No license is granted. The code is published so the idea can be seen and
tried, but it remains under full copyright — it is not free to copy, reuse or
redistribute. Get in touch if you would like to use it for something.

