"""Audit the exported holder experiment. Python 3.10+, no third-party packages."""
from argparse import ArgumentParser
from collections import Counter
from csv import DictReader
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path
from statistics import fmean

MODELS = ("full", "light", "no_state")
FIXED = ("id", "symbol", "model_sha256", "sealed_ms", "start_ms", "end_ms", "full",
         "light", "no_state", "n_events", "capped", "funded")
PACK = "00d34801e6bf98f657d181c79ffc9339e301b438f38ebb292fad5d8e7cad8dfb"


def require(value, message):
    if not value:
        raise ValueError(message)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(DictReader(f))
    require(rows, "Empty CSV")
    return rows


def probability(value):
    x = float(value)
    require(isfinite(x) and 0 <= x <= 1, "Expected a probability or a Brier loss")
    return x


def replay(rows):
    require(rows, "No events")
    require(len(set(r["event_id"] for r in rows)) == len(rows), "Repeated event")
    weights = [int(r["holders"]) for r in rows]
    actual = [int(r["reductions"]) for r in rows]
    require(all(0 <= y <= n and n > 0 for y, n in zip(actual, weights)), "Invalid denominator")
    out = {"events": len(rows), "observations": sum(weights), "reductions": sum(actual)}
    for m in MODELS:
        rate = [probability(r[m + "_rate"]) for r in rows]
        loss = [probability(r[m + "_brier"]) for r in rows]
        out[m] = {
            "brier": sum(w * x for w, x in zip(weights, loss)) / sum(weights),
            "rate_mae_pp": 100 * fmean(abs(p - y / n) for p, y, n in zip(rate, actual, weights)),
        }
    return out


def live(rows):
    require(rows, "No forecasts")
    require(len(set(r["id"] for r in rows)) == len(rows), "Repeated forecast")
    horizons = {int(r["end_ms"]) - int(r["start_ms"]) for r in rows}
    require(horizons in ({120000}, {3600000}), "Mixed or invalid horizons")
    private = {"n_events", "capped", "funded", "first_ms"}
    detailed = bool(private.intersection(rows[0]))
    if detailed:
        require(private.issubset(rows[0]), "Partial detailed export")
    errors = {m: [] for m in MODELS}
    counts = Counter()
    outcomes = []
    for r in rows:
        k = r["id"]
        require(r["model_sha256"] == PACK, f"Unexpected model for {k}")
        symbol, slot, ordinal = k.split("-")
        require(symbol == r["symbol"] and int(slot) % 3600000 == 0 and ordinal in ("1", "2"), k)
        require(symbol in ("AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"), k)
        status = r["status"]
        require(status in ("pending", "skip", "missing", "done"), k)
        counts[status] += 1
        if status != "done":
            require(not any(r.get(v) for v in ("actual", "first_ms", *(m + "_brier" for m in MODELS))), k)
        if status in ("skip", "pending"):
            require(not r["checked_ms"], k)
        if status == "skip":
            require(r["reason"] and not any(r[m] for m in MODELS), k)
            continue
        start, end = int(r["start_ms"]), int(r["end_ms"])
        require(int(slot) <= int(r["sealed_ms"]) < start, k)
        if detailed:
            require(int(r["n_events"]) > 0, k)
            require(all(r[v] in ("true", "false") for v in ("capped", "funded")), k)
        if status in ("missing", "done"):
            require(int(r["checked_ms"]) >= end + 30000, k)
        p = {m: probability(r[m]) for m in MODELS}
        if status != "done":
            require((status == "missing") == bool(r["reason"]), k)
            continue
        y = int(r["actual"])
        require(y in (0, 1) and not r["reason"], k)
        if detailed:
            require(start <= int(r["first_ms"]) < end if y else not r["first_ms"], k)
        outcomes.append(y)
        for m in MODELS:
            score = (p[m] - y) ** 2
            require(isclose(score, probability(r[m + "_brier"]), rel_tol=0, abs_tol=1e-12), k)
            errors[m].append(score)
    return {"horizon_s": next(iter(horizons)) // 1000, "rows": len(rows),
            "status": dict(counts), "reductions": sum(outcomes) if outcomes else None,
            "brier": {m: fmean(v) if v else None for m, v in errors.items()}}


def checkpoint(rows, slot):
    public = "first_ms" not in rows[0]
    fixed = FIXED[:-3] if public else FIXED
    data = [tuple(r[k] for k in fixed) + (r["reason"] if r["status"] == "skip" else "",)
            for r in rows if r["id"].split("-")[1] == str(slot)]
    require(data, "No matching records")
    raw = json.dumps(sorted(data), separators=(",", ":")).encode()
    return {"format": "holder-public-v1" if public else "holder-issued-v1", "slot": slot, "n": len(data), "sha256": sha256(raw).hexdigest()}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--receipt", type=Path, help="Check a one-hour issuance digest")
    args = parser.parse_args()
    data = read(args.csv)
    result = replay(data) if "event_id" in data[0] else live(data)
    if args.receipt:
        require(result.get("horizon_s") == 3600, "Select one-hour live rows")
        ref = json.loads(args.receipt.read_text(encoding="utf-8"))
        require(ref == checkpoint(data, ref["slot"]), "Issuance digest mismatch")
        result["digest_verified"] = True
    print(json.dumps(result, indent=2))
