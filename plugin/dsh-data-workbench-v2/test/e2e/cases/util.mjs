/** Shared flows for the spec's TC cases (§11.2). Selectors verified against ui/app.html. */
import { sleep } from '../lib/harness.mjs';

export async function goto(ui, route, wait = 220) {
  await ui.nav(route);
  await sleep(wait);
}

export async function openTemplatesModal(ui) {
  await ui.clickText('选择任务');
  await sleep(200);
}

export async function pickTemplate(ui, id) {
  await openTemplatesModal(ui);
  await ui.click(`.tpl-card[data-id="${id}"]`);
  await sleep(250);
}

export async function attach(ui, { indexes = [0, 1], confirm = true } = {}) {
  await ui.click('[data-action="wb-attach-open"]');
  await sleep(200);
  for (const i of indexes) await ui.click('input[name="wb-file"]', { index: i });
  if (confirm) await ui.click('[data-action="wb-attach-confirm"]');
  await sleep(1400);
}

export async function applyProposal(ui) {
  await ui.click('[data-action="apply-proposal"]');
  await sleep(200);
}

export async function matchResources(ui) {
  await ui.click('[data-action="wb-match"]');
  await sleep(250);
}

export async function publish(ui, { name } = {}) {
  await ui.click('[data-action="wb-publish"]');
  await sleep(350);
  if (name) await ui.type('#pub-name', name);
  await ui.frame.evaluate(() => document.getElementById('publish-form').requestSubmit());
  await sleep(350);
}

export async function resetWorkflow(ui) {
  await ui.click('[data-action="wb-reset"]');
  await sleep(150);
  await ui.click('#confirm-ok');
  await sleep(250);
}

export async function saveNodeEditor(ui, { name, core, gate, output } = {}) {
  if (name != null) await ui.type('#n-name', name);
  if (core != null) await ui.type('#n-core', core);
  if (gate != null) await ui.frame.evaluate((v) => { document.getElementById('n-gate').value = v; }, gate);
  if (output != null) await ui.type('#n-out', output);
  await ui.frame.evaluate(() => document.getElementById('node-form').requestSubmit());
  await sleep(250);
}

export async function runDetail(ui) {
  await ui.click('[data-action="auto-run"]');
  await sleep(3200);
}

export function visibleText(ui) { return ui.bodyText(); }
export { sleep };
