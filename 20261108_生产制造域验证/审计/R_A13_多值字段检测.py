#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-A13 多值字段检测（可脚本化）：含分隔符且平均分割数≥2 → 需规范化拆行。"""
import re, sys
SEP=re.compile(r'[,;|，；、]')
def is_multivalue(samples, min_parts=2):
    parts=[]
    for s in samples:
        if s is None: continue
        t=str(s).strip()
        if not t: continue
        n=len([x for x in SEP.split(t) if x.strip()])
        if n>=2: parts.append(n)
    if not parts: return False, 0
    avg=sum(parts)/len(parts)
    return avg>=min_parts, avg
if __name__=='__main__':
    demo=['adidas,阿迪,adi','nike,耐克','adidas']
    ok,avg=is_multivalue(demo)
    print(f'样本={demo} → 多值={ok} 平均分割={avg:.1f}')
