"""Data checks, retention and bootstrap."""
import numpy as np
import pandas as pd

COLS = ["player_id", "version", "retention_1", "retention_7"]

def clean(df):
    df = df.rename(columns={"userid": "player_id"})  # Cookie Cats support
    missing = [c for c in COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    df = df[COLS].dropna().copy()
    df["version"] = df["version"].astype(str).str.strip().replace({"gate_30": "A", "gate_40": "B"})
    if set(df["version"]) != {"A", "B"}:
        raise ValueError("The version column needs both A and B, and nothing else.")
    if df["player_id"].duplicated().any():
        raise ValueError("Some player_id values appear more than once.")
    for c in COLS[2:]:
        values = df[c].astype(str).str.lower().map(
            {"1": 1, "0": 0, "1.0": 1, "0.0": 0, "true": 1, "false": 0})
        if values.isna().any():
            raise ValueError(f"{c} must contain only 0/1 or True/False.")
        df[c] = values.astype(int)
    return df

def split_is_off(df):
    """True if the groups are far from the intended 50/50 split."""
    n = len(df)
    return abs((df.version == "A").sum() - n / 2) / np.sqrt(n / 4) > 3.29

def bootstrap(a, b, reps=10000, seed=1):
    """B minus A for each resample. For 0/1 data, a binomial draw is the same
    as resampling every player with replacement, only much faster."""
    rng = np.random.default_rng(seed)
    def rates(x):
        return rng.binomial(len(x), x.mean(), reps) / len(x)
    return rates(b) - rates(a)

def analyze(df, column, a_mask=None, b_mask=None):
    a = df[column][df.version == "A" if a_mask is None else a_mask].to_numpy()
    b = df[column][df.version == "B" if b_mask is None else b_mask].to_numpy()
    diffs = bootstrap(a, b)
    low, high = np.percentile(diffs, [2.5, 97.5])
    return {"a": a.mean(), "b": b.mean(), "diff": b.mean() - a.mean(),
            "low": low, "high": high, "diffs": diffs}

def aa_test(df, column, seed=3):
    """Split group A at random into two identical groups."""
    half = pd.Series(np.random.default_rng(seed).random(len(df)) < 0.5, index=df.index)
    is_a = df.version == "A"
    return analyze(df, column, is_a & half, is_a & ~half)

def verdict(r, min_effect):
    if r["high"] < 0:
        return "Drop the update", "B keeps fewer players than A."
    if r["high"] < min_effect:
        return "Drop the update", "Any gain is likely too small to matter."
    if r["low"] > 0 and r["diff"] >= min_effect:
        return "Keep the update", "B keeps more players, by enough to matter."
    return "Collect more data", "The result is still too uncertain to decide."
