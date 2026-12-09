/**
 * Host half of the 数据工作台 V2.0 bundle.
 *
 * One package serves three kinds of mounts:
 *
 *  - the bundle row (no config / role 'app') registers the panel (client half)
 *    and the HTTP surface used by the page (`/plugins/data-workbench/api/*`);
 *  - each `wb-*` agent preset mounts this package again with
 *    `{ role: 'tools', assistant: '<assistant id>' }` and registers the tool
 *    set that lets that assistant act on the shared domain store;
 *  - nothing else runs in a plain CLI boot, so both branches no-op safely.
 *
 * The domain store is a module-level singleton (`host/store.js`), so every
 * mount sees the same data without providing a cordis service inside preset
 * scopes (those are isolated realms and would reject a service provide).
 */
import { registerRoutes } from './host/routes.js';
import { registerWorkbenchTools } from './host/tools.js';

export const name = 'data-workbench-v2';

export function apply(ctx, config) {
  const role = config && typeof config === 'object' && config.role ? config.role : 'app';

  if (role === 'tools') {
    const assistant = (config && config.assistant) || 'CM-ASSISTANT';
    ctx.inject(['tools'], (scoped) => {
      try {
        registerWorkbenchTools(scoped, scoped.tools, assistant);
      } catch (error) {
        console.error('[data-workbench] tool registration failed:', error);
      }
    });
    return;
  }

  ctx.inject(['webServer'], (scoped) => {
    try {
      registerRoutes(scoped, scoped.webServer);
    } catch (error) {
      console.error('[data-workbench] route registration failed:', error);
    }
  });
}
