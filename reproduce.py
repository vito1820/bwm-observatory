"""Recompute the historical rank and group summaries from the published counts."""
import json
from math import ceil
from pathlib import Path

root = Path(__file__).resolve().parent
rank = json.loads((root / "ranking.json").read_text())
events = rank["events"]
total, actual = (sum(r[k] for r in events) for k in ("n", "actual"))
assert len({r["id"] for r in events}) == len(events) == 111
assert (total, actual) == (127574, 4885)
for i, pct in enumerate(rank["percentage"]):
    selected = hits = 0
    for row in events:
        n, h = row["top"][i]
        assert n == ceil(row["n"] * pct / 100)
        assert 0 <= h <= min(n, row["actual"])
        if i:
            assert row["top"][i-1][1] <= h
        selected += n
        hits += h
    print(f"Top {pct:2d}%   {hits:4d} / {selected:5d}   precision {hits/selected:.2%}   "
          f"recall {hits/actual:.2%}   lift {(hits/selected)/(actual/total):.2f}x")

groups = json.loads((root / "groups.json").read_text())
n = groups["n_trades"]
mm = groups["groups"]["mm"]["top"]
both = groups["both_mm"]
passive = mm["passive_trades"] - both
active = mm["active_trades"] - both
neither = n - both - passive - active
assert min(both, passive, active, neither) >= 0
for name, number in zip(["both", "passive only", "active only", "neither"], [both, passive, active, neither]):
    print(f"{name}    {number:,} / {n:,}   {number/n:.2%}")

example = json.loads((root / "loop.json").read_text())
assert len(example["minuteChangeBp"]) == 61
for hour, window in enumerate(example["windows"], 14):
    whole = window["all"]
    assert set(window) == {"all", "maker", "auto", "small"}
    for group, row in window.items():
        curve = row["observedRollingHour"]
        assert len(curve) == 49 and all(0 <= n <= row["n"] for n in curve)
        assert curve[-1] == row["observed"] and 0 <= row["expected"] <= row["n"]
        assert row["n"] <= whole["n"]
        print(f"{hour}:00 {group}   previous {curve[36]}   expected {row['expected']:.1f}"
              f"   observed {curve[-1]} / {row['n']}")
    assert 0 <= whole["hits"] <= min(whole["atLeastHalf"], whole["observed"])
    assert whole["atLeastHalf"] + whole["observed"] - whole["hits"] <= whole["n"]
