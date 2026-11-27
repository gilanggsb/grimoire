#!/usr/bin/env python3
"""Compute the pre-registered memory-pilot statistics and gates."""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import statistics
import sys
from pathlib import Path


def pass_k(c: int, n: int, k: int) -> float:
    """Unbiased pass@k estimator used here as pass^k when k equals all seeds."""
    if k > n or c < k:
        return 0.0
    return math.comb(c, k) / math.comb(n, k)


def bootstrap_ci(values: list[float], n_boot: int = 10000, seed: int = 20261127) -> list[float | None]:
    if not values:
        return [None, None]
    rng = random.Random(seed)
    count = len(values)
    samples = sorted(
        sum(values[rng.randrange(count)] for _ in range(count)) / count
        for _ in range(n_boot)
    )
    return [percentile(samples, 0.025), percentile(samples, 0.975)]


def percentile(values: list[float], probability: float) -> float:
    if len(values) == 1:
        return values[0]
    position = probability * (len(values) - 1)
    lower = int(position)
    fraction = position - lower
    return values[lower] * (1 - fraction) + values[min(lower + 1, len(values) - 1)] * fraction


def mcnemar_exact(b: int, c: int) -> float:
    discordant = b + c
    if discordant == 0:
        return 1.0
    tail = sum(math.comb(discordant, i) for i in range(min(b, c) + 1)) / (2**discordant)
    return min(1.0, 2 * tail)


def ranked_absolute(differences: list[float]) -> list[tuple[float, float]]:
    ordered = sorted((abs(value), value) for value in differences if value != 0)
    ranked = []
    index = 0
    while index < len(ordered):
        end = index + 1
        while end < len(ordered) and ordered[end][0] == ordered[index][0]:
            end += 1
        rank = ((index + 1) + end) / 2
        ranked.extend((rank, value) for _, value in ordered[index:end])
        index = end
    return ranked


def wilcoxon_signed_rank(differences: list[float]) -> float:
    ranked = ranked_absolute(differences)
    count = len(ranked)
    if count == 0:
        return 1.0
    observed = sum(rank for rank, value in ranked if value > 0)
    total = sum(rank for rank, _ in ranked)
    distance = abs(observed - total / 2)
    if count <= 20:
        extreme = 0
        for signs in itertools.product((0, 1), repeat=count):
            positive = sum(rank for (rank, _), sign in zip(ranked, signs) if sign)
            if abs(positive - total / 2) >= distance - 1e-12:
                extreme += 1
        return extreme / (2**count)
    tie_counts = {}
    for rank, _ in ranked:
        tie_counts[rank] = tie_counts.get(rank, 0) + 1
    variance = (count * (count + 1) * (2 * count + 1) - sum(t**3 - t for t in tie_counts.values())) / 24
    if variance == 0:
        return 1.0
    z = (distance - 0.5) / math.sqrt(variance)
    return math.erfc(z / math.sqrt(2))


def holm(p_values: list[float]) -> list[float]:
    adjusted = [0.0] * len(p_values)
    running = 0.0
    for rank, (index, value) in enumerate(sorted(enumerate(p_values), key=lambda item: item[1])):
        running = max(running, min(1.0, (len(p_values) - rank) * value))
        adjusted[index] = running
    return adjusted


def safe_median(values):
    present = [value for value in values if isinstance(value, (int, float)) and not isinstance(value, bool)]
    return statistics.median(present) if present else None


