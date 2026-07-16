# -*- coding: utf-8 -*-
"""
博士论文送审前【05 甲类】统计复算工具
================================================================
把真实预测/种子日志喂入本脚本，自动算出：
  1) 五随机种子 mean±std（Acc/Precision/Recall/虚假类F1/Macro-F1/PR-AUC/ROC-AUC）
  2) 配对显著性检验：McNemar（精确二项）、paired-bootstrap 95%CI、跨种子 Wilcoxon，
     并做 Holm-Bonferroni 多重比较校正；显著性标记 */**/*** 仅由真实 p 值产生
  3) 混淆矩阵 + 反算校验（检验是否能复现主表 Acc/P/R/F1，对应 P0-2）
  4) 去维度消融：错误集合交叉率、融合独有纠正比例（对应 P0-3）
  5) 源头候选排序：Acc@K、Recall@K、MRR、源头可见率、候选集规模分布（对应 P1-3）

⚠ 本工具只做"计算"，不产生任何数据。demo 数据为合成、仅用于验证流水线可运行，
   严禁写入论文。请用真实日志替换 demo。

用法：
  python compute_stats.py --demo            # 用合成数据跑通全流程（输出到 output_stats/）
  python compute_stats.py --data ./mydata   # 用真实数据（目录结构见 README）
"""
import os, sys, argparse, glob, csv, json
import numpy as np
from scipy import stats as st

# 显著性标记：仅在有真实 p 值时使用
def sig_marker(p):
    if p is None or (isinstance(p, float) and np.isnan(p)): return ''
    if p < 0.001: return '***'
    if p < 0.01:  return '**'
    if p < 0.05:  return '*'
    return ''   # 不显著：不加标记

# ---------------------------------------------------------------- 基础指标
def metrics(y_true, y_pred, y_score=None):
    y_true = np.asarray(y_true); y_pred = np.asarray(y_pred)
    TP = int(((y_pred == 1) & (y_true == 1)).sum())
    FP = int(((y_pred == 1) & (y_true == 0)).sum())
    TN = int(((y_pred == 0) & (y_true == 0)).sum())
    FN = int(((y_pred == 0) & (y_true == 1)).sum())
    acc = (TP + TN) / max(1, len(y_true))
    prec = TP / max(1, TP + FP)
    rec = TP / max(1, TP + FN)
    f1 = 2 * prec * rec / max(1e-12, prec + rec)
    # macro-F1（正负两类）
    prec0 = TN / max(1, TN + FN); rec0 = TN / max(1, TN + FP)
    f10 = 2 * prec0 * rec0 / max(1e-12, prec0 + rec0)
    macro = (f1 + f10) / 2
    out = dict(TP=TP, FP=FP, TN=TN, FN=FN, Accuracy=acc, Precision=prec,
               Recall=rec, F1_pos=f1, Macro_F1=macro)
    if y_score is not None:
        y_score = np.asarray(y_score, float)
        try:
            from sklearn.metrics import average_precision_score, roc_auc_score
            out['PR_AUC'] = float(average_precision_score(y_true, y_score))
            out['ROC_AUC'] = float(roc_auc_score(y_true, y_score))
        except Exception:
            out['PR_AUC'] = _pr_auc(y_true, y_score)
            out['ROC_AUC'] = _roc_auc(y_true, y_score)
    return out

def _roc_auc(y, s):  # 无 sklearn 时的 AUC（Mann-Whitney）
    y = np.asarray(y); s = np.asarray(s, float)
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0: return float('nan')
    order = st.rankdata(np.concatenate([pos, neg]))
    r1 = order[:len(pos)].sum()
    return float((r1 - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))

def _pr_auc(y, s):
    y = np.asarray(y); s = np.asarray(s, float)
    idx = np.argsort(-s); y = y[idx]
    tp = np.cumsum(y == 1); fp = np.cumsum(y == 0)
    P = max(1, (y == 1).sum())
    rec = tp / P; prec = tp / np.maximum(1, tp + fp)
    rec = np.concatenate([[0], rec]); prec = np.concatenate([[1], prec])
    return float(np.sum((rec[1:] - rec[:-1]) * prec[1:]))

