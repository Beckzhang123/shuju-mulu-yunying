import csv,io,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from _common import sandbox,run
sbx=sandbox("l1l2")
p=os.path.join(sbx,"产物","S0_L1L2建议_跨域.csv")
rows=list(csv.reader(io.StringIO(open(p,encoding='utf-8-sig').read())))
i=rows[0].index("建议L2"); rows[1][i]=""
csv.writer(open(p,'w',encoding='utf-8',newline='')).writerows(rows)
fails,rc=run(sbx)
print(f"RESULT FAIL={len(fails)}| 注入=唯一出口件 建议L2 置空串 1 行  exit={rc}")
for f in fails[:6]: print("   ",f.strip()[:160])
