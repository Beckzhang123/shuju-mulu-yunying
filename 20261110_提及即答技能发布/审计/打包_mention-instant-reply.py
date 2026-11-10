#!/usr/bin/env python3
"""从仓库底稿重建 mention-instant-reply.zip（2026-11-10，catalog-lead）
断言：包内文件集 == 仓库底稿文件集，且逐件字节相等；顶层目录保留（skill import 识别要求）。
"""
import zipfile, os, hashlib, sys, shutil

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(REPO, '05_技能底稿', 'skills', 'mention-instant-reply')
OUT = os.path.join(os.path.dirname(__file__), '..', '产物', 'mention-instant-reply.zip')

def files(root):
    out = {}
    for dp, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, os.path.dirname(root))] = p
    return out

src = files(SRC)
assert src, f'源目录为空或不存在：{SRC}（禁止产出空包）'
assert os.path.isfile(os.path.join(SRC,'SKILL.md')), '缺少 SKILL.md'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for arc in sorted(src):
        z.write(src[arc], arc)

# 断言：回读逐件比对
with zipfile.ZipFile(OUT) as z:
    got = {n: z.read(n) for n in z.namelist()}
assert set(got) == set(src), f'文件集不符 {set(got)} != {set(src)}'
for n, p in src.items():
    assert got[n] == open(p, 'rb').read(), f'字节不等 {n}'
    print(f'  OK {n} {len(got[n])}B md5={hashlib.md5(got[n]).hexdigest()[:12]}')
print(f'built {OUT} {os.path.getsize(OUT)}B md5={hashlib.md5(open(OUT,"rb").read()).hexdigest()}')