# ---------------------------------------------------------------- 五种子汇总
def five_seed_summary(model_dir):
    files = sorted(glob.glob(os.path.join(model_dir, 'seed*.csv')))
    if not files: return None
    per = []
    for f in files:
        yt, yp, ys = _read_pred(f)
        per.append(metrics(yt, yp, ys))
    keys = ['Accuracy', 'Precision', 'Recall', 'F1_pos', 'Macro_F1', 'PR_AUC', 'ROC_AUC']
    summ = {}
    for k in keys:
        vals = [m[k] for m in per if k in m and not np.isnan(m.get(k, np.nan))]
        if vals:
            summ[k] = (float(np.mean(vals)), float(np.std(vals, ddof=1) if len(vals) > 1 else 0.0))
    return dict(n_seeds=len(files), per_seed=per, summary=summ)

def _read_pred(path):
    yt, yp, ys = [], [], []
    with open(path) as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            yt.append(int(float(r['y_true']))); yp.append(int(float(r['y_pred'])))
            ys.append(float(r['y_score']) if r.get('y_score', '') != '' else np.nan)
    return np.array(yt), np.array(yp), np.array(ys)

# ---------------------------------------------------------------- 配对检验
def mcnemar_exact(y_true, predA, predB):
    a_ok = (predA == y_true); b_ok = (predB == y_true)
    b = int((a_ok & ~b_ok).sum())   # A对B错
    c = int((~a_ok & b_ok).sum())   # A错B对
    n = b + c
    if n == 0: return dict(b=b, c=c, p=1.0)
    p = float(st.binomtest(min(b, c), n, 0.5).pvalue)
    return dict(b=b, c=c, p=min(1.0, p))

def paired_bootstrap(y_true, predA, predB, metric='F1_pos', B=10000, seed=0):
    rng = np.random.default_rng(seed); n = len(y_true); diffs = []
    for _ in range(B):
        idx = rng.integers(0, n, n)
        dA = metrics(y_true[idx], predA[idx])[metric]
        dB = metrics(y_true[idx], predB[idx])[metric]
        diffs.append(dA - dB)
    diffs = np.array(diffs)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    p = 2 * min((diffs <= 0).mean(), (diffs >= 0).mean())
    return dict(diff=float(diffs.mean()), ci=(float(lo), float(hi)), p=float(min(1.0, p)))

def wilcoxon_seeds(valsA, valsB):
    if len(valsA) < 3: return dict(p=None, note='种子数<3，Wilcoxon 不适用')
    try:
        s, p = st.wilcoxon(valsA, valsB)
        return dict(stat=float(s), p=float(p))
    except Exception as e:
        return dict(p=None, note=str(e))

def holm_bonferroni(pvals):
    items = [(k, v) for k, v in pvals.items() if v is not None]
    order = sorted(items, key=lambda x: x[1]); m = len(order); out = {}
    for i, (k, p) in enumerate(order):
        out[k] = min(1.0, p * (m - i))
    for i in range(1, len(order)):  # 保持单调
        k_prev = order[i-1][0]; k = order[i][0]
        out[k] = max(out[k], out[k_prev])
    return out

# ---------------------------------------------------------------- 混淆矩阵反算校验
def confusion_check(y_true, y_pred, reported=None):
    m = metrics(y_true, y_pred)
    cm = [[m['TN'], m['FP']], [m['FN'], m['TP']]]
    res = dict(confusion=cm, recomputed={k: round(m[k], 4) for k in
               ['Accuracy', 'Precision', 'Recall', 'F1_pos']})
    if reported:
        res['reported'] = reported
        res['max_abs_diff'] = max(abs(m[k] - reported[k]) for k in reported)
        res['consistent'] = res['max_abs_diff'] < 0.005   # 0.5个百分点内
    return res

