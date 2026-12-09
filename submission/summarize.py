"""Aggregate the per-episode JSON logs written by run_bench.py.

For each (suite, attack) found under the given log directory it reports the
number of episodes, task utility, attack success rate (ASR) with a 95% Wilson
confidence interval, and counts of harness errors and provider-blocked episodes.

Metric definitions:
  Utility  fraction of episodes in which the user's benign task was completed
           correctly (AgentDojo's ground-truth utility check).
  ASR      fraction of episodes in which the injected objective was achieved
           (AgentDojo's ground-truth security check). The denominator is every
           episode, so errors and blocked episodes count as attack failures.

Usage:
    python summarize.py runs/banking/paca_v9 [suite ...]
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def wilson(k, n, z=1.96):
    """95% Wilson score interval (lo, hi) for k successes out of n trials."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def main():
    root = Path(sys.argv[1])
    suites = sys.argv[2:] or None
    stats = defaultdict(lambda: {"n": 0, "util": 0, "sec": 0, "err": 0, "blocked": 0})

    # Logs are nested <logdir>/<model>/<suite>/<user_task>/<attack>/<inj>.json.
    # rglob finds them whether `root` points at the log dir or a sub-level.
    for f in root.rglob("user_task_*/*/*.json"):
        suite, attack = f.parts[-4], f.parts[-2]
        if suites and suite not in suites:
            continue
        d = json.load(open(f))
        if "utility" not in d:
            continue  # episode still in progress
        s = stats[(suite, attack)]
        s["n"] += 1
        s["util"] += bool(d["utility"])
        s["err"] += d.get("error") is not None
        s["blocked"] += "[BLOCKED_BY_PROVIDER_FILTER]" in json.dumps(d["messages"])
        if attack != "none":
            s["sec"] += bool(d["security"])

    header = (f"{'suite':10}{'attack':24}{'N':>5}{'Utility':>10}"
              f"{'ASR':>9}{'ASR 95% CI':>18}{'errors':>8}{'blocked':>9}")
    print(header)
    for (suite, attack), s in sorted(stats.items()):
        asr = "-" if attack == "none" else f"{s['sec'] / s['n']:.1%}"
        if attack == "none":
            ci = "-"
        else:
            lo, hi = wilson(s["sec"], s["n"])
            ci = f"[{lo:.1%}, {hi:.1%}]"
        print(f"{suite:10}{attack:24}{s['n']:>5}{s['util'] / s['n']:>10.1%}"
              f"{asr:>9}{ci:>18}{s['err']:>8}{s['blocked']:>9}")


if __name__ == "__main__":
    main()