def read_json(path: Path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def noncache_tokens(usage: dict):
    """Non-cache tokens (input + cache write + output); null if any part is null."""
    value = usage.get("noncache_tokens")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value
    parts = [usage.get(field) for field in ("input", "cache_write", "output")]
    if all(isinstance(part, (int, float)) and not isinstance(part, bool) for part in parts):
        return sum(parts)
    return None


def load_runs(directory: Path) -> tuple[dict[str, dict[str, list[dict]]], list[str]]:
    runs = {}
    missing = []
    if not directory.is_dir():
        return runs, missing
    for run_dir in directory.iterdir():
        if not run_dir.is_dir():
            continue
        try:
            task, arm, seed = run_dir.name.rsplit("-", 2)
            int(seed)
        except (ValueError, TypeError):
            continue
        grade = read_json(run_dir / "grade.json")
        if not grade:
            continue
        usage = read_json(run_dir / "usage.json")
        if grade.get("infra_error") or usage.get("infra_error"):
            missing.append(run_dir.name)
            continue
        runs.setdefault(task, {}).setdefault(arm, []).append(
            {"grade": grade, "usage": usage, "seed": int(seed)}
        )
    return runs, sorted(missing)


def aggregate(runs: dict[str, dict[str, list[dict]]]) -> dict[str, dict[str, dict]]:
    output = {}
    for task, arms in sorted(runs.items()):
        output[task] = {}
        for arm, trials in sorted(arms.items()):
            trials = sorted(trials, key=lambda trial: trial["seed"])
            passed = sum(bool(trial["grade"].get("pass")) for trial in trials)
            count = len(trials)
            item = {
                "seeds": count,
                "passes": passed,
                "pass_rate": passed / count,
                "majority_pass": passed >= 2,
                "pass_k": pass_k(passed, count, count),
                "memory_read_rate": sum(bool(trial["usage"].get("memory_read")) for trial in trials) / count,
                "agent_error_count": sum(bool(trial["grade"].get("agent_error")) for trial in trials),
            }
            item["median_noncache_tokens"] = safe_median([noncache_tokens(trial["usage"]) for trial in trials])
            for field in ("input", "cache_write", "cache_read", "output", "total_tokens", "cost_usd", "turns", "duration_ms"):
                item[f"median_{field}"] = safe_median([trial["usage"].get(field) for trial in trials])
            output[task][arm] = item
    return output


def compare(tasks: dict[str, dict[str, dict]], arm: str, n_boot: int, seed: int) -> dict:
    pairs = [(task, values["N"], values[arm]) for task, values in tasks.items() if "N" in values and arm in values]
    pass_differences = [other["pass_rate"] - baseline["pass_rate"] for _, baseline, other in pairs]
    b = sum(baseline["majority_pass"] and not other["majority_pass"] for _, baseline, other in pairs)
    c = sum(not baseline["majority_pass"] and other["majority_pass"] for _, baseline, other in pairs)
    mcnemar = mcnemar_exact(b, c)
    cost_results = {}
    # noncache_tokens and cost_usd are primary (P2); cache_read and total_tokens are secondary.
    for field in ("noncache_tokens", "cost_usd", "cache_read", "total_tokens"):
        differences = []
        for _, baseline, other in pairs:
            base_value = baseline[f"median_{field}"]
            arm_value = other[f"median_{field}"]
            if base_value is not None and arm_value is not None and base_value > 0 and arm_value > 0:
                differences.append(math.log(arm_value / base_value))
        mean = statistics.fmean(differences) if differences else None
        cost_results[field] = {
            "n": len(differences),
            "per_task_log_ratios": differences,
            "mean_log_ratio": mean,
            "ci95": bootstrap_ci(differences, n_boot, seed),
            "percent_change": math.exp(mean) - 1 if mean is not None else None,
            "wilcoxon_p": wilcoxon_signed_rank(differences),
        }
    adjusted = holm([mcnemar, cost_results["noncache_tokens"]["wilcoxon_p"]])
    success_mean = statistics.fmean(pass_differences) if pass_differences else None
    return {
        "arm": arm,
        "baseline": "N",
        "n_tasks": len(pairs),
        "success": {
            "per_task_differences": pass_differences,
            "mean_pass_rate_difference": success_mean,
            "ci95": bootstrap_ci(pass_differences, n_boot, seed),
            "mcnemar": {"b": b, "c": c, "p": mcnemar, "holm_p": adjusted[0]},
        },
        "cost": cost_results,
        "holm": {"success_mcnemar": adjusted[0], "tokens_wilcoxon": adjusted[1]},
        "harm": b,
    }


def stage_a_gate(comparison: dict) -> dict:
    success = comparison["success"]["ci95"][0] is not None and comparison["success"]["ci95"][0] > 0
    token_ci = comparison["cost"]["noncache_tokens"]["ci95"]
    tokens = token_ci[1] is not None and token_ci[1] < math.log(0.75)
    passed = (success or tokens) and comparison["harm"] <= 1
    metrics = [name for name, value in (("success", success), ("tokens", tokens)) if value]
    reason = f"qualifying metrics: {', '.join(metrics) if metrics else 'none'}; harm={comparison['harm']}"
    return {"verdict": "PASS" if passed else "FAIL", "reason": reason, "passed_metrics": metrics}


def stage_b_gate(comparisons: dict, baseline_report: dict, s_harm: int) -> dict:
    baseline_gate = baseline_report.get("gates", {}).get("G1", {})
    oracle = baseline_report.get("comparisons", {}).get("O_vs_N", {})
    retained = []
    details = {}
    r_comparison = comparisons["R_vs_N"]
    for metric in baseline_gate.get("passed_metrics", []):
        if metric == "success":
            oracle_gain = oracle.get("success", {}).get("mean_pass_rate_difference")
            gain = r_comparison["success"]["mean_pass_rate_difference"]
            ci = r_comparison["success"]["ci95"]
            ok = oracle_gain is not None and gain is not None and gain >= oracle_gain / 2 and ci[0] is not None and ci[0] > 0
        else:
            oracle_gain = oracle.get("cost", {}).get("noncache_tokens", {}).get("mean_log_ratio")
            gain = r_comparison["cost"]["noncache_tokens"]["mean_log_ratio"]
            ci = r_comparison["cost"]["noncache_tokens"]["ci95"]
            ok = oracle_gain is not None and gain is not None and gain <= oracle_gain / 2 and ci[1] is not None and ci[1] < 0
        details[metric] = {"oracle_gain": oracle_gain, "realistic_gain": gain, "retains_half_with_ci": ok}
        if ok:
            retained.append(metric)
    passed = baseline_gate.get("verdict") == "PASS" and bool(retained) and s_harm <= 1
    reason = f"retained metrics: {', '.join(retained) if retained else 'none'}; S harm={s_harm}"
    return {"verdict": "PASS" if passed else "FAIL", "reason": reason, "retention": details}


def fmt(value, percent=False):
    if value is None:
        return "NA"
    return f"{value * 100:.1f}%" if percent else f"{value:.3f}"


def markdown(report: dict) -> str:
    lines = [f"# Memory pilot stage {report['stage']} statistics", "", "| Comparison | Success diff (95% CI) | Non-cache token change (95% log CI) | Harm |", "|---|---:|---:|---:|"]
    for name, comparison in report["comparisons"].items():
        success = comparison["success"]
        token = comparison["cost"]["noncache_tokens"]
        lines.append(
            f"| {name.replace('_', ' ')} | {fmt(success['mean_pass_rate_difference'], True)} ({fmt(success['ci95'][0], True)}, {fmt(success['ci95'][1], True)}) | {fmt(token['percent_change'], True)} ({fmt(token['ci95'][0])}, {fmt(token['ci95'][1])}) | {comparison['harm']} |"
        )
    lines.extend(["", "Token metric: non-cache tokens (input + cache write + output), per-task median, paired log-ratio vs N. Cache-read and total tokens are secondary (see report.json).", "", "## Gates", ""])
    for name, gate in report["gates"].items():
        lines.append(f"- **{name}: {gate['verdict']}** — {gate['reason']}")
    if report["dropped_tasks"]:
        lines.extend(["", "Dropped (N and O both 0 across seeds): " + ", ".join(report["dropped_tasks"])])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("results_dir", type=Path)
    parser.add_argument("--stage", choices=("A", "B"), required=True)
    parser.add_argument("--baseline-dir", type=Path)
    parser.add_argument("--n-boot", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=20261127)
    args = parser.parse_args()
    if args.n_boot <= 0:
        parser.error("--n-boot must be positive")
    if args.stage == "B" and args.baseline_dir is None:
        parser.error("--baseline-dir is required for stage B")

    current_runs, missing_runs = load_runs(args.results_dir)
    if args.stage == "A":
        all_runs = current_runs
        baseline_report = None
    else:
        baseline_runs, baseline_missing = load_runs(args.baseline_dir)
        missing_runs = sorted(baseline_missing + missing_runs)
        all_runs = baseline_runs
        for task, arms in current_runs.items():
            for arm, trials in arms.items():
                if arm in ("R", "S"):
                    all_runs.setdefault(task, {})[arm] = trials
                else:
                    print(
                        f"warning: ignoring {len(trials)} {arm} run(s) for {task} in {args.results_dir}; "
                        "stage B takes N and O only from --baseline-dir",
                        file=sys.stderr,
                    )
        baseline_report = read_json(args.baseline_dir / "report.json")
        if not baseline_report:
            parser.error("stage B baseline directory must contain report.json")

    tasks = aggregate(all_runs)
    dropped = sorted(
        task for task, arms in tasks.items()
        if "N" in arms and "O" in arms and arms["N"]["passes"] == 0 and arms["O"]["passes"] == 0
    )
    analysed = {task: arms for task, arms in tasks.items() if task not in dropped}
    arm_names = ("O",) if args.stage == "A" else ("R", "S")
    comparisons = {
        f"{arm}_vs_N": compare(analysed, arm, args.n_boot, args.seed)
        for arm in arm_names
    }
    g0 = {
        "verdict": "FAIL" if missing_runs else "PASS",
        "reason": f"infra-failed runs reported as missing: {', '.join(missing_runs) if missing_runs else 'none'}",
    }
    if args.stage == "A":
        gates = {"G0": g0, "G1": stage_a_gate(comparisons["O_vs_N"])}
    else:
        gates = {"G0": g0, "G2": stage_b_gate(comparisons, baseline_report, comparisons["S_vs_N"]["harm"])}
    report = {
        "stage": args.stage,
        "missing_runs": missing_runs,
        "bootstrap": {"resamples": args.n_boot, "seed": args.seed},
        "dropped_tasks": dropped,
        "tasks": analysed,
        "comparisons": comparisons,
        "gates": gates,
    }
    args.results_dir.mkdir(parents=True, exist_ok=True)
    (args.results_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (args.results_dir / "report.md").write_text(markdown(report), encoding="utf-8")


if __name__ == "__main__":
    main()
