/**
 * Host half of the 数据工作台 bundle.
 *
 * The five panels are pure browser code: their state lives in the page's
 * localStorage and no Host service is required. This row exists so the bundle
 * has a Loader entry of its own and can grow a Host half later without
 * renaming the package.
 */
export function apply() {}
