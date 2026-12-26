# Examples

Everything in this directory is **synthetic**. The sample dataset is generated from a
fixed random seed by [generate_sample_data.py](generate_sample_data.py) — no real or
client data appears anywhere in this repository.

## Contents

| Path | What it is |
|---|---|
| `sample_data/` | 13 files / 240 records imitating the text export of an order-management system, used by the README quickstart and the CI smoke job. |
| `rules/anonymize.json` | Demo transform rules: anonymize the six fictional customer and staff names. |
| `generate_sample_data.py` | Regenerates `sample_data/` from scratch (`python examples/generate_sample_data.py`). |

## Planted data-quality problems

The dataset intentionally contains the two problems `recpipe audit` exists to catch,
mirroring what actually happened in the original project:

- **`TableTypeA_old/`** is a byte-for-byte duplicate of **`TableTypeA/`** — the classic
  "an old copy survived under another name" hazard that double-counts records.
- **`TableTypeB/session_04.txt`** is empty.

Run the quickstart from the repository root:

```bash
recpipe audit --input examples/sample_data --marker "ORDER #"
```

and both problems are reported. See the [README](../README.md#quickstart) for the full
audit → reduce → transform → validate walkthrough.

## Using your own format

The order format is only an example; it is not the format of the
[original project](../docs/CASE_STUDY_EN.md). recpipe itself is format-agnostic: point
`--marker` at whatever your records start with.
