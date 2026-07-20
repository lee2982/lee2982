# -*- coding: utf-8 -*-
"""实验二：藏语 token 层诊断 + 语言现象四桶分桶评测。

用途：满足评审P0-2——让实验部分"一看就是藏语/藏汉检测"。
对应论文：表2-4 各层指标实测、3.2.4 指标体系、4.5 分桶实验、示意图PPT第23页模板。

两个子命令：

1) tokens —— 计算词元诊断指标
   输入：语料 CSV（列：sample_id, text），以及一个 HuggingFace tokenizer 名称/路径
   输出：token_diagnostics.csv（逐样本）与汇总打印：
     - 词元繁殖率 fertility = tokens / tsheg-bar 音节数
     - 锚点碎片率 anchor_frag = 被切碎的否定词与格助词占比
     - 跨度保留率 span_keep  = 完整成 token 的音节占比
     - 截断率 trunc_rate     = 超过 max_len 被截断的样本占比
     - 切换边界保持率 switch_keep = 藏汉切换点落在 token 边界上的占比

2) buckets —— 四桶分桶评测（纯藏文/藏汉混合/含否定句/图文错配）
   输入：预测 CSV（列：sample_id, label, pred）+ 元数据 CSV
        （列：sample_id, text, has_image_conflict[0/1，可选]）
   输出：bucket_results.csv（每桶 样本数/Acc/F1），可直接填入 PPT 第23页模板图。

用法示例：
  python exp2_tibetan_diagnostics.py tokens corpus.csv --tokenizer hfl/cino-large-v2 --max-len 128
  python exp2_tibetan_diagnostics.py buckets preds.csv meta.csv
"""
import argparse, csv, re, sys, unicodedata

TIB = re.compile(r'[ༀ-࿿]')
HAN = re.compile(r'[一-鿿]')
TSHEG = '་'
# 常见否定成分与格助词（音节形式，可按语料扩充）
NEG = ['མ', 'མི', 'མིན', 'མེད']
CASE = ['གི', 'ཀྱི', 'གྱི', 'ཡི', 'ལ', 'ནས', 'གིས', 'ཀྱིས', 'གྱིས', 'ཡིས', 'ཏུ', 'དུ', 'ར', 'སུ']

def syllables(text):
    """按 tsheg 切分藏文音节（保留全部文种混排）。"""
    out, cur = [], ''
    for ch in text:
        if ch == TSHEG or ch in '།༎ ':
            if cur: out.append(cur); cur = ''
        else:
            cur += ch
    if cur: out.append(cur)
    return [s for s in out if TIB.search(s)]

def lang_switches(text):
    """藏↔汉切换点的字符位置列表。"""
    pos, prev = [], None
    for i, ch in enumerate(text):
        cur = 'T' if TIB.match(ch) else ('H' if HAN.match(ch) else None)
        if cur and prev and cur != prev: pos.append(i)
        if cur: prev = cur
    return pos

