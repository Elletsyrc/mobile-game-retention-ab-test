"""Make sample players. Run: python data_generator.py"""
import numpy as np
import pandas as pd

def make_players(n=10000, d1=(0.44, 0.47), d7=(0.19, 0.22), seed=42):
    """d1 and d7 are the true retention rates for (A, B)."""
    rng = np.random.default_rng(seed)
    version = rng.choice(["A", "B"], n)
    is_b = version == "B"
    r1 = rng.random(n) < np.where(is_b, d1[1], d1[0])
    # Day-7 players are drawn mostly from those who returned on day 1
    base = np.where(is_b, d7[1], d7[0])
    day1 = np.where(is_b, d1[1], d1[0])
    p7 = np.where(r1, 0.9 * base / day1, 0.1 * base / (1 - day1))
    r7 = rng.random(n) < p7
    return pd.DataFrame({"player_id": np.arange(1, n + 1), "version": version,
                         "retention_1": r1.astype(int), "retention_7": r7.astype(int)})

if __name__ == "__main__":
    for name, df in {"real_difference": make_players(),
                     "no_difference": make_players(d1=(0.44, 0.44), d7=(0.19, 0.19), seed=7)}.items():
        df.to_csv(f"{name}.csv", index=False)
        df.to_excel(f"{name}.xlsx", index=False)
    make_players(1000).drop(columns="retention_7").to_csv("missing_column.csv", index=False)

def add_details(df, seed=5):
    """Made-up extra columns used by the dashboard charts."""
    rng = np.random.default_rng(seed)
    n, r1, r7 = len(df), df.retention_1 == 1, df.retention_7 == 1
    df["retention_3"] = (r7 | (r1 & (rng.random(n) < 0.6))).astype(int)
    df["retention_14"] = (r7 & (rng.random(n) < 0.6)).astype(int)
    df["install_date"] = pd.to_datetime("2026-11-01") + pd.to_timedelta(rng.integers(0, 14, n), "D")
    df["country"] = rng.choice(["PHL", "IDN", "VNM", "THA", "MYS", "JPN", "USA", "BRA"], n)
    df["device"] = rng.choice(["Android", "iOS", "Tablet"], n, p=[.65, .28, .07])
    df["channel"] = rng.choice(["Organic", "Ads", "Referral"], n, p=[.55, .3, .15])
    df["sessions"] = 1 + rng.poisson(3 + 2 * df.retention_1 + 6 * df.retention_7)
    df["minutes"] = (df.sessions * rng.gamma(4, 2, n)).round(1)
    df["level"] = 1 + rng.poisson(df.sessions * 1.5)
    return df

if __name__ == "__main__":
    for name in ["real_difference", "no_difference"]:
        full = add_details(pd.read_csv(f"{name}.csv"))
        full.to_csv(f"{name}.csv", index=False)
        full.to_excel(f"{name}.xlsx", index=False)
