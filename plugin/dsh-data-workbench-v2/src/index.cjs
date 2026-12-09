'use strict';

/**
 * 数据工作台 V2.0 · 客户端插件入口
 *
 * 单入口设计：左侧栏只注册一个「数据工作台V2.0」面板，进入后就是完整的
 * 数据治理工作空间（8 个页面：工作台 / 自动化任务 / 助理库 / 流程库 /
 * 技能库 / 知识库 / 工具库 / 模型库），应用内部自带深色侧边栏与路由。
 */
const { WorkbenchV2Panel, WorkbenchV2Icon } = require('./panel.cjs');
const { installBridge } = require('./bridge.cjs');

const name = 'data-workbench-v2';
const inject = ['slots', 'layout'];

const PANEL = {
  id: name,
  order: 70,
  title: '数据工作台V2.0',
};

function apply(ctx) {
  if (typeof ctx.inject !== 'function') return;

  // The page's eight assistants talk to real DSH sessions; the bridge needs the
  // client sessions service, which only exists in a browser/mobile shell.
  try {
    ctx.inject(['sessions'], (sessionCtx) => {
      try {
        installBridge(sessionCtx);
      } catch (error) {
        console.error('[data-workbench] agent bridge skipped:', error);
      }
    });
  } catch (error) {
    console.error('[data-workbench] agent bridge inject failed:', error);
  }
  ctx.inject(['layout'], (pageCtx) => {
    const disposers = [];

    disposers.push(
      pageCtx.slots.inject('sidebar.panellist', () =>
        pageCtx.slots.register(
          {
            name: 'sidebar.panellist',
            id: PANEL.id,
            order: PANEL.order,
            label: () => PANEL.title,
          },
          WorkbenchV2Icon,
        ),
      ),
    );

    disposers.push(
      pageCtx.slots.inject('main', () =>
        pageCtx.slots.register(
          {
            name: 'main',
            key: PANEL.id,
            inject: () => ({
              module: PANEL,
              go: (id) => {
                if (id === PANEL.id) pageCtx.layout.selectPanel(PANEL.id);
              },
            }),
          },
          WorkbenchV2Panel,
        ),
      ),
    );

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

module.exports = { name, inject, apply, PANEL };
