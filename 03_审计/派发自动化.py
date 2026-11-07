#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""派发自动化（改进1）：站终态 PASS 后生成下一站派发单草稿（六问契约+基线+规则版本自动填充）。用法：python3 派发自动化.py <域> <批号> <已完成站> <上站commit>"""
import subprocess, sys
DOM,BATCH,STAGE,COMMIT=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
NEXT={'S0':('S1-2','meta-completer+table-profiler','S0 域级档产物'),'S1-2':('S3/S4','object-matcher','S2 画像产物'),'S3/S4':('S5','logic-modeler','S4 L3 匹配件'),'S5':('S6','object-matcher+logic-modeler','S5 审校件'),'S6':('S7','mount-matcher','S6 结构定稿'),'S7':('S8-S9','template-formatter','S7 挂载件+拍板批复')}
if STAGE not in NEXT: sys.exit(f'终站 {STAGE} 无下一站')
nxt,seat,inp=NEXT[STAGE]
rule=subprocess.run(['git','-C','/home/knodo/catalog-workspace','log','-1','--format=%h','--','05_技能底稿/命名治理规则.md'],capture_output=True,text=True).stdout.strip()
print(f'''【派发自动化·{DOM}-{BATCH}】下一站 {nxt} → {seat}
①目标：{nxt} 站产物（按 V3.2 契约）
②依据：输入基线={inp} @{COMMIT}；规则版本=K16@{rule}
③白名单：任务夹 {DOM} 对应批目录
④产物契约：{nxt} 站标准产物+自证件（机械面全绿）
⑤验收断言：站级断言全绿+意图复述门（开工首动作复述目标，R-U3）
⑥上报：完成后评论 @catalog-lead（markdown 链接）
（自动生成草稿，队长审后发出；连续 2 次异常回人工派发）''')
