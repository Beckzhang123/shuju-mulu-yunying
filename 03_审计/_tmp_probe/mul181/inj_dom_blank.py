import csv,io,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from _common import sandbox,run
sbx=sandbox("domblank")
p=os.path.join(sbx,"产物","S0_域级档_跨域.csv")
rows=list(csv.reader(io.StringIO(open(p,encoding='utf-8-sig').read())))
for c in ("所属系统","L2置信度","证据通道","表中文名来源"):
    j=rows[0].index(c); rows[1][j]=""
csv.writer(open(p,'w',encoding='utf-8',newline='')).writerows(rows)
fails,rc=run(sbx)
print(f"RESULT FAIL={len(fails)}| 注入=域级档 row1 四列置空  exit={rc}")
for f in fails[:6]: print("   ",f.strip()[:160])
