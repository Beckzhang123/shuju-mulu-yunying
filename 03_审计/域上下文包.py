#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""域上下文包（成本优化 4.5）：同域多批共享 S0 域级档/语境词表/目录索引快照，批间不重建。
用法:
  python3 域上下文包.py build <域>        # 建包：汇总已有 S0 产物 + 614 目录快照 + 词根词典 → 包+版本号
  python3 域上下文包.py verify <域>       # 校验包版本与源文件一致（不一致=须重建）
  python3 域上下文包.py show <域>         # 显示包摘要（供派发单引用）
"""
import sys, json, os, hashlib, glob, datetime
REPO='/home/knodo/catalog-workspace'
PKG_DIR=os.path.join(REPO,'04_知识','域上下文包')
SOURCES=[
 ('614权威源', '04_知识/平台四目录/业务对象20261105.xlsx'),
 ('业务目录', '04_知识/平台四目录/业务目录.xlsx'),
 ('命名治理规则', '05_技能底稿/命名治理规则.md'),
 ('通用执行纪律', '05_技能底稿/通用执行纪律.md'),
]
def sha(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20), b''): h.update(b)
    return h.hexdigest()[:12]
def build(domain):
    os.makedirs(PKG_DIR, exist_ok=True)
    files=[]
    for name,rel in SOURCES:
        p=os.path.join(REPO,rel)
        if os.path.exists(p): files.append({'名':name,'路径':rel,'md5':sha(p),'字节':os.path.getsize(p)})
    # 域级档（S0 产物）自动发现
    for pat in (f'{domain}*/产物/**/S0_*', f'{domain}*/产物/**/*域级档*'):
        for p in glob.glob(os.path.join(REPO,pat), recursive=True):
            files.append({'名':'域级档','路径':os.path.relpath(p,REPO),'md5':sha(p),'字节':os.path.getsize(p)})
    ver=hashlib.md5(json.dumps([f['md5'] for f in files],sort_keys=True).encode()).hexdigest()[:10]
    pkg={'域':domain,'版本':ver,'生成时间':datetime.datetime.now().isoformat(timespec='seconds'),'源文件':files}
    p=os.path.join(PKG_DIR,f'{domain}.json')
    json.dump(pkg, open(p,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'包已建: {p} | 版本 {ver} | 源 {len(files)} 件')
def verify(domain):
    p=os.path.join(PKG_DIR,f'{domain}.json')
    if not os.path.exists(p): sys.exit('包不存在，先 build')
    pkg=json.load(open(p,encoding='utf-8'))
    drift=[]
    for f in pkg['源文件']:
        fp=os.path.join(REPO,f['路径'])
        if not os.path.exists(fp) or sha(fp)!=f['md5']: drift.append(f['路径'])
    print(f'包版本 {pkg["版本"]} | 漂移 {len(drift)} 件')
    for d in drift: print('  ✗', d)
    sys.exit(1 if drift else 0)
def show(domain):
    p=os.path.join(PKG_DIR,f'{domain}.json')
    if not os.path.exists(p): sys.exit('包不存在')
    pkg=json.load(open(p,encoding='utf-8'))
    print(f'域: {pkg["域"]} | 版本: {pkg["版本"]} | 生成: {pkg["生成时间"]} | 源文件: {len(pkg["源文件"])} 件')
if __name__=='__main__':
    if len(sys.argv)<3: sys.exit(__doc__)
    {'build':build,'verify':verify,'show':show}[sys.argv[1]](sys.argv[2])
