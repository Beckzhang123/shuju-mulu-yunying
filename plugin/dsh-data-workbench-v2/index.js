/**
 * Host half of the 数据工作台 V2.0 bundle.
 *
 * The whole application is browser code: the eight pages run inside one panel
 * and keep their state in page memory only (the spec explicitly asks for a
 * "refresh resets everything" demo, so no Host service is involved). This row
 * exists so the bundle has a Loader entry of its own and can grow a Host half
 * later without renaming the package.
 */
export function apply() {}
