"""Fully synthetic administrative cases; not occupational safety advice."""
import numpy as np
import pandas as pd

CATEGORIES = ("document_control", "training_records", "supplier_quality", "environmental_reporting")
FEATURES = ("revision_gaps", "training_gaps", "supplier_gaps", "reporting_gaps")
PHRASES = ("outdated procedure revision", "missing training attendance record",
           "missing supplier inspection record", "incomplete environmental reporting register")
def generate(n, seed, prefix, shift=False):
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        y = int(rng.integers(4))
        rates = np.full(4, 1.15 if not shift else 1.65)
        rates[y] = 4.2 if not shift else 3.3
        if rng.random() < .22:
            rates[int(rng.integers(4))] += 2.3
        x = rng.poisson(rates)
        complete = bool(rng.random() > (.12 if not shift else .25))
        order = np.argsort(-x, kind="stable")
        if shift and rng.random() < .25:
            order = rng.permutation(4)
        narrative = "; ".join(f"{PHRASES[j]} ({x[j]} observations)" for j in order[:2])
        rows.append(dict(case_id=f"{prefix}-{i:04d}", **dict(zip(FEATURES, map(int,x))),
                         narrative=narrative, complete=complete, target=CATEGORIES[y]))
    return pd.DataFrame(rows)
def splits(seed=42):
    return {k: generate(n, seed+offset, k, k=="shift") for k,n,offset in
            [("train",1200,0),("cal",400,1),("test",500,2),("shift",500,3)]}
