# -*- coding: utf-8 -*-
"""实验三：藏语案例证据卡数据汇总（对应示意图PPT第24页模板）。

用途：从模型输出与复核记录中抽取 1-2 个真实案例的完整证据链，
生成可直接粘贴进论文/PPT 的案例卡文本（自动做匿名化检查）。

输入：case_input.json，字段（全部来自真实日志，不得手填编造）：
{
  "sample_id": "...",
  "text": "藏文/藏汉原句",
  "anchors": [{"span": "མི་", "type": "否定词"}, ...],        # 预处理日志
  "image_regions": [{"id": "R1", "desc": "地形特征", "score": 0.83}, ...],
  "relation": {"label": "冲突", "score": 0.91},               # 模型图文关系输出
  "prob_fake": 0.87, "prob_calibrated": 0.82,                # 模型与校准输出
  "review": {"conclusion": "旧图新配文", "auditor_id": "A03",
             "record_id": "AUD-2026-0417-012", "time": "2026-04-17T10:32"}
}

输出：case_card.md（案例卡文本）+ 匿名化检查告警。

用法：python exp3_case_card.py case_input.json
"""
import json, re, sys

def check_anonymized(obj):
    s = json.dumps(obj, ensure_ascii=False)
    warns = []
    if re.search(r'1[3-9]\d{9}', s): warns.append('疑似手机号')
    if re.search(r'@[\w一-鿿]{2,}', s): warns.append('疑似@账号名')
    if re.search(r'\d{15,18}[Xx\d]', s): warns.append('疑似证件号')
    if re.search(r'https?://\S*(weibo|douyin|wechat)', s): warns.append('原帖直链（应改为编号）')
    return warns

def main():
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    warns = check_anonymized(d)
    for w in warns:
        print('⚠️ 匿名化告警:', w)
    lines = []
    lines.append('#### 案例 %s：藏语虚假信息证据卡\n' % d['sample_id'])
    lines.append('**① 藏文原文与形态锚点**\n')
    lines.append('> %s\n' % d['text'])
    lines.append('锚点：' + '；'.join('%s（%s）' % (a['span'], a['type']) for a in d['anchors']) + '\n')
    lines.append('**② 配图区域证据**\n')
    for r in d['image_regions']:
        lines.append('- 区域%s：%s（区域证据得分 %.2f）' % (r['id'], r['desc'], r['score']))
    lines.append('\n**③ 模型证据输出**\n')
    lines.append('- 图文关系：%s（路由一致性 %.2f）' % (d['relation']['label'], d['relation']['score']))
    lines.append('- 真实性概率 p=%.2f；温度校准后置信度 %.2f' % (d['prob_fake'], d['prob_calibrated']))
    lines.append('\n**④ 人工复核结论**\n')
    rv = d['review']
    lines.append('- 结论：%s（复核员 %s）' % (rv['conclusion'], rv['auditor_id']))
    lines.append('- 审计记录：%s，%s' % (rv['record_id'], rv['time']))
    lines.append('\n*注：账号、链接与地理信息均已按第3.9节匿名化协议处理。*')
    open('case_card.md', 'w', encoding='utf-8').write('\n'.join(lines))
    print('written case_card.md%s' % ('（存在匿名化告警，处理后方可入稿）' if warns else ''))

if __name__ == '__main__':
    main()
