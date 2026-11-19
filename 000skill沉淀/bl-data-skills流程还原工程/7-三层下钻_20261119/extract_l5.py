#!/usr/bin/env python3
# extract_l5.py — 从 bl-data-skills SKILL.md 提取 L5 工序明细（Step块→子步骤），映射到要素卡活动
# 输出 l5_map.json: {卡片code: {活动id: {"label":…, "steps":[…], "skill":…}}}
import json, glob, re, pathlib

ROOT = pathlib.Path('/workspace/000skill沉淀/bl-data-skills流程还原工程')
SKILLS = pathlib.Path('/workspace/000skill沉淀/bl-data-skills/skills')
EXTRACT = ROOT / '0-素材抽取'

# ---- 1) 卡片血统：_readme 优先，P/S 从 E/F 抽取档按流程标题反查 ----
def lineage_from_readme(rd):
    return re.findall(r'bdc-[a-z0-9-]+', rd or '')

def lineage_from_extract(extract_file, card_name):
    """按 流程标题 与卡片名的词重叠度匹配技能。"""
    text = extract_file.read_text(encoding='utf-8')
    cur = None; best = []
    for line in text.splitlines():
        m = re.match(r'### (bdc-[a-z0-9-]+)', line)
        if m: cur = m.group(1); continue
        m = re.match(r'- 流程 \d+: (.+)$', line)
        if m and cur:
            title = m.group(1)
            tn = set(re.findall(r'[一-鿿A-Za-z]{2,}', title))
            cn = set(re.findall(r'[一-鿿A-Za-z]{2,}', card_name))
            ov = len(tn & cn)
            if ov >= 2: best.append((ov, cur, title))
    best.sort(reverse=True)
    return [b[1] for b in best[:2]]  # 最多两个源

# ---- 2) SKILL.md Step 块解析 ----
def parse_step_blocks(skill):
    hits = list(SKILLS.glob(f'*/{skill}/SKILL.md'))
    if not hits: return []
    f = hits[0]
    text = f.read_text(encoding='utf-8')
    blocks = []
    for fence in re.findall(r'```[a-zA-Z]*\n(.*?)```', text, re.S):
        if '【Step' not in fence: continue
        cur = None
        for ln in fence.splitlines():
            m = re.search(r'【Step\s*([0-9]+(?:\s*[-–~]\s*[0-9]+)?)】\s*(.+)', ln)
            if m and ('►' in ln or '├' in ln or '└' in ln):
                if cur: blocks.append(cur)
                spec = re.sub(r'\s', '', m.group(1))
                nums = set()
                a, _, b = spec.partition('-')
                if b.isdigit(): nums |= set(range(int(a), int(b) + 1))
                elif a.isdigit(): nums.add(int(a))
                cur = {'spec': spec, 'nums': nums, 'title': m.group(2).strip(), 'steps': []}
            elif cur and re.match(r'\s*[├└│].*[─-]\s*\S', ln) and '【Step' not in ln:
                step = re.sub(r'\s*[├└│]+\s*[─►]*\s*', '', ln).strip()
                step = re.sub(r'^[├└─►\s]+', '', step)
                if step and not step.startswith('│'): cur['steps'].append(step)
        if cur: blocks.append(cur)
    return blocks

def harvest_sections(skill):
    """收割技能所有##段的编号/项目符号步骤行 → [{title, steps}]。"""
    hits = list(SKILLS.glob(f'*/{skill}/[Ss][Kk][Ii][Ll][Ll].[Mm][Dd]'))
    if not hits: return []
    secs, cur = [], None
    for ln in hits[0].read_text(encoding='utf-8').splitlines():
        m = re.match(r'^#{2,3}\s+(.{4,40})\s*$', ln)
        if m:
            if cur and cur['steps']: secs.append(cur)
            cur = {'title': m.group(1).strip(), 'steps': []}
            continue
        if cur is not None:
            s = re.match(r'^\s*(?:\d+[.、)])\s+(.{5,60})', ln) or re.match(r'^\s*[-*]\s+(.{5,60})', ln)
            if s:
                txt = re.sub(r'\*\*|`', '', s.group(1)).strip()
                if txt and not txt.startswith('详细规则见') and not txt.startswith('http'):
                    cur['steps'].append(txt)
    if cur and cur['steps']: secs.append(cur)
    return secs