def cmd_tokens(a):
    try:
        from transformers import AutoTokenizer
    except ImportError:
        sys.exit('pip install transformers 后重试')
    tok = AutoTokenizer.from_pretrained(a.tokenizer)
    rows = list(csv.DictReader(open(a.corpus, encoding='utf-8-sig')))
    out = csv.writer(open('token_diagnostics.csv', 'w', newline='', encoding='utf-8-sig'))
    out.writerow(['sample_id', 'n_syll', 'n_tokens', 'fertility',
                  'anchor_total', 'anchor_frag', 'span_keep', 'truncated', 'switch_keep'])
    agg = {'fert': [], 'afrag': [0, 0], 'skeep': [0, 0], 'trunc': 0, 'swk': [0, 0]}
    for r in rows:
        text = unicodedata.normalize('NFC', r['text'])
        sylls = syllables(text)
        enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
        ids, offs = enc['input_ids'], enc['offset_mapping']
        n_tok = len(ids)
        fert = n_tok / max(1, len(sylls))
        truncated = int(n_tok > a.max_len)
        # 跨度保留：音节的字符区间是否恰为若干 token 边界的并（首尾均为边界）
        bounds = set(x for o in offs for x in o)
        keep = 0; pos = 0; frag = 0; anchors = 0
        for s in sylls:
            st = text.find(s, pos); en = st + len(s); pos = en
            ok = st in bounds and en in bounds
            keep += ok
            base = s.rstrip('འིོེུར')  # 去黏着后缀的粗略基形
            if base in NEG or base in CASE or s in NEG or s in CASE:
                anchors += 1
                frag += (not ok)
        switches = lang_switches(text)
        swk = sum(1 for p in switches if p in bounds)
        out.writerow([r['sample_id'], len(sylls), n_tok, '%.3f' % fert, anchors, frag,
                      '%.3f' % (keep / max(1, len(sylls))), truncated,
                      '%.3f' % (swk / max(1, len(switches))) if switches else ''])
        agg['fert'].append(fert)
        agg['afrag'][0] += frag; agg['afrag'][1] += anchors
        agg['skeep'][0] += keep; agg['skeep'][1] += len(sylls)
        agg['trunc'] += truncated
        agg['swk'][0] += swk; agg['swk'][1] += len(switches)
    n = len(rows)
    print('样本数:', n)
    print('词元繁殖率 fertility 均值: %.3f' % (sum(agg['fert']) / max(1, n)))
    print('锚点碎片率: %.3f (%d/%d)' % (agg['afrag'][0] / max(1, agg['afrag'][1]), *agg['afrag']))
    print('跨度保留率: %.3f' % (agg['skeep'][0] / max(1, agg['skeep'][1])))
    print('截断率(max_len=%d): %.3f' % (a.max_len, agg['trunc'] / max(1, n)))
    print('切换边界保持率: %.3f' % (agg['swk'][0] / max(1, agg['swk'][1])))
    print('=> 回填论文表2-4/3.2.4；不同 tokenizer 各跑一次即可对比。')

def bucket_of(text, conflict):
    if conflict: return '图文错配'
    tib = bool(TIB.search(text)); han = bool(HAN.search(text))
    if any(TSHEG + n + TSHEG in text or text.startswith(n + TSHEG) for n in NEG) or \
       any(n + '་' in text for n in NEG):
        return '含否定句'
    if tib and han: return '藏汉混合'
    if tib: return '纯藏文'
    return '其他'

def cmd_buckets(a):
    meta = {r['sample_id']: r for r in csv.DictReader(open(a.meta, encoding='utf-8-sig'))}
    from collections import defaultdict
    b = defaultdict(list)
    for r in csv.DictReader(open(a.preds, encoding='utf-8-sig')):
        m = meta.get(r['sample_id'])
        if not m: continue
        conflict = m.get('has_image_conflict', '0') in ('1', 'true', 'True')
        b[bucket_of(unicodedata.normalize('NFC', m['text']), conflict)].append(
            (int(r['label']), int(r['pred'])))
    out = csv.writer(open('bucket_results.csv', 'w', newline='', encoding='utf-8-sig'))
    out.writerow(['bucket', 'n', 'Acc', 'F1_pos'])
    for name in ['纯藏文', '藏汉混合', '含否定句', '图文错配', '其他']:
        pairs = b.get(name, [])
        if not pairs: continue
        tp = sum(1 for y, p in pairs if y == 1 and p == 1)
        fp = sum(1 for y, p in pairs if y != 1 and p == 1)
        fn = sum(1 for y, p in pairs if y == 1 and p != 1)
        acc = sum(1 for y, p in pairs if y == p) / len(pairs)
        f1 = 2 * tp / max(1e-9, 2 * tp + fp + fn)
        out.writerow([name, len(pairs), '%.4f' % acc, '%.4f' % f1])
        print(name, len(pairs), 'Acc=%.4f F1=%.4f' % (acc, f1))
    print('=> 各模型各跑一次，结果填入 PPT 第23页模板图与论文4.5节；桶样本数写入图注。')

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p1 = sub.add_parser('tokens'); p1.add_argument('corpus')
    p1.add_argument('--tokenizer', required=True); p1.add_argument('--max-len', type=int, default=128)
    p2 = sub.add_parser('buckets'); p2.add_argument('preds'); p2.add_argument('meta')
    a = ap.parse_args()
    (cmd_tokens if a.cmd == 'tokens' else cmd_buckets)(a)
