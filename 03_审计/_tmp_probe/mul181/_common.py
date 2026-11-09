import os,shutil,subprocess
ROOT="/home/knodo/catalog-workspace"; TASK=os.path.join(ROOT,"20261109_第2.2批_跨域挂载")
def sandbox(tag):
    sbx=f"/tmp/mul181inq/{tag}"
    if os.path.exists(sbx): shutil.rmtree(sbx)
    os.makedirs(sbx)
    for d in ("审计","产物"):
        shutil.copytree(os.path.join(TASK,d), os.path.join(sbx,d), ignore=shutil.ignore_patterns('__pycache__'))
    p=os.path.join(sbx,"审计","S0_域级档_断言.py")
    s=open(p,encoding='utf-8').read()
    s=s.replace('OUT = os.path.join(TASK, "产物")',f'OUT = "{sbx}/产物"')
    s=s.replace('RESULT = os.path.join(AUD, "S0_自证件_断言输出.md")',f'RESULT = "{sbx}/自证件.md"')
    open(p,'w',encoding='utf-8').write(s)
    return sbx
def run(sbx):
    r=subprocess.run(["python3",os.path.join(sbx,"审计","S0_域级档_断言.py")],capture_output=True,text=True)
    fails=[l for l in r.stdout.splitlines() if l.strip().startswith("FAIL ")]
    return fails, r.returncode