def sec_overlap(title, name):
    tn = set(re.findall(r'[一-鿿A-Za-z]{2,}', title))
    cn = set(re.findall(r'[一-鿿A-Za-z]{2,}', name))
    return len(tn & cn)

def decompose_activity(full):
    """统一L5分解：活动全文细节段按 →/①/；/序号 切成有序子步骤（数据源自技能原文的抽取转写）。"""
    body = full
    for sep in ['：', ':', '（', '(']:
        i = body.find(sep)
        if i >= 4:
            body = body[i + 1:]
            break
    body = body.rstrip('）)').strip()
    parts = re.split(r'[→➤]|①|②|③|④|⑤|⑥|⑦|⑧|[；;]|(?:\d+[\.、)])+', body)
    steps = []
    for x in parts:
        x = x.strip(' ，,、')
        if len(x) >= 5 and x not in steps:
            steps.append(x)
    return steps

def spec_overlap(nums, spec_str):
    a, _, b = spec_str.strip().partition('-')
    try:
        if b.strip().isdigit(): return bool(nums & set(range(int(a), int(b.strip()) + 1)))
        if a.strip().isdigit(): return int(a.strip()) in nums
    except ValueError: pass
    return False

# ---- 3) 主流程 ----
out = {}
stats = []
for cf in sorted((ROOT / '1-要素卡').glob('*.json')):
    card = json.load(open(cf))
    code, name = card['code'], card['name']
    skills = lineage_from_readme(card.get('_readme', ''))
    if not skills:
        ef = {'P': 'E-平台运维域.md', 'S': 'F-数据服务与知识域.md'}.get(code[0])
        if ef: skills = lineage_from_extract(EXTRACT / ef, name)
    blocks = []
    for s in skills: blocks += parse_step_blocks(s)
    secs = []
    for s in skills: secs += harvest_sections(s)
    amap = {}
    for act in card['activities']:
        full = act.get('name', '')
        m = re.search(r'Step\s*([0-9]+(?:\s*[-–~]\s*[0-9]+)?)', full)
        nums = set()
        if m:
            a, _, b = re.sub(r'\s', '', m.group(1)).partition('-')
            if b.isdigit(): nums |= set(range(int(a), int(b) + 1))
            elif a.isdigit(): nums.add(int(a))
        steps = decompose_activity(full)
        hit = [b for b in blocks if (nums and b['nums'] & nums) or (b['title'][:6] in full)]
        for h in hit:
            for s in h['steps']:
                if s not in steps: steps.append(s)
        if len(steps) < 2 and secs:
            # 段落收割兜底：标题词重叠最高的段落步骤
            short = full.split('：')[0].split('（')[0]
            best = max(secs, key=lambda sc: sec_overlap(sc['title'], short)) if secs else None
            if best and sec_overlap(best['title'], short) >= 1 and len(best['steps']) >= 2:
                steps = best['steps'][:8]
                hit = []
        if len(steps) >= 2:
            amap[act['id']] = {'label': hit[0]['title'] if hit else (full.split('：')[0].split('（')[0][:14]),
                               'steps': steps[:10], 'skill': skills[0] if skills else '?'}
    out[code] = amap
    stats.append((code, len(card['activities']), len(amap), sum(len(v['steps']) for v in amap.values())))

(ROOT / '7-三层下钻_20261119').mkdir(exist_ok=True)
(ROOT / '7-三层下钻_20261119' / 'l5_map.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(f"{'码':<5}{'活动':>4}{'有L5':>5}{'L5步数':>6}")
for s in stats: print(f'{s[0]:<5}{s[1]:>4}{s[2]:>5}{s[3]:>6}')
print(f'合计: 活动{sum(s[1] for s in stats)} | 有L5活动{sum(s[2] for s in stats)} | L5步骤{sum(s[3] for s in stats)}')
