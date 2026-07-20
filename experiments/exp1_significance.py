# -*- coding: utf-8 -*-
"""实验一：多种子重复实验汇总与配对显著性检验。

用途：满足评审P0-1——为第4/5/6/7章主表补"均值±标准差 + 配对检验"。

输入（你需要准备的数据）：
  每个模型每个种子一个预测文件（CSV），列：
      sample_id, label, pred, prob
  按如下目录组织：
      runs/<model_name>/seed<k>.csv     （建议 k = 0..4 共5个种子）

输出：
  summary.csv   每个模型的 Acc/P/R/F1 的 mean±std（跨种子）
  pairwise.csv  指定模型对的逐种子配对 t 检验 + 样本级 bootstrap 检验

用法：
  python exp1_significance.py runs/ --pairs CTMC-Net:MFIR CTMC-Net:MCAN
论文回填位置：
  表4-5/表5-4/表6-2/表7-6 改为 mean±std；正文报告 p 值与检验方式；
  图4-5/图7-3 可加误差条（±1 std）。
"""
import argparse, glob, os, sys, math, csv, random
from collections import defaultdict

def load_run(path):
    rows = {}
    with open(path, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            rows[r['sample_id']] = (int(r['label']), int(r['pred']))
    return rows

def prf(pairs, positive=1):
    tp = sum(1 for y, p in pairs if y == positive and p == positive)
    fp = sum(1 for y, p in pairs if y != positive and p == positive)
    fn = sum(1 for y, p in pairs if y == positive and p != positive)
    acc = sum(1 for y, p in pairs if y == p) / max(1, len(pairs))
    prec = tp / max(1, tp + fp); rec = tp / max(1, tp + fn)
    f1 = 2 * prec * rec / max(1e-12, prec + rec)
    return acc, prec, rec, f1

def mean_std(xs):
    m = sum(xs) / len(xs)
    v = sum((x - m) ** 2 for x in xs) / max(1, len(xs) - 1)
    return m, math.sqrt(v)

def paired_t(xs, ys):
    d = [a - b for a, b in zip(xs, ys)]
    n = len(d); md, sd = mean_std(d)
    if sd == 0: return md, float('inf') if md else 0.0, 1.0
    t = md / (sd / math.sqrt(n))
    # 双侧 p 值（t 分布, 自由度 n-1）——scipy 可用时用精确值
    try:
        from scipy import stats
        p = 2 * (1 - stats.t.cdf(abs(t), n - 1))
    except ImportError:
        p = float('nan')  # 无 scipy 时请查 t 表（n=5 时 |t|>2.776 即 p<0.05）
    return md, t, p

def bootstrap_f1(runA, runB, n_boot=2000, seed=0):
    """样本级配对 bootstrap：同一测试集上两模型 F1 差的置信检验。"""
    ids = sorted(set(runA) & set(runB))
    rnd = random.Random(seed)
    wins = 0
    for _ in range(n_boot):
        samp = [ids[rnd.randrange(len(ids))] for _ in ids]
        fa = prf([runA[i] for i in samp])[3]
        fb = prf([runB[i] for i in samp])[3]
        if fa > fb: wins += 1
    p = 2 * min(wins, n_boot - wins) / n_boot
    return p

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('runs_dir')
    ap.add_argument('--pairs', nargs='*', default=[], help='如 CTMC-Net:MFIR')
    a = ap.parse_args()

    models = defaultdict(dict)   # model -> seed -> run
    for path in glob.glob(os.path.join(a.runs_dir, '*', 'seed*.csv')):
        model = os.path.basename(os.path.dirname(path))
        seed = os.path.basename(path)[4:-4]
        models[model][seed] = load_run(path)
    if not models:
        sys.exit('未找到 runs/<model>/seed<k>.csv，请按脚本头部说明准备数据')

    with open('summary.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['model', 'n_seeds', 'Acc', 'P', 'R', 'F1'])
        for model, runs in sorted(models.items()):
            mets = [prf(list(r.values())) for r in runs.values()]
            cells = []
            for j in range(4):
                m, s = mean_std([x[j] for x in mets])
                cells.append('%.4f±%.4f' % (m, s))
            w.writerow([model, len(runs)] + cells)
            print(model, len(runs), cells)

    with open('pairwise.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['A', 'B', 'F1_A_mean', 'F1_B_mean', 'diff', 't', 'p_t', 'p_bootstrap(seed0)'])
        for pair in a.pairs:
            A, B = pair.split(':')
            seeds = sorted(set(models[A]) & set(models[B]))
            fa = [prf(list(models[A][s].values()))[3] for s in seeds]
            fb = [prf(list(models[B][s].values()))[3] for s in seeds]
            md, t, p = paired_t(fa, fb)
            pboot = bootstrap_f1(models[A][seeds[0]], models[B][seeds[0]])
            w.writerow([A, B, '%.4f' % (sum(fa)/len(fa)), '%.4f' % (sum(fb)/len(fb)),
                        '%.4f' % md, '%.3f' % t, p, pboot])
            print(pair, 'diff=%.4f t=%.3f p=%s bootstrap_p=%s' % (md, t, p, pboot))

if __name__ == '__main__':
    main()