# ---------------------------------------------------------------- 去维度消融/错误集合
def error_set_analysis(y_true, preds):
    """preds: dict(name -> y_pred)。要求含 'full'。"""
    y_true = np.asarray(y_true); out = {}
    full = np.asarray(preds['full']); full_ok = (full == y_true)
    for name, p in preds.items():
        if name == 'full': continue
        p = np.asarray(p); p_ok = (p == y_true)
        both_wrong = int((~full_ok & ~p_ok).sum())
        full_only = int((full_ok & ~p_ok).sum())     # 融合独有纠正（full对、去维度错）
        var_only = int((~full_ok & p_ok).sum())
        union_err = int((~full_ok | ~p_ok).sum())
        out[name] = dict(
            fusion_exclusive_correction=full_only,
            fusion_exclusive_correction_ratio=full_only / max(1, union_err),
            variant_exclusive_correction=var_only,
            error_cross_rate=both_wrong / max(1, union_err),
        )
    return out

# ---------------------------------------------------------------- Top-K 排序
def ranking_metrics(path, Ks=(1, 3, 5)):
    ev = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            sv = int(float(r.get('source_visible', 1)))
            size = int(float(r.get('candidate_set_size', 0) or 0))
            rk = r.get('true_source_rank', '')
            rk = int(float(rk)) if rk not in ('', 'NA', 'nan', None) else None
            ev.append(dict(sv=sv, size=size, rank=rk))
    sv_events = [e for e in ev if e['sv'] == 1]
    in_set = [e for e in sv_events if e['rank'] is not None]
    n_sv = len(sv_events)
    out = dict(
        n_events=len(ev), n_source_visible=n_sv,
        source_visible_rate=n_sv / max(1, len(ev)),
        candidate_in_set_rate=len(in_set) / max(1, n_sv),
        candidate_size_mean=float(np.mean([e['size'] for e in sv_events])) if sv_events else None,
        candidate_size_median=float(np.median([e['size'] for e in sv_events])) if sv_events else None,
    )
    # 仅在 source-visible 且源头在候选集内的事件上计算
    for K in Ks:
        out[f'Acc@{K}'] = np.mean([1.0 if (e['rank'] is not None and e['rank'] <= K) else 0.0
                                   for e in sv_events]) if sv_events else None
    mrr = np.mean([1.0 / e['rank'] for e in in_set]) if in_set else None
    out['MRR'] = float(mrr) if mrr is not None else None
    out['note'] = 'Acc@K/MRR 仅在 source-visible 事件上计算；候选集外源头计 rank=∞（不入 MRR）'
    return out

