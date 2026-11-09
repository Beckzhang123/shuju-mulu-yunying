#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-213 完成判据 3/4/5：白名单 fail-open、undeclared 集合身份、原 5 发不回归。
每个场景 = 一份真拷贝快照（cp -al 后断开脚本硬链接）＋ 读校验，跑 --verify-only 取原始行。"""
import os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

REL = '20261109_第2.2批_跨域挂载/审计/S3_执行脚本.py'
CLEAN = sys.argv[1]; WORK = sys.argv[2]
PAT = r'①本L3子树\s*(?:（.*?）\s*)?(?:(\d+)\s*个在册\s*L4|在册\s*L4\s*(\d+)\s*个)'

def redecl(t, n):
    return re.sub(PAT, lambda m: m.group(0).replace(m.group(1) or m.group(2), str(n), 1), t or '')

def droptxt(t):
    return re.sub(PAT, '', t or '')

def set_csv(path, fn):
    import csv
    rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
    hdr = list(rows[0].keys())
    rows = fn(rows)
    if os.path.exists(path):
        os.unlink(path)          # 断开 cp -al 的硬链接，禁写穿母本快照
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=hdr); w.writeheader(); w.writerows(rows)

def clone(name):
    d = os.path.join(WORK, name)
    if os.path.exists(d): shutil.rmtree(d)
    subprocess.run(['cp', '-a', CLEAN, d], check=True)   # 真拷贝：注入会改 CSV，硬链接会写穿母本
    p = os.path.join(d, REL)
    src = open(p, encoding='utf-8').read(); os.unlink(p)
    open(p, 'w', encoding='utf-8').write(src)
    return d

def patch_script(d, old, new, tag):
    p = os.path.join(d, REL); s = open(p, encoding='utf-8').read()
    assert old in s, 'PATCH-ANCHOR-MISSING: ' + tag
    open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))

# ---------- 场景 ----------
def s_fake_whitelist(d):
    """判据 3：伪造白名单 ('data_batch_relation',999,2) ＋ S5#1 声明改 999。
    旧版：静默转绿。新版：登记表不产生放行效力 → A22 双红（声明不符 ＋ 登记表≠差异集）。"""
    p = os.path.join(d, '20261109_第2.2批_跨域挂载/产物/S3_转S5终裁清单.csv')
    set_csv(p, lambda rows: [dict(r, 全部证据留痕=redecl(r['全部证据留痕'], 999)) if r['序号'] == '1' else r
                             for r in rows])
    patch_script(d, "_SUBTREE_KNOWN_DRIFT = (",
                 "_SUBTREE_KNOWN_DRIFT = (\n    dict(table='data_batch_relation', name_dedup=999, path_aware=2,\n"
                 "         cause='伪造注入', registered='伪造注入'),", 'fake-whitelist')

def s_set_identity(d):
    """判据 4：FAIL-3 集合身份注入 —— S5#1 去声明 ＋ S5#27 补上**正确**声明 116。
    数量仍 5（29/30/32/33 + 新去掉的 1），旧版放行；新版集合身份不符 → 红。"""
    p = os.path.join(d, '20261109_第2.2批_跨域挂载/产物/S3_转S5终裁清单.csv')
    def f(rows):
        for r in rows:
            if r['序号'] == '1': r['全部证据留痕'] = droptxt(r['全部证据留痕'])
            elif r['序号'] == '27':
                r['全部证据留痕'] = '①本L3子树（信息科技/数据管理/组织架构）在册 L4 116 个；' + r['全部证据留痕']
        return rows
    set_csv(p, f)

def s_registry_gone(d):
    """判据 3 补充：删掉整条真登记（但不是伪造成 999）→ 登记表 ≠ 数据差异集 → 红。"""
    patch_script(d, "_SUBTREE_KNOWN_DRIFT = (", "_SUBTREE_KNOWN_DRIFT = ()\n_UNUSED = (", 'registry-gone')

def s_a22_s5_999(d):
    """判据 5·原发 1：A22-S5 声明 999。"""
    p = os.path.join(d, '20261109_第2.2批_跨域挂载/产物/S3_转S5终裁清单.csv')
    set_csv(p, lambda rows: [dict(r, 全部证据留痕=redecl(r['全部证据留痕'], 999)) if r['序号'] == '1' else r
                             for r in rows])

def s_a22_t5_7(d):
    """判据 5·原发 2：A22-T5 子树 7（改 8 号 T5 行的 0 → 7）。"""
    p = os.path.join(d, '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv')
    set_csv(p, lambda rows: [dict(r, 证据指针=redecl(r['证据指针'], 7))
                             if r['序号'] == '8' and r['通道'] == 'T5新建L4候选' else r for r in rows])

def s_a15_del(d):
    """判据 5·原发 3：A15 删 S5 清单一行。"""
    p = os.path.join(d, '20261109_第2.2批_跨域挂载/产物/S3_转S5终裁清单.csv')
    set_csv(p, lambda rows: rows[:-1])

def s_a6_pair(d):
    """判据 5·原发 4：A6 配套错配（8 号 T5 行候选类型 → 在册L4）。"""
    p = os.path.join(d, '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv')
    set_csv(p, lambda rows: [dict(r, 候选类型='在册L4') if r['序号'] == '8' else r for r in rows])

def s_a7_banned(d):
    """判据 5·原发 5：A7 清单禁词（S5#1 全部证据留痕写「暂缓」）。"""
    p = os.path.join(d, '20261109_第2.2批_跨域挂载/产物/S3_转S5终裁清单.csv')
    set_csv(p, lambda rows: [dict(r, 全部证据留痕='暂缓') if r['序号'] == '1' else r for r in rows])

SCEN = [('判据3-伪造白名单999', s_fake_whitelist, 'A22'),
        ('判据3b-删真登记', s_registry_gone, 'A22'),
        ('判据4-集合身份换行', s_set_identity, 'A22'),
        ('判据5-1 A22-S5 999', s_a22_s5_999, 'A22'),
        ('判据5-2 A22-T5 子树7', s_a22_t5_7, 'A22'),
        ('判据5-3 A15 删清单行', s_a15_del, 'A15'),
        ('判据5-4 A6 配套错配', s_a6_pair, 'A6'),
        ('判据5-5 A7 清单禁词', s_a7_banned, 'A7')]

def run(item):
    name, fn, want = item
    d = clone(name)
    try:
        fn(d)
    except AssertionError as e:
        return name, want, None, ['PATCH-ERROR: ' + str(e)]
    r = subprocess.run([sys.executable, os.path.join(d, REL), '--verify-only'], cwd=d,
                       capture_output=True, text=True, timeout=600)
    out = (r.stdout + r.stderr).strip().splitlines()
    fails = [l for l in out if l.startswith('  FAIL') or l.startswith('FAIL ')]
    ok = any(re.search(r'FAIL %s\b' % re.escape(want), l) for l in fails)
    return name, want, (r.returncode, ok), fails

if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True)
    bad = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for name, want, rc, fails in ex.map(run, SCEN):
            verdict = 'n/a'
            if rc:
                verdict = 'RED' if (rc[0] == 1 and rc[1]) else '!! 未按预期转红 !!'
                if verdict != 'RED': bad.append(name)
            print('\n=== %s（期望 %s FAIL）=== %s' % (name, want, verdict))
            for l in fails: print('  ' + l.strip())
    print('\n=== 汇总：%d/%d 场景按预期转红%s ===' % (len(SCEN) - len(bad), len(SCEN),
                                              '；未达：' + '、'.join(bad) if bad else ''))
    sys.exit(0 if not bad else 1)
