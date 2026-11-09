import csv,io,os,sys,subprocess,shutil
sys.path.insert(0,os.path.dirname(__file__))
from _common import sandbox,TASK
sbx=sandbox("crash")
# 使用生产路径结构：RESULT 落在 审计/ 下（复刻生产行为）
p=os.path.join(sbx,"审计","S0_域级档_断言.py")
s=open(p,encoding='utf-8').read()
s=s.replace(f'RESULT = "{sbx}/自证件.md"',f'RESULT = "{sbx}/审计/S0_自证件_断言输出.md"')
open(p,'w',encoding='utf-8').write(s)
res=os.path.join(sbx,"审计","S0_自证件_断言输出.md")
# 先跑一遍得到真 PASS 件
subprocess.run(["python3",p],capture_output=True)
first=open(res,encoding='utf-8').read() if os.path.exists(res) else ""
print("首跑自证件存在=",bool(first),"| 含 PASS 59=", "通过 **59**" in first)
# 制造崩溃条件：删除 md（A59 会 FileNotFoundError）
os.remove(os.path.join(sbx,"产物","S0_域级档_跨域.md"))
r=subprocess.run(["python3",p],capture_output=True,text=True)
print("二跑 exit=",r.returncode,"| 末行=",(r.stderr.strip().splitlines() or [''])[-1][:90])
still=os.path.exists(res)
txt=open(res,encoding='utf-8').read() if still else ""
print("崩溃后自证件仍在=",still,"| 仍写「通过 59」=", "通过 **59**" in txt)
print("RESULT", "CRASH_LEAVES_STALE_PASS" if (r.returncode!=0 and still and "通过 **59**" in txt) else "clean")
