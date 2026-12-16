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

daily = json.loads((root / "market.json").read_text())
markets = sorted(set(daily) - {"ALL"})
assert len(markets) == 7
dates = [v["date"] for v in daily["ALL"]]
assert dates == sorted(set(dates)) and len(dates) == 30
assert sum(v["n"] for v in daily["ALL"]) == 350036
for rows in daily.values():
    assert [v["date"] for v in rows] == dates
    for v in rows:
        assert v["n"] > 0
        for col in ("a", "p", "c"):
            a = v[col]
            assert len(a) == 4 and all(0 <= x <= v["n"] for x in a)
            assert a[3] <= a[2] <= a[0]
for j, day in enumerate(daily["ALL"]):
    pieces = [daily[m][j] for m in markets]
    assert day["n"] == sum(r["n"] for r in pieces)
    for key in ("a", "p", "c"):
        for i, x in enumerate(day[key]):
            assert abs(x - sum(r[key][i] for r in pieces)) < 0.000005
rows = daily["ALL"]
for i, action in enumerate(("reduce", "add", "close", "reopen")):
    observed, forecast = [sum(v[k][i] for v in rows) / sum(v["n"] for v in rows)
                          for k in ("a", "p")]
    model, ref = [sum(100 * abs(v[k][i] - v["a"][i]) / v["n"] for v in rows) / len(rows)
                  for k in ("p", "c")]
    print(f"{action}   observed {observed:.2%}   forecast {forecast:.2%}   "
          f"daily MAE in pp   BWM {model:.3f}   time-of-week {ref:.3f}")
