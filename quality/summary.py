"""Report sample SD across independent replicates, with paired differences."""
from pathlib import Path
import sys

import pandas as pd

root = Path(__file__).parent
metrics = ["accuracy", "acc_argmax", "retained", "acc_retained", "auc"]
real = [
    "agreement",
    "corrected",
    "typed",
    "typed_all",
    "cE03",
    "cE05",
    "contrast",
    "seconds",
]
files = [f for mode in sys.argv[1:] for f in sorted(root.glob(f"{mode}_*.csv"))]
df = pd.concat([pd.read_csv(f) for f in files])
df["contrast"] = df.cE03 - df.cE05
for tag in ["sim", "small", "diff0.1", "diff0.3", "real"]:
    x = df[df.data == tag].set_index(["config", "seed"])[
        real if tag == "real" else metrics
    ]
    if x.empty:
        continue
    assert x.index.is_unique
    print(tag)
    print(x.groupby(level=0).mean().round(6).to_string())
    if len(x.index.unique(0)) <= 2:
        print("SD")
        print(x.groupby(level=0).std().round(6).to_string())
        if set(x.index.unique(0)) == {"baseline", "candidate"}:
            delta = x.loc["candidate"] - x.loc["baseline"]
            assert not delta.isna().any().any()
            print(delta.agg(["mean", "std"]).round(6).to_string())