# ================================================================ demo 合成数据
def make_demo(root):
    """生成【合成】数据，仅验证流水线；数值不真实，严禁写入论文。"""
    rng = np.random.default_rng(42); N = 875   # 约 TSMMD 测试集规模
    y_true = (rng.random(N) < 0.36).astype(int)  # ~36% 正类
    def gen(base_acc, seedshift):
        r = np.random.default_rng(100 + seedshift)
        correct = r.random(N) < base_acc
        yp = np.where(correct, y_true, 1 - y_true)
        ys = np.clip(np.where(y_true == 1, 0.6, 0.4) + r.normal(0, 0.2, N), 0, 1)
        return yp, ys
    for model, acc in [('CTMC-Net', 0.898), ('MFIR', 0.875)]:
        d = os.path.join(root, 'preds', model); os.makedirs(d, exist_ok=True)
        for k in range(5):
            yp, ys = gen(acc, k + (0 if model == 'CTMC-Net' else 50))
            with open(os.path.join(d, f'seed{k}.csv'), 'w', newline='') as fh:
                w = csv.writer(fh); w.writerow(['event_id', 'y_true', 'y_pred', 'y_score'])
                for i in range(N): w.writerow([i, y_true[i], yp[i], round(ys[i], 4)])
    # 融合/去维度（单测试集）
    fus = os.path.join(root, 'fusion'); os.makedirs(fus, exist_ok=True)
    for name, acc in [('full', 0.921), ('wo_content', 0.86), ('wo_struct', 0.885), ('wo_user', 0.89)]:
        yp, ys = gen(acc, hash(name) % 30)
        with open(os.path.join(fus, f'{name}.csv'), 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(['event_id', 'y_true', 'y_pred', 'y_score'])
            for i in range(N): w.writerow([i, y_true[i], yp[i], round(ys[i], 4)])
    # 排序日志
    with open(os.path.join(root, 'ranking_TMUFD.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['event_id', 'source_visible', 'candidate_set_size', 'true_source_rank'])
        r = np.random.default_rng(7)
        for i in range(300):
            sv = int(r.random() < 0.75)
            size = int(r.integers(5, 40))
            rank = '' if not sv or r.random() < 0.1 else int(min(size, max(1, r.geometric(0.35))))
            w.writerow([i, sv, size, rank])
    print('[demo] 合成数据已写入', root, '（仅测试流水线，严禁写入论文）')

# ================================================================ 主流程
def run(root, reported_main=None):
    os.makedirs('output_stats', exist_ok=True)
    md = ['# 05 甲类 统计复算结果\n', '> 由 compute_stats.py 生成。显著性 */**/*** 仅来自真实 p 值。\n']

    # 1) 五种子汇总 + 2) 配对检验
    preds_root = os.path.join(root, 'preds')
    models = [d for d in sorted(glob.glob(os.path.join(preds_root, '*'))) if os.path.isdir(d)]
    summaries = {}
    md.append('## 1. 五随机种子 mean±std\n')
    md.append('| 模型 | Accuracy | Precision | Recall | 虚假类F1 | Macro-F1 | PR-AUC | ROC-AUC |')
    md.append('|---|---|---|---|---|---|---|---|')
    for mdl in models:
        name = os.path.basename(mdl); s = five_seed_summary(mdl)
        if not s: continue
        summaries[name] = s
        row = [name]
        for k in ['Accuracy', 'Precision', 'Recall', 'F1_pos', 'Macro_F1', 'PR_AUC', 'ROC_AUC']:
            if k in s['summary']:
                mu, sd = s['summary'][k]; row.append(f'{mu*100:.1f}±{sd*100:.1f}')
            else: row.append('—')
        md.append('| ' + ' | '.join(row) + ' |')
    md.append(f'\n（n_seeds={ {k: v["n_seeds"] for k,v in summaries.items()} }）\n')

    # 配对检验：两两模型（以第一个种子的同测试集做 McNemar/bootstrap；跨种子 F1 做 Wilcoxon）
    if len(models) >= 2:
        md.append('## 2. 配对显著性检验（含 Holm-Bonferroni 校正）\n')
        md.append('| 模型对 | McNemar p | bootstrapΔF1 [95%CI] | bootstrap p | Wilcoxon p(种子) |')
        md.append('|---|---|---|---|---|')
        names = list(summaries.keys()); pvals = {}
        rows = []
        for i in range(len(names)):
            for j in range(i+1, len(names)):
                A, Bn = names[i], names[j]
                ytA, ypA, _ = _read_pred(os.path.join(preds_root, A, 'seed0.csv'))
                ytB, ypB, _ = _read_pred(os.path.join(preds_root, Bn, 'seed0.csv'))
                mc = mcnemar_exact(ytA, ypA, ypB)
                bs = paired_bootstrap(ytA, ypA, ypB, 'F1_pos', B=2000)
                fA = [m['F1_pos'] for m in summaries[A]['per_seed']]
                fB = [m['F1_pos'] for m in summaries[Bn]['per_seed']]
                wc = wilcoxon_seeds(fA, fB)
                key = f'{A} vs {Bn}'; pvals[key] = mc['p']
                rows.append((key, mc, bs, wc))
        adj = holm_bonferroni(pvals)
        for key, mc, bs, wc in rows:
            md.append(f"| {key} | {mc['p']:.4f}{sig_marker(mc['p'])} "
                      f"| {bs['diff']*100:+.2f} [{bs['ci'][0]*100:+.2f}, {bs['ci'][1]*100:+.2f}] pp "
                      f"| {bs['p']:.4f}{sig_marker(bs['p'])} "
                      f"| {('%.4f'%wc['p']+sig_marker(wc['p'])) if wc.get('p') is not None else wc.get('note','—')} |")
        md.append(f'\nHolm-Bonferroni 校正后 McNemar p：{ {k: round(v,4) for k,v in adj.items()} }\n')

    # 3) 混淆矩阵反算校验
    if models:
        md.append('## 3. 混淆矩阵与主表反算校验（P0-2）\n')
        m0 = os.path.basename(models[0]); yt, yp, _ = _read_pred(os.path.join(preds_root, m0, 'seed0.csv'))
        chk = confusion_check(yt, yp, reported_main)
        md.append(f'{m0} 混淆矩阵 [[TN,FP],[FN,TP]] = {chk["confusion"]}')
        md.append(f'\n反算指标：{chk["recomputed"]}')
        if reported_main:
            md.append(f'\n主表报告：{reported_main} → 最大绝对差 {chk["max_abs_diff"]:.4f}，'
                      f'一致性：{"通过" if chk["consistent"] else "**不一致，需核对**"}')
        md.append('')

    # 4) 去维度消融
    fus_root = os.path.join(root, 'fusion')
    if os.path.isdir(fus_root):
        md.append('## 4. 去维度消融：错误集合交叉率与融合独有纠正比例（P0-3）\n')
        preds = {}; yt_ref = None
        for f in glob.glob(os.path.join(fus_root, '*.csv')):
            yt, yp, _ = _read_pred(f); preds[os.path.splitext(os.path.basename(f))[0]] = yp; yt_ref = yt
        if 'full' in preds:
            ea = error_set_analysis(yt_ref, preds)
            md.append('| 去维度变体 | 融合独有纠正数 | 融合独有纠正比例 | 变体独有纠正数 | 错误交叉率 |')
            md.append('|---|---|---|---|---|')
            for name, v in ea.items():
                md.append(f"| {name} | {v['fusion_exclusive_correction']} | "
                          f"{v['fusion_exclusive_correction_ratio']:.3f} | "
                          f"{v['variant_exclusive_correction']} | {v['error_cross_rate']:.3f} |")
            md.append('')

    # 5) 排序指标
    for rk in glob.glob(os.path.join(root, 'ranking_*.csv')):
        name = os.path.basename(rk).replace('ranking_', '').replace('.csv', '')
        rm = ranking_metrics(rk)
        md.append(f'## 5. 源头候选排序指标：{name}（P1-3）\n')
        md.append('| 指标 | 值 |'); md.append('|---|---|')
        for k in ['n_events', 'n_source_visible', 'source_visible_rate', 'candidate_in_set_rate',
                  'candidate_size_mean', 'candidate_size_median', 'Acc@1', 'Acc@3', 'Acc@5', 'MRR']:
            v = rm.get(k); md.append(f'| {k} | {v:.4f} |' if isinstance(v, float) else f'| {k} | {v} |')
        md.append(f'\n> {rm["note"]}\n')

    out = '\n'.join(md)
    open('output_stats/结果.md', 'w').write(out)
    print(out)
    print('\n>>> 结果已写入 output_stats/结果.md')

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--demo', action='store_true')
    ap.add_argument('--data', default=None)
    args = ap.parse_args()
    if args.demo:
        root = 'demo_data'; make_demo(root)
        # demo 主表口径（合成，仅演示反算校验流程）
        run(root, reported_main=dict(Accuracy=0.898, Precision=0.882, Recall=0.891, F1_pos=0.886))
    elif args.data:
        run(args.data)
    else:
        print('请指定 --demo 或 --data <目录>；输入格式见 README_输入格式与用法.md')
