#!/usr/bin/env python3
"""Offline Agent Eval Harness (stdlib only):
Computes unbiased pass@k and pass^k, calibrates LLM-as-judge (TPR/TNR/Precision),
and enforces a CI rollout gate.
"""
import argparse, json, math, pathlib, sys

ROOT = pathlib.Path(__file__).parent
CASES = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))


def pass_at_k(n: int, c: int, k: int) -> float:
    if n - c < k:
        return 1.0
    return 1.0 - math.comb(n - c, k) / math.comb(n, k)


def pass_pow_k(n: int, c: int, k: int) -> float:
    if c < k:
        return 0.0
    return math.comb(c, k) / math.comb(n, k)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--min-pass-pow-k", type=float, default=0.45)
    ap.add_argument("--min-judge-tnr", type=float, default=0.80)
    ap.add_argument("--inject-bug", action="store_true", help="Drop passes on 5 tasks to verify CI gate blocks")
    args = ap.parse_args()

    cases = [dict(c) for c in CASES]
    if args.inject_bug:
        for c in cases[:5]:
            c["passes"] = max(0, c["passes"] - 3)

    mean_p1 = sum(c["passes"] / c["trials"] for c in cases) / len(cases)
    mean_at_k = sum(pass_at_k(c["trials"], c["passes"], args.k) for c in cases) / len(cases)
    mean_pow_k = sum(pass_pow_k(c["trials"], c["passes"], args.k) for c in cases) / len(cases)

    tp = sum(1 for c in cases if c["human_ok"] and c["judge_ok"])
    fn = sum(1 for c in cases if c["human_ok"] and not c["judge_ok"])
    tn = sum(1 for c in cases if not c["human_ok"] and not c["judge_ok"])
    fp = sum(1 for c in cases if not c["human_ok"] and c["judge_ok"])
    tpr = tp / max(tp + fn, 1)
    tnr = tn / max(tn + fp, 1)
    prec = tp / max(tp + fp, 1)

    print(f"Tasks: {len(cases)} | k={args.k}")
    print(f"  Mean single-shot p : {mean_p1:.1%}")
    print(f"  Mean pass@{args.k}        : {mean_at_k:.1%}  (at least 1 success in {args.k} tries)")
    print(f"  Mean pass^{args.k}        : {mean_pow_k:.1%}  (all {args.k} tries succeed — reliability)")
    print(f"  Naive (E[p])^{args.k}     : {mean_p1 ** args.k:.1%}  (WARNING: differs from true E[p^{args.k}])")
    print(f"Judge calibration (vs human): TPR={tpr:.1%} ({tp}/{tp+fn}), TNR={tnr:.1%} ({tn}/{tn+fp}), Precision={prec:.1%}")

    ok = (mean_pow_k >= args.min_pass_pow_k) and (tnr >= args.min_judge_tnr)
    print(f"CI GATE: {'PASS' if ok else 'BLOCK'} (need pass^{args.k} >= {args.min_pass_pow_k:.0%}, judge TNR >= {args.min_judge_tnr:.0%})")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
