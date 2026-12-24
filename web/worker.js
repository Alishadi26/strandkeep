const PYODIDE = "https://cdn.jsdelivr.net/npm/pyodide@314.0.8/";
const MODULES = ["__init__", "bases", "repair", "strands", "storage", "damage", "fasta"];

async function getText(path) {
  const response = await fetch(new URL(path, import.meta.url));
  if (!response.ok) throw new Error(`Could not load ${path}`);
  return response.text();
}

async function start() {
  const { loadPyodide } = await import(`${PYODIDE}pyodide.mjs`);
  const python = await loadPyodide({ indexURL: PYODIDE });
  python.FS.mkdirTree("/app/dna_storage");
  await Promise.all(MODULES.map(async (name) => {
    python.FS.writeFile(`/app/dna_storage/${name}.py`, await getText(`../dna_storage/${name}.py`));
  }));
  python.FS.writeFile("/app/bridge.py", await getText("bridge.py"));
  python.runPython("import sys; sys.path.insert(0, '/app')");
  return python.pyimport("bridge");
}

const ready = start();

function unpack(result) {
  if (typeof result === "string") return { info: result };
  const [info, bytes] = result.toJs();
  result.destroy();
  return { info, bytes };
}

self.onmessage = async ({ data: { id, action, args } }) => {
  try {
    const bridge = await ready;
    self.postMessage({ id, ...unpack(action === "start" ? "" : bridge[action](...args)) });
  } catch (error) {
    self.postMessage({ id, error: String(error.message || error) });
  }
};
