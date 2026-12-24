import { lock, unlock } from "./lock.js";
import { drawPool } from "./pool.js";

const MAX_BYTES = 50000;
const $ = (id) => document.getElementById(id);
const number = new Intl.NumberFormat("en");

const worker = new Worker(new URL("worker.js", import.meta.url), { type: "module" });
const waiting = new Map();
let nextId = 0;
let view = { rows: [], marks: [] };
let recovered = null;
let fileUrl = null;

worker.onmessage = ({ data }) => {
  const { resolve, reject } = waiting.get(data.id);
  waiting.delete(data.id);
  if (data.error) reject(new Error(data.error));
  else resolve({ info: data.info, bytes: data.bytes });
};

worker.onerror = () => {
  waiting.forEach(({ reject }) => reject(new Error("Python could not start. Reload the page.")));
  waiting.clear();
};

function python(action, ...args) {
  return new Promise((resolve, reject) => {
    waiting.set(nextId, { resolve, reject });
    worker.postMessage({ id: nextId++, action, args });
  });
}

function show(rows, marks = []) {
  view = { rows, marks };
  drawPool($("pool"), rows, marks);
}

function say(text, bad = false) {
  $("status").textContent = text;
  $("status").classList.toggle("bad", bad);
}

function clearResult() {
  recovered = null;
  $("result").hidden = true;
}

async function run(message, task) {
  document.querySelectorAll("button").forEach((button) => { button.disabled = true; });
  say(message);
  try {
    await task();
  } catch (error) {
    say(error.message, true);
  }
  document.querySelectorAll("button").forEach((button) => { button.disabled = false; });
}

async function chosenFile() {
  const file = $("file").files[0];
  if (file) {
    if (file.size > MAX_BYTES - 200) throw new Error("Choose a file smaller than 49 KB.");
    return { name: file.name, bytes: new Uint8Array(await file.arrayBuffer()) };
  }
  const bytes = new TextEncoder().encode($("message").value);
  if (bytes.length === 0) throw new Error("Write a message or choose a file first.");
  if (bytes.length > MAX_BYTES - 200) throw new Error("Use a message shorter than 49 KB.");
  return { name: "message.txt", bytes };
}

async function store() {
  let { name, bytes } = await chosenFile();
  const password = $("password").value;
  if (password) {
    bytes = await lock(bytes, name, password);
    name = "locked";
  }
  const { info } = await python("store", bytes, name, Boolean(password), Number($("spares").value));
  const result = JSON.parse(info);
  clearResult();
  show(result.rows);
  const more = result.count > result.rows.length ? ` Showing the first ${result.rows.length}.` : "";
  say(`Stored in ${number.format(result.count)} strands, ${number.format(result.letters)} letters, `
    + `${result.gc.toFixed(0)}% G and C.${more}`);
}

async function harm() {
  const { info } = await python(
    "harm", Number($("copies").value), Number($("errors").value) / 100, Number($("loss").value) / 100,
  );
  const result = JSON.parse(info);
  clearResult();
  show(result.rows);
  say(`Strands lost: ${number.format(result.lost)}. Copies left to read: ${number.format(result.reads)}.`);
}

function showFile(name, bytes) {
  recovered = { name, bytes };
  $("result-name").textContent = `${name}, ${number.format(bytes.length)} bytes`;
  let text = "";
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(bytes.slice(0, 3000));
  } catch {
    text = "";
  }
  $("result-text").textContent = text;
  $("result-text").hidden = !text;
  if (fileUrl) URL.revokeObjectURL(fileUrl);
  const isImage = /\.(png|jpe?g|gif|webp)$/i.test(name);
  $("result-image").hidden = !isImage;
  if (isImage) {
    fileUrl = URL.createObjectURL(new Blob([bytes]));
    $("result-image").src = fileUrl;
  }
  $("result").hidden = false;
}

async function finish({ info, bytes }) {
  const result = JSON.parse(info);
  clearResult();
  if (!result.ok) {
    say(`The file is lost. ${result.message}`, true);
    return;
  }
  show(result.rows, result.marks);
  let file = { name: result.name, bytes };
  if (result.locked) {
    const password = $("password").value;
    if (!password) throw new Error("The strands are fine, but the file is locked. Type its password in step 1.");
    try {
      file = await unlock(bytes, password);
    } catch {
      throw new Error("The strands are fine, but this password is wrong.");
    }
  }
  say(`Recovered. Bad copies ignored: ${number.format(result.bad)}. `
    + `Strands rebuilt: ${number.format(result.rebuilt)}.`);
  showFile(file.name, file.bytes);
}

function download(name, content) {
  const url = URL.createObjectURL(new Blob([content]));
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

$("store").onclick = () => run("Writing DNA…", store);
$("harm").onclick = () => run("Damaging the strands…", harm);
$("recover").onclick = () => run("Reading the strands…", async () => finish(await python("recover")));
$("save-dna").onclick = () => run("Preparing the DNA file…", async () => {
  download("strands.fasta", (await python("fasta")).info);
  say("DNA file saved.");
});
$("save-file").onclick = () => download(recovered.name, recovered.bytes);
$("open-dna").onchange = (event) => {
  const file = event.target.files[0];
  event.target.value = "";
  if (file) run("Reading the DNA file…", async () => finish(await python("open_fasta", await file.text())));
};
$("file").onchange = () => {
  const file = $("file").files[0];
  $("file-name").textContent = file ? file.name : "";
  $("message").disabled = Boolean(file);
  $("clear-file").hidden = !file;
};
$("clear-file").onclick = () => {
  $("file").value = "";
  $("file").onchange();
};

document.querySelectorAll("input[type=range]").forEach((slider) => {
  const update = () => {
    $(`${slider.id}-value`).textContent = slider.value + (slider.dataset.unit || "");
  };
  slider.oninput = update;
  update();
});

new ResizeObserver(() => drawPool($("pool"), view.rows, view.marks)).observe($("pool-frame"));

run("Starting Python. The first visit takes a few seconds.", async () => {
  await python("start");
  await store();
});
