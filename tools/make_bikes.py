"""Build data/bikes.json, the real days of chapter 4, from the official Bike Sharing Dataset.

Source: Fanaee-T, H. (2013). Bike Sharing [Dataset]. UCI Machine Learning Repository.
https://doi.org/10.24432/C5W894. Licence: CC BY 4.0. The dataset asks to cite: Fanaee-T, H. and Gama, J. (2013).
Event labeling combining ensemble detectors and background knowledge. Progress in Artificial Intelligence.
https://doi.org/10.1007/s13748-013-0040-3

Download bike+sharing+dataset.zip from https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset, unzip it, then:
    .venv/bin/python tools/make_bikes.py path/to/day.csv

Changes made to the original (day.csv, 731 days of Capital Bikeshare, Washington DC, 2011 and 2012):
- only 6 columns are kept: the date, the temperature, the year, the weather, the working day and the number of bikes;
- the temperature is turned back into degrees Celsius (the file divides it by 41) and rounded to 0.1 °C;
- the year is written 2011 or 2012 (the file writes 0 or 1);
- the rows are shuffled once (NumPy generator, seed 2027), so that the first 183 rows can serve as the hidden days
  and the 548 others as the days the tree learns from; then they are saved as JSON.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], newline="") as f:
        days = list(csv.DictReader(f))
    if len(days) != 731 or "cnt" not in days[0] or "workingday" not in days[0]:
        sys.exit("This does not look like day.csv (731 days, with the columns cnt and workingday).")
    rows = [[d["dteday"], round(float(d["temp"]) * 41, 1), 2011 + int(d["yr"]), int(d["weathersit"]),
             int(d["workingday"]), int(d["cnt"])] for d in days]
    order = np.random.default_rng(2027).permutation(len(rows))
    out = {
        "source": "Fanaee-T (2013). Bike Sharing. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894",
        "licence": "CC BY 4.0. Changes: 6 columns kept, temperature in °C (x 41, rounded to 0.1), year as 2011 or 2012, "
                   "rows shuffled (NumPy, seed 2027), saved as JSON.",
        "names": ["date", "temperature", "year", "weather", "working_day", "bikes"],
        "rows": [rows[i] for i in order],
    }
    target = ROOT / "data" / "bikes.json"
    target.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {target.relative_to(ROOT)} ({target.stat().st_size // 1024} KB).")


if __name__ == "__main__":
    main()
