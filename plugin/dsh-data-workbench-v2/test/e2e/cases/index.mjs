/** Spec §11.2 end-to-end cases (TC-01 … TC-45), in numeric order. */
import { CASES as global } from './global.mjs';
import { CASES as workbench } from './workbench.mjs';
import { CASES as automations } from './automations.mjs';
import { CASES as assistants } from './assistants.mjs';
import { CASES as tasklib } from './tasklib.mjs';
import { CASES as resources } from './resources.mjs';

export const CASES = [...global, ...workbench, ...automations, ...assistants, ...tasklib, ...resources]
  .sort((a, b) => Number(a.id.replace(/\D/g, '')) - Number(b.id.replace(/\D/g, '')));

const ids = CASES.map((c) => c.id);
const dup = ids.filter((id, i) => ids.indexOf(id) !== i);
if (dup.length) throw new Error(`duplicate case ids: ${dup.join(',')}`);