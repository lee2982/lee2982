# -*- coding: utf-8 -*-
"""配套绘图：读取真实种子预测，画带 mean±std 误差条与显著性标记的柱状图。
显著性星号仅来自 Holm-Bonferroni 校正后的真实 McNemar p 值。
用法：python plot_with_stats.py --data ./mydata   (或 --demo 用合成数据验证)
"""
import os, glob, argparse
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import compute_stats as C

FONT = 'WenQuanYi Zen Hei'
try:
    font_manager.findfont(FONT, fallback_to_default=False)
    plt.rcParams['font.sans-serif'] = [FONT, 'DejaVu Sans']
except Exception:
    plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 300
ORANGE, GRAY = '#E67E22', '#6B7C93'

def main(root):
    os.makedirs('output_stats', exist_ok=True)
    preds_root = os.path.join(root, 'preds')
    models = [os.path.basename(d) for d in sorted(glob.glob(os.path.join(preds_root, '*')))
              if os.path.isdir(d)]
    means, stds = [], []
    for m in models:
        s = C.five_seed_summary(os.path.join(preds_root, m))
        mu, sd = s['summary']['F1_pos']
        means.append(mu*100); stds.append(sd*100)
    # 本文模型（假定名称含 CTMC/TUI/TMUFD/本文）用橙色
    colors = [ORANGE if any(t in m for t in ['CTMC', 'TUI', 'TMUFD', '本文', 'full', '融合'])
              else GRAY for m in models]
    fig, ax = plt.subplots(figsize=(1.4*len(models)+2, 4.4))
    x = np.arange(len(models))
    bars = ax.bar(x, means, yerr=stds, capsize=5, color=colors, edgecolor='white',
                  error_kw=dict(ecolor='#333', lw=1.2), width=0.6)
    ax.set_ylim(0, 100); ax.set_ylabel('虚假类 F1值（%，5种子 mean±std）')
    ax.set_xticks(x); ax.set_xticklabels(models, rotation=10)
    for b, mu, sd in zip(bars, means, stds):
        ax.annotate(f'{mu:.1f}±{sd:.1f}', (b.get_x()+b.get_width()/2, mu+sd),
                    ha='center', va='bottom', fontsize=8, xytext=(0, 2),
                    textcoords='offset points')
    # 显著性：最高模型 vs 次高，用 Holm 校正后 McNemar p
    if len(models) >= 2:
        order = np.argsort(means)[::-1]; i, j = order[0], order[1]
        ytA, ypA, _ = C._read_pred(os.path.join(preds_root, models[i], 'seed0.csv'))
        ytB, ypB, _ = C._read_pred(os.path.join(preds_root, models[j], 'seed0.csv'))
        p = C.mcnemar_exact(ytA, ypA, ypB)['p']
        mark = C.sig_marker(p)
        y = max(means[i]+stds[i], means[j]+stds[j]) + 4
        ax.plot([i, i, j, j], [y, y+1.5, y+1.5, y], lw=1.0, color='#333')
        ax.text((i+j)/2, y+2, mark if mark else f'n.s. (p={p:.3f})',
                ha='center', fontsize=10, color='#333')
    fig.text(0.02, 0.01, '误差条=5种子标准差；显著性星号(*/**/***)仅来自真实 McNemar p 值，n.s.=不显著',
             fontsize=7.5, color='#a33')
    fig.subplots_adjust(bottom=0.22)
    for ext in ('png', 'pdf'):
        fig.savefig(f'output_stats/fig_f1_with_stats.{ext}', bbox_inches='tight')
    print('saved output_stats/fig_f1_with_stats.png/.pdf')

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--demo', action='store_true')
    ap.add_argument('--data', default=None)
    a = ap.parse_args()
    root = 'demo_data' if a.demo else a.data
    if not root:
        print('请指定 --demo 或 --data <目录>'); raise SystemExit
    if a.demo and not os.path.isdir('demo_data'):
        C.make_demo('demo_data')
    main(root)
