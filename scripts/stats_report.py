#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
投稿前统计补充分析工具。

独立于训练框架，只读取每次运行落盘的逐样本预测，产出审稿人要求的
均值±标准差、McNemar 检验、bootstrap 置信区间和成表。

期望的目录结构：

    runs/<model>/<seed_dir>/predictions.npz
        sample_id : (N,)  测试集样本标识，跨模型必须一致
        y_true    : (N,)  0/1
        y_pred    : (N,)  0/1
        y_prob    : (N,)  正类概率，可选

用法见 docs/补充实验统计规范.md
"""
import argparse
import glob
import json
import os
from math import comb

import numpy as np

SEEDS = [42, 1337, 2024, 3407, 20260821]
POS_LABEL = 1          # 虚假信息为正类
N_BOOTSTRAP = 10000
RNG_SEED = 20260821


# ---------------------------------------------------------------- 载入

def load_runs(run_dir):
    """读取一个模型目录下所有种子的预测，按 sample_id 对齐后返回。"""
    paths = sorted(glob.glob(os.path.join(run_dir, "*", "predictions.npz")))
    if not paths:
        raise SystemExit(f"{run_dir} 下没有找到 */predictions.npz")

    runs, order = [], None
    for p in paths:
        d = np.load(p, allow_pickle=True)
        sid = np.asarray(d["sample_id"])
        idx = np.argsort(sid)
        if order is None:
            order = sid[idx]
        elif not np.array_equal(order, sid[idx]):
            raise SystemExit(
                f"{p} 的 sample_id 与其他运行不一致，无法配对。"
                "请确认所有模型使用同一份测试集划分。"
            )
        runs.append({
            "path": p,
            "y_true": np.asarray(d["y_true"])[idx],
            "y_pred": np.asarray(d["y_pred"])[idx],
            "y_prob": np.asarray(d["y_prob"])[idx] if "y_prob" in d else None,
        })
    return runs


# ---------------------------------------------------------------- 指标

def prf(y_true, y_pred, pos=POS_LABEL):
    tp = int(np.sum((y_pred == pos) & (y_true == pos)))
    fp = int(np.sum((y_pred == pos) & (y_true != pos)))
    fn = int(np.sum((y_pred != pos) & (y_true == pos)))
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def metrics(y_true, y_pred):
    p, r, f = prf(y_true, y_pred)
    _, _, f_neg = prf(y_true, y_pred, pos=1 - POS_LABEL)
    return {
        "acc": float(np.mean(y_true == y_pred)),
        "precision_fake": p,
        "recall_fake": r,
        "f1_fake": f,
        "f1_macro": (f + f_neg) / 2,
    }


# ---------------------------------------------------------------- 检验

def mcnemar(y_true, pred_a, pred_b):
    """精确 McNemar 检验。b+c 较小时用二项分布精确解，否则用卡方近似。"""
    a_ok, b_ok = pred_a == y_true, pred_b == y_true
    n01 = int(np.sum(a_ok & ~b_ok))     # A 对 B 错
    n10 = int(np.sum(~a_ok & b_ok))     # A 错 B 对
    n = n01 + n10
    if n == 0:
        return {"n01": 0, "n10": 0, "p_value": 1.0, "method": "identical"}

    if n < 25:
        k = min(n01, n10)
        tail = sum(comb(n, i) for i in range(k + 1)) / (2 ** n)
        return {"n01": n01, "n10": n10,
                "p_value": float(min(1.0, 2 * tail)), "method": "exact-binomial"}

    chi2 = (abs(n01 - n10) - 1) ** 2 / n          # 连续性校正
    # 自由度 1 的卡方上尾概率 = erfc(sqrt(chi2/2))
    from math import erfc, sqrt
    return {"n01": n01, "n10": n10,
            "p_value": float(erfc(sqrt(chi2 / 2))), "method": "chi2-corrected"}


def bootstrap_delta(y_true, pred_a, pred_b, metric="f1_fake",
                    n_boot=N_BOOTSTRAP, seed=RNG_SEED):
    """配对 bootstrap：重采样样本，计算 metric(A) - metric(B) 的分布。"""
    rng = np.random.default_rng(seed)
    n = len(y_true)
    deltas = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, n)
        deltas[i] = (metrics(y_true[idx], pred_a[idx])[metric]
                     - metrics(y_true[idx], pred_b[idx])[metric])
    return {
        "delta_point": float(metrics(y_true, pred_a)[metric]
                             - metrics(y_true, pred_b)[metric]),
        "ci_low": float(np.percentile(deltas, 2.5)),
        "ci_high": float(np.percentile(deltas, 97.5)),
        "p_delta_gt_0": float(np.mean(deltas > 0)),
    }


def bootstrap_ci(values, n_boot=N_BOOTSTRAP, seed=RNG_SEED):
    """单指标的 bootstrap 百分位 95% CI（用于 Acc@K 一类排序指标）。"""
    rng = np.random.default_rng(seed)
    v = np.asarray(values, dtype=float)
    stats = np.array([np.mean(rng.choice(v, len(v), replace=True))
                      for _ in range(n_boot)])
    return {
        "point": float(np.mean(v)),
        "ci_low": float(np.percentile(stats, 2.5)),
        "ci_high": float(np.percentile(stats, 97.5)),
    }


def holm_bonferroni(pvals):
    """Holm-Bonferroni 校正，返回与输入同序的校正后 p 值。"""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adjusted, running = [0.0] * m, 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvals[i])
        adjusted[i] = min(1.0, running)
    return adjusted


# ---------------------------------------------------------------- 汇总

def summarize(run_dir):
    runs = load_runs(run_dir)
    per_seed = [metrics(r["y_true"], r["y_pred"]) for r in runs]
    keys = per_seed[0].keys()
    out = {"run_dir": run_dir, "n_seeds": len(runs), "per_seed": per_seed,
           "aggregate": {}}
    for k in keys:
        vals = np.array([m[k] for m in per_seed])
        out["aggregate"][k] = {
            "mean": float(vals.mean()),
            "std": float(vals.std(ddof=1)) if len(vals) > 1 else 0.0,
            "min": float(vals.min()),
            "max": float(vals.max()),
        }
    if len(runs) < 5:
        out["warning"] = (f"只有 {len(runs)} 个种子。审稿人通常期望 5 个；"
                          "少于 5 个须在正文说明原因。")
    return out


def compare(dir_a, dir_b, metric):
    runs_a, runs_b = load_runs(dir_a), load_runs(dir_b)
    y_true = runs_a[0]["y_true"]

    # 逐种子配对（按顺序两两对应），再报中位种子的检验作为主结果
    pairs = []
    for ra, rb in zip(runs_a, runs_b):
        mc = mcnemar(y_true, ra["y_pred"], rb["y_pred"])
        pairs.append({"a": os.path.basename(os.path.dirname(ra["path"])),
                      "b": os.path.basename(os.path.dirname(rb["path"])),
                      "mcnemar": mc})

    # 多数投票集成后的配对比较，作为稳健主结果
    ens_a = (np.mean([r["y_pred"] for r in runs_a], axis=0) >= 0.5).astype(int)
    ens_b = (np.mean([r["y_pred"] for r in runs_b], axis=0) >= 0.5).astype(int)

    return {
        "metric": metric,
        "a": summarize(dir_a)["aggregate"][metric],
        "b": summarize(dir_b)["aggregate"][metric],
        "per_seed_mcnemar": pairs,
        "majority_vote": {
            "mcnemar": mcnemar(y_true, ens_a, ens_b),
            "bootstrap": bootstrap_delta(y_true, ens_a, ens_b, metric),
        },
        "note": ("主证据用 McNemar（配对名义数据）；bootstrap CI 用于报告 "
                 "F1 差值的不确定性。跨种子 t 检验 n=5 效力低，仅作辅助。"),
    }


def rank_ci(run_dir, k):
    """Top-K 命中率的 bootstrap CI。需要 predictions.npz 内含 hit@k 逐事件 0/1。"""
    paths = sorted(glob.glob(os.path.join(run_dir, "*", "predictions.npz")))
    if not paths:
        raise SystemExit(f"{run_dir} 下没有找到 */predictions.npz")
    key = f"hit_at_{k}"
    out = {"run_dir": run_dir, "k": k, "per_seed": []}
    pooled = []
    for p in paths:
        d = np.load(p, allow_pickle=True)
        if key not in d:
            raise SystemExit(
                f"{p} 缺少 '{key}'。请在推理阶段为每个事件落盘 "
                f"{key}（该事件的标注源头是否落入 Top-{k} 候选，0/1）。"
            )
        hits = np.asarray(d[key], dtype=float)
        pooled.append(hits)
        out["per_seed"].append({
            "seed_dir": os.path.basename(os.path.dirname(p)),
            "n_events": int(len(hits)),
            **bootstrap_ci(hits),
        })
    vals = np.array([s["point"] for s in out["per_seed"]])
    out["aggregate"] = {"mean": float(vals.mean()),
                        "std": float(vals.std(ddof=1)) if len(vals) > 1 else 0.0}
    out["pooled"] = bootstrap_ci(np.concatenate(pooled))
    return out


def _tex(s):
    """转义 LaTeX 特殊字符，模型目录名常含下划线，不转义会导致编译失败。"""
    for a, b in (("\\", r"\textbackslash{}"), ("_", r"\_"), ("%", r"\%"),
                 ("&", r"\&"), ("#", r"\#"), ("$", r"\$")):
        s = s.replace(a, b)
    return s


def table(base_dir, model_dirs, metric, fmt):
    base = summarize(base_dir)
    y_true = load_runs(base_dir)[0]["y_true"]
    base_runs = load_runs(base_dir)
    ens_base = (np.mean([r["y_pred"] for r in base_runs], axis=0) >= 0.5).astype(int)

    rows, pvals = [], []
    for d in model_dirs:
        s = summarize(d)
        runs = load_runs(d)
        ens = (np.mean([r["y_pred"] for r in runs], axis=0) >= 0.5).astype(int)
        mc = mcnemar(y_true, ens, ens_base)
        bs = bootstrap_delta(y_true, ens, ens_base, metric)
        pvals.append(mc["p_value"])
        rows.append({"name": os.path.basename(d.rstrip("/")),
                     "agg": s["aggregate"][metric], "mc": mc, "bs": bs})

    for row, adj in zip(rows, holm_bonferroni(pvals)):
        row["p_adj"] = adj

    b = base["aggregate"][metric]
    lines = []
    if fmt == "markdown":
        lines.append(f"| 方法 | {metric} (mean ± std, {base['n_seeds']} seeds) "
                     "| Δ | 95% CI of Δ | McNemar p | p (Holm) |")
        lines.append("|---|---|---|---|---|---|")
        lines.append(f"| {os.path.basename(base_dir.rstrip('/'))} (baseline) "
                     f"| {b['mean']:.3f} ± {b['std']:.3f} | — | — | — | — |")
        for r in rows:
            lines.append(
                f"| {r['name']} | {r['agg']['mean']:.3f} ± {r['agg']['std']:.3f} "
                f"| {r['bs']['delta_point']:+.3f} "
                f"| [{r['bs']['ci_low']:+.3f}, {r['bs']['ci_high']:+.3f}] "
                f"| {r['mc']['p_value']:.4f} | {r['p_adj']:.4f} |")
    else:  # latex
        lines.append(r"\begin{tabular}{lccccc}")
        lines.append(r"\toprule")
        lines.append(r"Method & " + _tex(metric)
                     + r" (mean $\pm$ std) & $\Delta$ & 95\% CI & McNemar $p$ & $p_{\mathrm{Holm}}$ \\")
        lines.append(r"\midrule")
        lines.append(f"{_tex(os.path.basename(base_dir.rstrip('/')))} & "
                     f"${b['mean']:.3f} \\pm {b['std']:.3f}$ & -- & -- & -- & -- \\\\")
        for r in rows:
            lines.append(
                f"{_tex(r['name'])} & ${r['agg']['mean']:.3f} \\pm {r['agg']['std']:.3f}$ & "
                f"${r['bs']['delta_point']:+.3f}$ & "
                f"$[{r['bs']['ci_low']:+.3f}, {r['bs']['ci_high']:+.3f}]$ & "
                f"${r['mc']['p_value']:.4f}$ & ${r['p_adj']:.4f}$ \\\\")
        lines.append(r"\bottomrule")
        lines.append(r"\end{tabular}")

    lines.append("")
    lines.append("注：若某行 CI 含 0，如实写\"未观察到显著差异\"，不要硬说有效。")
    return "\n".join(lines)


# ---------------------------------------------------------------- CLI

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("summarize", help="单模型多种子汇总")
    s.add_argument("--runs", required=True)

    c = sub.add_parser("compare", help="两模型配对比较")
    c.add_argument("--a", required=True)
    c.add_argument("--b", required=True)
    c.add_argument("--metric", default="f1_fake")

    r = sub.add_parser("rank-ci", help="Top-K 命中率 bootstrap CI")
    r.add_argument("--runs", required=True)
    r.add_argument("--k", type=int, default=5)

    t = sub.add_parser("table", help="生成主表/消融表")
    t.add_argument("--base", required=True)
    t.add_argument("--models", nargs="+", required=True)
    t.add_argument("--metric", default="f1_fake")
    t.add_argument("--format", choices=["markdown", "latex"], default="markdown")

    a = ap.parse_args()
    if a.cmd == "summarize":
        print(json.dumps(summarize(a.runs), ensure_ascii=False, indent=2))
    elif a.cmd == "compare":
        print(json.dumps(compare(a.a, a.b, a.metric), ensure_ascii=False, indent=2))
    elif a.cmd == "rank-ci":
        print(json.dumps(rank_ci(a.runs, a.k), ensure_ascii=False, indent=2))
    elif a.cmd == "table":
        print(table(a.base, a.models, a.metric, a.format))


if __name__ == "__main__":
    main()
