"""Build data/spambase.json, the real e-mails of chapter 3, from the official Spambase files.

Source: Hopkins, M., Reeber, E., Forman, G. and Suermondt, J. (1999). Spambase [Dataset].
UCI Machine Learning Repository. https://doi.org/10.24432/C53G6X. Licence: CC BY 4.0.

Download spambase.zip from https://archive.ics.uci.edu/dataset/94/spambase, unzip it, then:
    .venv/bin/python tools/make_spambase.py path/to/spambase.data path/to/spambase.names

Changes made to the original: the rows are shuffled once (NumPy generator, seed 2027), so that the first
1,000 rows can serve as the "new messages" and the 3,601 others as the "old messages"; then they are saved as JSON.
The values themselves are not changed.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    data_path, names_path = sys.argv[1], sys.argv[2]
    text = Path(data_path).read_text().split()
    rows = [[float(v) for v in line.split(",")] for line in text]
    if len(rows) != 4601 or any(len(r) != 58 for r in rows):
        sys.exit("This does not look like spambase.data (4,601 rows of 58 numbers).")
    names = [line.split(":")[0] for line in Path(names_path).read_text().splitlines()
             if line[:5] in ("word_", "char_", "capit")]
    if len(names) != 57:
        sys.exit("This does not look like spambase.names (57 clue names).")
    order = np.random.default_rng(2027).permutation(len(rows))
    out = {
        "source": "Hopkins, Reeber, Forman and Suermondt (1999). Spambase. UCI Machine Learning Repository. https://doi.org/10.24432/C53G6X",
        "licence": "CC BY 4.0. Changes: rows shuffled (NumPy, seed 2027), saved as JSON.",
        "names": names + ["spam"],
        "rows": [[int(v) if v == int(v) else v for v in rows[i]] for i in order],
    }
    target = ROOT / "data" / "spambase.json"
    target.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {target.relative_to(ROOT)} ({target.stat().st_size // 1024} KB).")


if __name__ == "__main__":
    main()
