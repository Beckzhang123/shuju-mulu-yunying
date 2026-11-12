# plan.md — 要素自由编排指挥台 施工计划

> Stage 3 工件 ｜ 依据 spec.md ｜ 陌生人可照做版

## Files that change

```
097人机协同平台/要素编排指挥台/
├── intent.md / spec.md / plan.md / CLAUDE.md      # 工件链（已建/在建）
├── data/elements.json        # FR1 要素注册表（十类快照）
├── server.py                 # 后端：静态托管+API(chat/validate/simulate/manifest/publish)+状态机
├── app/index.html            # 前端：三栏（对话/动画画布/验证沙盘发布）
├── tests/test_core.py        # 核心逻辑单测（不依赖HTTP）
├── scripts/smoke.sh          # 端到端冒烟：起服→curl各API→截图
└── ledger/                   # 派发单与发布台账落盘
```

## Order of work

1. `data/elements.json`（要素注册表——一切的数据基座）
2. `server.py` 核心：状态机（编排状态={task,stations,binding,redlines,params}）+ 指令解析器 + 验证门 V1-V8 + 沙盘引擎 + 派发单生成 + multica 命令构造（DRY_RUN）
3. `tests/test_core.py`：解析 12 用例 / 门 10 用例 / 沙盘 6 用例 / 派发单 3 用例 / 发布构造 2 用例 —— **先写测试再写前端**
4. `app/index.html`：三栏布局→资源装配动画→流程流水线动画→验证环→沙盘时间线→发布流
5. CLAUDE.md（项目手册：跑法/健康样例/红线）
6. 冒烟：boot→API 全打→headless 截图→目检

## Proof（怎么算建成）

- `python3 tests/test_core.py` 全绿（33 例）
- `bash scripts/smoke.sh`：server 起、`/api/state` 返回注册表计数 15/9/18/12/6/23/10、聊天指令全链、验证门从红到绿可演示、DRY 发布产出 stage 链命令、截图非空白
- 负路径：同源双签被 V5 拦截、未确认红线发布被拒

## Risks（最险步骤与对策）

| 风险 | 对策 |
|---|---|
| 前端动画量大失控 | 动画只用 CSS transition+SVG stroke-dashoffset，禁 JS 动画库；两视图各 ≤120 行 JS |
| multica 命令构造错 | 全部走 DRY_RUN 先行输出人类可读命令；真实调用只在一个函数里，易审 |
| 对话解析覆盖不足 | 指令同义词表+模糊提示；`帮助`全量列指令；测试固定 12 代表用例 |
| 状态被并发改乱 | 单线程 http.server + 全局锁；v1 单用户假设写进 CLAUDE.md |
| 要素数据失真 | elements.json 字段逐条对齐《十道工序全要素解剖清单》§1-§9，写入时逐类计数核对 |

## 被放弃的选项

- ~~FastAPI+Vue+WebSocket~~：违背离线零依赖约束，收益仅工程优雅
- ~~直接调网关 LLM 做自由对话~~：密钥/网络依赖+不可测；确定性解析器可枚举可回归，LLM 留增强位
- ~~把验证门做成 Multica 平台内 skill~~：那服务的是 15 席而非"人编排时的指挥台"，场景错位（指挥台是编排期工具，skill 是执行期工具）
