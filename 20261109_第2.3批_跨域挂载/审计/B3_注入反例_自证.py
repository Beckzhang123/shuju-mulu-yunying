import sys, re
sys.path.insert(0,'03_审计')
import importlib.util
spec=importlib.util.spec_from_file_location('s9','03_审计/S9_两模板结构断言.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class R:
    def __init__(self): self.rows=[]
    def add(self,*a,**k): self.rows.append(a)
class B:
    def __init__(self,rows): self.rows=rows

def run(rows,label):
    r=R(); m.assert_example_rows(r,B(rows),label)
    a=r.rows[-1]; print(f'{label:28s} -> {a[3]:6s} {a[4]}')

# 真业务表名（应 PASS）
run([{'__row__':2,'物理表名':'btc_test_item','L5英文名/字段名':'test_item_no'}],'真实表名 btc_test_item')
run([{'__row__':3,'L3业务对象名称':'检测项目信息'}],'真实 L3 名')
# 注入反例（应 FAIL）
run([{'__row__':4,'L3业务对象名称':'示例'}],'注入 L3=示例')
run([{'__row__':5,'物理表名':'demo_table'}],'注入 物理表名=demo_table')
run([{'__row__':6,'L4逻辑实体名称':'样例'}],'注入 L4=样例')
run([{'__row__':7,'L5英文名/字段名':'test'}],'注入 字段英文名=test')

print('--- 补充注入 ---')
run([{'__row__':8,'表中文名称':'示例表'}],'注入 表中文名=示例表')
run([{'__row__':9,'L3业务对象定义':'示例'}],'注入 定义列=示例(非名称列·应PASS)')
run([{'__row__':10,'变更原因说明':'物理表 demo_table 属于检测'}],'注入 原因列含demo(应PASS)')
run([{'__row__':11,'L3业务对象名称':'检测项目信息'}],'正常中文名(应PASS)')
