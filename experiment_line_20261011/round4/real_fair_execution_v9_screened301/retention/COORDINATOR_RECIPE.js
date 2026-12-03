// Inert source, inline in the existing trusted coordinator. Input is actual decoded JSON data,
// without accessors/proxies; this function does not attest provider authenticity.
function buildParentReceiptPersistenceRequest(records) {
  const bundle = {schema: "E23-parent-provider-pair-input-v1", records};
  const stack = [[bundle, 0]]; let nodes = 0, chars = 0;
  function push(value, depth) {
    if (nodes + stack.length >= 8192) throw new Error("bounded queued nodes");
    stack.push([value, depth]);
  }
  while (stack.length) {
    const [value, depth] = stack.pop();
    if (++nodes > 8192 || depth > 24) throw new Error("finite coordinator JSON structure");
    if (typeof value === "string") {
      chars += value.length;
      if (value.length > 16384 || chars > 135168) throw new Error("bounded complete string data");
    } else if (typeof value === "number") {
      if (!Number.isFinite(value) || (Number.isInteger(value) && !Number.isSafeInteger(value))) throw new Error("exact finite JSON number");
    } else if (Array.isArray(value)) {
      if (value.length > 8192) throw new Error("bounded array");
      for (const item of value) push(item, depth + 1);
    } else if (value !== null && typeof value === "object" && Object.getPrototypeOf(value) === Object.prototype) {
      for (const key in value) if (Object.prototype.hasOwnProperty.call(value, key)) {
        push(key, depth + 1); push(value[key], depth + 1);
      }
    } else if (value !== null && typeof value !== "boolean") throw new Error("JSON values only");
  }
  const payload = JSON.stringify(bundle); // one encoding; attempt majorant 4MiB
  let bytes = 0;
  for (const c of payload) {const n = c.codePointAt(0); bytes += n <= 127 ? 1 : n <= 2047 ? 2 : n <= 65535 ? 3 : 4;}
  if (bytes > 135168) throw new Error("complete payload byte cap");
  // POSIX single quoting, including apostrophes. No stdin, heredoc, pipe or temporary file.
  const quoted = "'" + payload.replace(/'/g, "'\\''") + "'";
  const cmd = "/usr/bin/env -i LC_ALL=C MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 VECLIB_MAXIMUM_THREADS=1 __CF_USER_TEXT_ENCODING=0x1F5:0x0:0x0 /Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3.12 -I -S -B '/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/experiment_line_20261011/round4/real_fair_execution_v9_screened301/retention/retain_parent_receipts.py'" + " " + quoted;
  if (cmd.length > 600000) throw new Error("bounded command representation");
  return {cmd, workdir: "/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/experiment_line_20261011/round4/real_fair_execution_v9_screened301/retention", yield_time_ms: 30000, max_output_tokens: 2048};
}
// Future authorized use: await tools.exec_command(buildParentReceiptPersistenceRequest(records));
