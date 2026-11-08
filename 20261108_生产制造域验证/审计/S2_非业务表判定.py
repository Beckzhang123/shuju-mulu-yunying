#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 非业务表判定（生产制造域）：按 SS-01 九条甄别规则做确定性判定，输出排除清单+理由。
判定类别：TECH(技术/日志) / AUTH(权限/角色) / UIPREF(用户偏好/收藏) / DICT(字典/枚举) /
SYSADMIN(系统管理) / WORKFLOW(流程引擎) / AUX(辅助/临时/备份) / BIZ(业务表·保留)
"""
import csv, re, os, sys
REPO='/home/knodo/catalog-workspace'
RULES=[
 ('TECH', r'(日志|在线历史|_log$|history|时间戳表|审计日志)', '技术日志表：记录系统行为，非业务对象'),
 ('UIPREF', r'(收藏|favorite|偏好|preference|在线|last_online|查询条件|search_udata)', '用户偏好/会话状态：系统功能数据，非业务对象'),
 ('AUTH', r'(权限|privilege|角色数据权限|授权|auth|角色资源|role_resource|role_sub_admin|二级管理员)', '权限/授权/角色配置：系统安全机制，非业务对象'),
 ('TECH', r'(sequence|序列号表|序列表)', '序列/自增号管理：技术实现，非业务对象'),
 ('AUX', r'(数据迁移|迁移表|stop_capture)', '迁移/停机表：非业务主体'),
 ('UIPREF', r'(浏览历史|footmark|足迹)', '浏览历史：用户行为记录，非业务对象'),
 ('DICT', r'(报告模板|模板表|seal_info)', '模板定义：格式配置，非业务对象'),
 ('UIPREF', r'(公告|announcement|消息提醒|通知)', '公告/通知：系统通知功能，非业务对象'),
 ('SYSADMIN', r'(用户表|user$|_user$|用户厂区|用户事业部|用户性别)', '系统用户/组织权限：账号体系数据，非业务对象'),
 ('DICT', r'(字典|dict)', '字典/枚举表：值域维护，非业务对象'),
 ('AUX', r'(附件表|_file$|file_info|上传|临时|备份|_bk|_2022|_2023)', '附件/备份/临时表：非业务主体'),
 ('WORKFLOW', r'(消息规则|msg_config|流程引擎|automate_)', '流程引擎/规则配置：系统自动化配置，非业务对象'),
 ('AUX', r'(excel生成|生成原始|_info_2022|_temp)', '工具生成表：辅助数据'),
]
BIZ_TEXT_PAT=re.compile(r'(问题|名称|描述|意见|诉求|内容|标题)')
GENERIC=re.compile(r'^(备注|说明|remark|description|comment)$', re.I)

def judge(cn, en, fields=None):
    c=str(cn or ''); e=str(en or '').lower()
    cat, why = 'BIZ', ''
    for c2, pat, w in RULES:
        if re.search(pat, c) or re.search(pat, e):
            cat, why = c2, w; break
    # R-A19 分层判据覆盖（取代 R-A17 粗判）
    if fields:
        import importlib.util as _iu
        _spec=_iu.spec_from_file_location('r19', f'{REPO}/20261108_生产制造域验证/审计/R_A19_文本判据分层.py')
        _m=_iu.module_from_spec(_spec); _spec.loader.exec_module(_m)
        verdict, layer, detail = _m.judge(cn, en, fields)
        if verdict=='业务表' and cat!='BIZ':
            return 'BIZ', f'R-A19翻判({layer})：标识{detail["标识"]}/长文{detail["长文"]}（原判 {cat}）'
        if verdict=='非业务表' and cat=='BIZ':
            return 'BIZ', ''  # 原本未排除，保持
    return cat, why
def main():
    rows=list(csv.DictReader(open(f'{REPO}/20261108_生产制造域验证/产物/S2_画像预判.csv',encoding='utf-8-sig')))
    out=[]
    fields={}
    for rr in csv.DictReader(open(f'{REPO}/20261108_生产制造域验证/输入/生产制造域_全量输入.csv',encoding='utf-8-sig')):
        fields.setdefault(rr['表名'],[]).append(rr['中文字段名'] if '中文字段名' in rr else (rr['字段中名'] or rr['字段英文名']))
    for r in rows:
        cat, why = judge(r['中文名'], r['表'], fields.get(r['表'],[]))
        r2=dict(r); r2['判定类别']=cat; r2['排除理由']=why
        r2['结论']='排除(非业务)' if cat!='BIZ' else '进入挂载面'
        out.append(r2)
    p=f'{REPO}/20261108_生产制造域验证/产物/S2_非业务表判定.csv'
    with open(p,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    from collections import Counter
    c=Counter(x['判定类别'] for x in out)
    biz=[x for x in out if x['判定类别']=='BIZ']
    print('总表',len(out))
    print('判定:',dict(c))
    print(f'排除 {len(out)-len(biz)} | 进入挂载面 {len(biz)}')
    print('\n=== 进入挂载面的表 ===')
    for x in biz: print(f"  {x['库']:10s} {x['表'][:32]:34s} {str(x['中文名'])[:22]:24s} {x['字段数']:3s} 形态={x['形态']} 预判候选={x['候选L4'] or '-'}")
if __name__=='__main__': main()
