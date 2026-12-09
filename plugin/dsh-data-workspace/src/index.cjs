'use strict';

/**
 * 数据工作台 · 客户端插件入口
 *
 * 五个侧边栏面板，全部按宿主的「自动化任务」版式重做：
 *   资源库 / 任务库 / 助理库 / 工作台 / 自动化任务
 *
 * 「自动化任务」面板把两类自动化任务并到一个列表：
 *   - 宿主定时任务：走 ctx.remote.schedule（Host 侧真实定时器），需要 remote 权限
 *   - 工作台已发布成品：本地存储里的编排快照
 */
const React = require('react');
const {
  ResourcesIcon,
  ChainsIcon,
  AssistantsIcon,
  WorkshopIcon,
  AutomationIcon,
} = require('./ui/icons.cjs');
const { bind } = require('./ui/nav.cjs');
const overlay = require('./engine/overlay.cjs');

/* 每个面板模块导出 { Manager }、{ Panel } 或直接导出组件，这里统一取一次 */
const pick = (mod) => (mod && (mod.Panel || mod.Manager)) || mod;
const ResourcesPanel = pick(require('./ui/resources.cjs'));
const TasklibPanel = pick(require('./ui/tasklib.cjs'));
const AssistantsPanel = pick(require('./ui/assistants.cjs'));
const WorkbenchPanel = pick(require('./ui/workbench.cjs'));
const AutomationsPanel = pick(require('./ui/automations.cjs'));

const NS = 'data-workspace';

const MODULES = [
  { id: 'resources', title: '资源库', order: 60, icon: ResourcesIcon, Panel: ResourcesPanel },
  { id: 'tasklib', title: '任务库', order: 61, icon: ChainsIcon, Panel: TasklibPanel },
  { id: 'assistants', title: '助理库', order: 62, icon: AssistantsIcon, Panel: AssistantsPanel },
  { id: 'workbench', title: '工作台', order: 63, icon: WorkshopIcon, Panel: WorkbenchPanel },
  { id: 'automations', title: '自动化任务', order: 64, icon: AutomationIcon, Panel: AutomationsPanel },
];

const name = 'data-workspace';
const inject = ['slots', 'layout'];

function apply(ctx) {
  if (typeof ctx.inject !== 'function') return;
  // 原有内容全部清除：载入时清掉旧三中心（v1–v4）遗留的本地数据
  try {
    overlay.migrate();
  } catch {
    /* 忽略存储异常 */
  }
  ctx.inject(['layout'], (pageCtx) => {
    const disposers = [];
    const select = (id) => {
      const target = MODULES.find((mod) => mod.id === id);
      if (target) pageCtx.layout.selectPanel(target.id);
    };
    bind(select);

    // 宿主定时任务需要 remote 权限；无权限时该面板降级为「只显示本地成品」。
    // remoteAccess 可能不在宿主注入列表里，因此这里做存在性判断。
    const hostDeps = { catalog: null, run: null };
    let remoteGranted = false;
    const setupRemote = (remoteCtx) => {
      const remote = remoteCtx.remote;
      if (!remote || !remote.schedule) return;
      hostDeps.catalog = () => remote.schedule.catalog();
      hostDeps.run = (id) => remote.schedule.run({ id });
      remoteGranted = true;
    };
    if (pageCtx.remoteAccess && typeof pageCtx.remoteAccess.whenAccess === 'function') {
      try {
        disposers.push(
          pageCtx.remoteAccess.whenAccess('schedule/catalog', function* () {
            if (pageCtx.remote) setupRemote(pageCtx);
            yield;
          }),
        );
      } catch {
        /* 无该 endpoint 权限：面板降级 */
      }
    } else if (pageCtx.remote && pageCtx.remote.schedule) {
      setupRemote(pageCtx);
    }

    for (const mod of MODULES) {
      disposers.push(
        pageCtx.slots.inject('sidebar.panellist', () =>
          pageCtx.slots.register(
            {
              name: 'sidebar.panellist',
              id: mod.id,
              order: mod.order,
              label: () => mod.title,
            },
            mod.icon,
          ),
        ),
      );
      disposers.push(
        pageCtx.slots.inject('main', () =>
          pageCtx.slots.register(
            {
              name: 'main',
              key: mod.id,
              inject: () => ({
                module: mod,
                go: (id) => select(id),
                // 只有自动化任务面板需要宿主 remote 能力。
                host: mod.id === 'automations' && remoteGranted ? hostDeps : null,
              }),
            },
            mod.Panel,
          ),
        ),
      );
    }
    return () => {
      while (disposers.length) {
        const dispose = disposers.pop();
        try {
          dispose();
        } catch {
          /* 面板已卸载 */
        }
      }
    };
  });
}

module.exports = { name, inject, apply, MODULES, NS };
