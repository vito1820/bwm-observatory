"""Recompute BWM Observatory scores from an exported CSV, using Python 3.10+."""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path
from statistics import fmean
from urllib.request import Request, urlopen

MINUTE = 60_000
SYMBOLS = {"AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"}
KEY = ("series", "slot_ms", "symbol", "offset_min")
ISSUED = KEY + ("sealed_ms", "source", "start_ms", "end_ms", "skip", "volume",
                "market", "prior", "p", "p_market", "depth", "line", "p_recover")
SCORES = ("actual", "absolute_error", "market_error", "above_prior", "brier",
          "brier_market", "settled_ms")


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def number(r, key, upper=float("inf")):
    v = float(r[key])
    check(isfinite(v) and 0 <= v <= upper, f"Invalid {key}")
    return v


def load(path):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        check(set(ISSUED + SCORES + ("status",)).issubset(reader.fieldnames or []),
              "Expected an Observatory CSV with the original header")
        for r in reader:
            k = tuple(r[field] for field in KEY)
            check(k not in rows, f"Duplicate forecast {k}")
            check(r["symbol"] in SYMBOLS and r["series"] == "HL-compact-v1", f"Unknown series or contract {k}")
            statuses = {"Settled": "已结算", "Checking": "待取数", "Pending": "待到期",
                        "Excluded": "已弃权", "Missing": "缺测"}
            r["status"] = statuses.get(r["status"], r["status"])
            rows[k] = r
    check(rows, "Empty export")
    return rows


def receipt(rows, slots):
    """Hash only the issuance fields so later settlement and display order are irrelevant."""
    records = [tuple(r[key] for key in ISSUED) for r in rows.values() if int(r["slot_ms"]) in slots]
    check(records, "No matching launch records")
    payload = json.dumps(sorted(records), ensure_ascii=False, separators=(",", ":")).encode()
    return dict(format="BWM-issued-v1", slot_ms=sorted(slots), rows=len(records),
                sha256=sha256(payload).hexdigest())


def compare(earlier, later):
    for k, old in earlier.items():
        check(k in later, f"Missing previously issued row {k}")
        immutable = ISSUED + (SCORES if old["settled_ms"] else ())
        for field in immutable:
            check(old[field] == later[k][field], f"Changed {field} on {k}")


def verify(r):
    slot, sealed, start, end, lead = (int(r[k]) for k in
                                     ("slot_ms", "sealed_ms", "start_ms", "end_ms", "offset_min"))
    check(lead in (0, 15, 30, 45), "Invalid lead")
    first = start - lead * MINUTE
    check(slot % (5 * MINUTE) == start % MINUTE == 0 and slot < first <= slot + 5 * MINUTE,
          "Invalid issuance slot")
    check(end == start + 15 * MINUTE, "Invalid horizon")
    if r["skip"]:
        check(r["status"] == "已弃权" and not any(r[k] for k in SCORES + ("volume", "p", "market", "p_market")),
              "Abstention contains a forecast or outcome")
        return "abstained"
    check(slot <= sealed < first, "Late or unsealed forecast")
    p, control = number(r, "p", 1), number(r, "p_market", 1)
    volume, market, prior = (number(r, k) for k in ("volume", "market", "prior"))
    if not r["settled_ms"]:
        check(r["status"] in {"待到期", "待取数", "缺测"} and not any(r[k] for k in SCORES),
              "Incomplete settlement")
        return "missing" if r["status"] == "缺测" else "pending"
    check(r["status"] == "已结算" and int(r["settled_ms"]) >= end + 30_000, "Invalid settlement time")
    actual = number(r, "actual")
    hit = int(actual > prior)
    check(r["above_prior"] == str(hit), "Incorrect activity label")
    for field, expected in (("absolute_error", abs(volume - actual)),
                            ("market_error", abs(market - actual)),
                            ("brier", (p - hit) ** 2),
                            ("brier_market", (control - hit) ** 2)):
        check(isclose(number(r, field), expected, abs_tol=1e-8, rel_tol=1e-12), f"Incorrect {field}")
    return "settled"


def reconcile(symbol, rows):
    """Read public 1-minute candles for this contract. Send no predictions or account data."""
    start = min(int(r["start_ms"]) for r in rows)
    end = max(int(r["end_ms"]) for r in rows)
    check(end - start <= 2 * 86_400_000, "Check one daily export at a time")
    coin = "xyz:" + symbol
    args = dict(coin=coin, interval="1m", startTime=start, endTime=end - 1)
    body = json.dumps(dict(type="candleSnapshot", req=args)).encode()
    request = Request("https://api.hyperliquid.xyz/info", data=body,
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=20) as response:
        candles = json.load(response)
    bars = {}
    for c in candles:
        t = c["t"]
        if not start <= t < end:
            continue
        check(t not in bars and t % MINUTE == 0 and c["T"] == t + MINUTE - 1
              and c["s"] == coin and c["i"] == "1m", "Unexpected candle identity")
        bars[t] = number(c, "v") * number(c, "c")
    for r in rows:
        times = range(int(r["start_ms"]), int(r["end_ms"]), MINUTE)
        check(all(t in bars for t in times), f"Missing or expired candles for {coin}")
        total = sum(bars[t] for t in times)
        check(abs(total - number(r, "actual")) <= 0.005001,
              f"Market data mismatch for {coin} at {r['start_ms']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--earlier", type=Path, help="Prior export with the same filters")
    parser.add_argument("--receipt", type=Path, help="Verify the frozen issuance digest for selected slots")
    parser.add_argument("--exchange", action="store_true", help="Also query public Hyperliquid minute candles")
    args = parser.parse_args()
    rows = load(args.csv)
    if args.receipt:
        reference = json.loads(args.receipt.read_text(encoding="utf-8"))
        check(receipt(rows, reference["slot_ms"]) == reference, "Issuance receipt mismatch")
    if args.earlier:
        compare(load(args.earlier), rows)
    counts, closed = Counter(), defaultdict(list)
    for k, r in rows.items():
        try:
            status = verify(r)
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"{k} failed verification: {exc}") from exc
        counts[status] += 1
        if status == "settled":
            closed[r["symbol"]].append(r)
    if args.exchange:
        check(closed, "No settled forecasts for exchange verification")
        for symbol, group in closed.items():
            reconcile(symbol, group)
    results = [r for group in closed.values() for r in group]
    report = dict(rows=len(rows), counts=dict(counts), exchange_checked=len(results) if args.exchange else 0)
    if args.receipt:
        report["receipt_verified"] = reference["sha256"]
    if results:
        for field in ("absolute_error", "market_error", "brier", "brier_market"):
            report["mean_" + field] = fmean(float(r[field]) for r in results)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
