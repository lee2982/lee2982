# -*- coding: utf-8 -*-
"""TSMMD_v3 数据准备：去重 + 防泄漏事件级70/15/15划分 + 图像清单。不伪造任何数据。
用法：python prepare_data.py <TSMMD_Dataset_v3.xlsx>"""
import sys, pandas as pd, numpy as np
path=sys.argv[1] if len(sys.argv)>1 else "TSMMD_Dataset_v3.xlsx"
filt=pd.read_excel(path,'Filtered Posts (5832)')
filt['text_norm']=filt['text_content'].astype(str).str.strip()
uniq=filt.drop_duplicates('text_norm')
print(f"唯一文本 {len(uniq)}/{len(filt)}")
# 标签冲突
conf=filt.groupby('text_norm')['label'].nunique().gt(1).sum()
print(f"标签冲突文本组: {conf}")
# 防泄漏分层划分（同文本整组同split，按post数逼近70/15/15）
g=filt.groupby('text_norm').agg(n=('post_id','size'),label=('label',lambda s:int(s.mode().iloc[0]))).reset_index()
assign={}
for lab in [0,1]:
    sub=g[g.label==lab].sample(frac=1,random_state=lab).reset_index(drop=True)
    tot=sub.n.sum(); tgt={'train':.70*tot,'val':.15*tot,'test':.15*tot}; cum={k:0 for k in tgt}
    for _,row in sub.iterrows():
        s=min(tgt,key=lambda k:cum[k]-tgt[k]); assign[row.text_norm]=s; cum[s]+=row.n
filt['split']=filt['text_norm'].map(assign)
filt[['post_id','split','label']].to_csv('event_level_split_index.csv',index=False)
uniq[['post_id','user_id','text_content','label','misinformation_type','platform','language_mix_ratio']]\
    .to_csv('deduplicated_unique_posts_696.csv',index=False)
img=filt[['post_id','image_url','label']].copy()
img['image_file_needed']=img['image_url'].astype(str).str.split('/').str[-1]
img['status']='缺失(须作者提供真实图像)'
img.to_csv('required_images_manifest.csv',index=False)
leak=filt.groupby('text_norm')['split'].nunique().gt(1).sum()
print("泄漏组(应为0):",leak)
print(filt.groupby('split')['label'].agg(['size',lambda x:int((x==1).sum())]))
