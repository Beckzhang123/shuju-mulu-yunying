import csv,io,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from _common import sandbox,run
sbx=sandbox("pend")
p=os.path.join(sbx,"产物","S0_跨库同名对照_跨域.csv")
rows=list(csv.reader(io.StringIO(open(p,encoding='utf-8-sig').read())))
j=rows[0].index("本批L1/L2建议"); rows[1][j]="信息科技/（待定）参考候选 数据管理"
csv.writer(open(p,'w',encoding='utf-8',newline='')).writerows(rows)
pm=os.path.join(sbx,"产物","S0_域级档_跨域.md")
t=open(pm,encoding='utf-8').read(); open(pm,'w',encoding='utf-8').write(t+"\n（待定·外部注入）\n")
fails,rc=run(sbx)
print(f"RESULT FAIL={len(fails)}| 注入=同名对照+md 各置「待定」1 处  exit={rc}")
for f in fails[:6]: print("   ",f.strip()[:160])
