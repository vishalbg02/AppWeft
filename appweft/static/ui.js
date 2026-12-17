const $ = (id) => document.getElementById(id);
const demo = document.documentElement.hasAttribute("data-sample");
const icons = {
  home: "M3 3h7v8H3zM14 3h7v5h-7zM14 12h7v9h-7zM3 15h7v6H3z",
  jobs: "M9 5h12M9 12h12M9 19h12M3 5h1M3 12h1M3 19h1",
  files:
    "M3 8V6a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zm0 2h18",
  presets:
    "M3 7h5m4 0h9M3 17h9m4 0h5M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M16 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0",
  image:
    "M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2ZM3 17l5-5 4 4 4-5 5 5M10 8a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0",
  compare:
    "M12 2v20M8 5H5a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h3m8-14h3a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-3",
  tools: "m4 6 6 6-6 6m9 0h7",
  text: "M4 4h16q1 0 1 2v10q0 1-1 1H9l-6 4V6q0-2 1-2Zm4 5h8m-8 4h5",
  inbox: "M3 14 7 4h10l4 10v6H3zM3 14h5l2 2h4l2-2h5",
  research:
    "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M3 12h18M12 3q-8 9 0 18 8-9 0-18Z",
  sun: "M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1",
  moon: "M21 14A9 9 0 0 1 10 3a9 9 0 1 0 11 11Z",
  plus: "M5 12h14M12 5v14",
  close: "m6 6 12 12M6 18 18 6",
  menu: "M3 6h18M3 12h18M3 18h18",
  search: "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6",
  arrow: "M4 12h16m-6-6 6 6-6 6",
  chevron: "m9 6 6 6-6 6",
  back: "M20 12H4m6 6-6-6 6-6",
  external: "M6 18 18 6M7 6h11v11",
  link: "m10 14 4-4m-6 1-3 3a4 4 0 0 0 6 6l3-3M10 7l3-3a4 4 0 0 1 6 6l-3 3",
  doc: "M5 3h9l5 5v13H5zM14 3v6h5M9 13h6m-6 4h4",
  check: "m5 12 4 4 10-10",
  copy: "M9 9h12v12H9zM15 5V3H3v12h2",
  down: "M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4",
  star: "M12 2l3.2 6.4 7 1-5.1 5 1.2 7-6.3-3.3-6.3 3.3 1.2-7-5.1-5 7-1Z",
};
function icon(name) {
  const ns = "http://www.w3.org/2000/svg",
    svg = document.createElementNS(ns, "svg"),
    path = document.createElementNS(ns, "path");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  path.setAttribute("d", icons[name] || icons.doc);
  svg.append(path);
  return svg;
}
function action(name, label, fn, cls = "") {
  const b = button(label, fn, cls);
  b.prepend(icon(name));
  return b;
}
const repo = "https://github.com/vishalbg02/AppWeft";
function external(label, url, cls = "") {
  const a = el("a", label, cls);
  a.href = url;
  a.target = "_blank";
  a.rel = "noreferrer";
  a.append(icon("external"));
  return a;
}
const targets = {
  chatgpt: "ChatGPT Desktop",
  claude: "Claude Code",
  codex: "Codex CLI",
};
const views = {
  home: "Overview",
  jobs: "Jobs",
  files: "Files",
  presets: "Presets",
};
let view = "home",
  recent = [],
  workspace;
const token = demo
  ? ""
  : location.hash.slice(1) || sessionStorage.getItem("session");
if (!demo) {
  sessionStorage.setItem("session", token);
  history.replaceState(null, "", location.pathname);
}
let selected = "",
  revision = "",
  generation = 0;
let submitForm;
function el(tag, text = "", cls = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = cls;
  return node;
}
function button(text, fn, cls = "") {
  const node = el("button", text, cls);
  node.type = "button";
  node.onclick = async () => {
    node.disabled = true;
    try {
      await fn();
    } catch (e) {
      notify(e);
    } finally {
      node.disabled = false;
    }
  };
  return node;
}
async function api(tool, params = {}) {
  if (demo) return window.weftSample(tool, params);
  const res = await fetch("/api", {
    method: "POST",
    headers: {
      Authorization: "Bearer " + token,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ tool, params }),
  });
  if (res.ok && tool === "download") return res.blob();
  const data = await res.json();
  if (!res.ok) throw Error(data.error);
  return data;
}
function notify(message) {
  $("notice").hidden = false;
  $("notice").textContent = String(message);
  clearTimeout(notify.timer);
  notify.timer = setTimeout(() => ($("notice").hidden = true), 7000);
}
function field(label, name, values = null, value = "", required = false) {
  const input = el(
    Array.isArray(values) ? "select" : values === "long" ? "textarea" : "input",
  );
  if (Array.isArray(values))
    for (const v of values) input.add(new Option(v, v));
  if (values === "check") input.type = "checkbox";
  input.required = required;
  input.name = name;
  input.value = value;
  const wrap = el("label", label);
  wrap.append(input);
  $("fields").append(wrap);
  return input;
}
function form(title, action, fn) {
  $("fields").replaceChildren();
  $("submitActions").hidden = false;
  $("form").className = "";
  $("title").textContent = title;
  $("send").disabled = false;
  $("send").textContent =
    demo && action && action !== "Download" ? "Simulate · " + action : action;
  $("result").textContent = "";
  submitForm = fn;
  $("dialog").showModal();
}
$("close").onclick = () => $("dialog").close();
$("form").onsubmit = async (event) => {
  event.preventDefault();
  $("send").disabled = true;
  try {
    const result = await submitForm(
      Object.fromEntries(new FormData(event.target)),
    );
    if (result) $("result").textContent = result;
    else {
      $("dialog").close();
      await refresh();
    }
  } catch (e) {
    $("result").textContent = e.message;
  } finally {
    $("send").disabled = false;
  }
};
function lines(text) {
  return text
    .split("\n")
    .map((x) => x.trim())
    .filter(Boolean);
}
function regionPicker(src) {
  const canvas = el("canvas");
  const photo = new Image();
  let region = null,
    start;
  const paint = () => {
    const ctx = canvas.getContext("2d");
    ctx.drawImage(photo, 0, 0);
    if (!region) return;
    const [l, t, r, b] = region;
    ctx.strokeStyle = "#dc3655";
    ctx.lineWidth = 3;
    ctx.strokeRect(
      (l * canvas.width) / 100,
      (t * canvas.height) / 100,
      ((r - l) * canvas.width) / 100,
      ((b - t) * canvas.height) / 100,
    );
  };
  photo.onload = () => {
    canvas.width = photo.width;
    canvas.height = photo.height;
    paint();
  };
  photo.src = src;
  const point = (e) => {
    const rect = canvas.getBoundingClientRect();
    return [
      (e.clientX - rect.left) / rect.width,
      (e.clientY - rect.top) / rect.height,
    ].map((x) => Math.max(0, Math.min(100, Math.round(x * 100))));
  };
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId);
    start = point(e);
  };
  canvas.onpointermove = (e) => {
    if (!start) return;
    const [x, y] = point(e),
      [a, b] = start;
    region =
      x === a || y === b
        ? null
        : [Math.min(a, x), Math.min(b, y), Math.max(a, x), Math.max(b, y)];
    paint();
  };
  canvas.onpointerup = canvas.onpointercancel = () => {
    start = null;
  };
  $("fields").append(
    el(
      "small",
      "Drag a box to guide the edit. The model may also change nearby details.",
    ),
    canvas,
    button("Clear region", () => {
      region = null;
      paint();
    }),
  );
  return () => region;
}
function clientFor(target) {
  return demo
    ? { available: true }
    : workspace.clients[target === "claude" ? "claude" : "codex"];
}
function defaultTarget() {
  return !clientFor("codex").available && clientFor("claude").available
    ? "claude"
    : "chatgpt";
}
function sourceLabel(source) {
  return (
    {
      desktop: "Desktop bundle",
      terminal: "Terminal",
      override: "Configured path",
    }[source] || ""
  );
}
// Model discovery is opt-in. A refresh must never replace a user's selection.
function routingControls(target, kind) {
  const group = el("details", "", "routing");
  const summary = el("summary", "Model, effort and usage");
  const options = el("div", "", "routing-options");
  const models = el("datalist");
  models.id = "available-models";
  const model = field("Model", "model");
  model.placeholder = "Client default";
  model.setAttribute("list", models.id);
  model.autocomplete = "off";
  model.maxLength = 96;
  model.pattern = "[A-Za-z0-9][A-Za-z0-9._:\\-]{0,95}";
  const effort = field("Reasoning effort", "effort", [""]);
  const reserve = field("Stop at or below (%)", "min_remaining");
  reserve.type = "number";
  reserve.min = "0";
  reserve.max = "100";
  reserve.step = "1";
  reserve.placeholder = "Off";
  const status = el("div", "", "routing-note");
  status.setAttribute("role", "status");
  const limits = el("div", "", "usage-windows");
  const note = el("div", "", "routing-note");
  const load = button("Load models", refreshOptions);
  options.append(model.parentNode, effort.parentNode, reserve.parentNode, load);
  group.append(summary, options, models, limits, status, note);
  $("fields").append(group);
  let current = "", catalog = [], sequence = 0;
  function renderEfforts() {
    const value = effort.value;
    const selected = catalog.find((m) =>
      model.value ? m.id === model.value : m.default,
    );
    if (target.value === "chatgpt" && catalog.length && model.value)
      model.setCustomValidity(selected ? "" : "Choose a model available in this client.");
    else model.setCustomValidity("");
    const levels = selected?.efforts ||
      (target.value === "claude"
        ? ["low", "medium", "high", "xhigh", "max"]
        : ["minimal", "low", "medium", "high", "xhigh", "max", "ultra", "persistent"]);
    effort.replaceChildren(new Option("Client default", ""));
    for (const level of levels) effort.add(new Option(level, level));
    if (value && !levels.includes(value))
      effort.add(new Option(value + " · unavailable", value));
    effort.value = value;
    effort.setCustomValidity(
      value && !levels.includes(value)
        ? "Select a supported effort or use the client default."
        : "",
    );
  }
  function describe() {
    summary.textContent = [
      "Model & effort",
      model.value,
      effort.value,
      reserve.valueAsNumber > 0 ? "Stop at " + reserve.value + "%" : "",
    ].filter(Boolean).join(" · ");
    if (effort.validationMessage || model.validationMessage || reserve.validationMessage)
      group.open = true;
  }
  model.oninput = () => { renderEfforts(); describe(); };
  effort.onchange = () => { renderEfforts(); describe(); };
  reserve.oninput = describe;
  group.addEventListener("invalid", () => { group.open = true; }, true);
  async function refreshOptions() {
    const token = ++sequence;
    const saved = target.value === "chatgpt";
    status.textContent = "Checking the client…";
    limits.replaceChildren();
    try {
      const info = await api("routing", {
        target: target.value,
        include_usage: saved,
      });
      if (sequence !== token || !group.isConnected) return;
      catalog = info.models;
      models.replaceChildren(...catalog.map((m) => new Option(m.id, m.id)));
      renderEfforts();
      describe();
      const usage = info.usage;
      for (const w of usage?.windows || []) {
        const minutes = w.minutes;
        const label = !minutes ? w.window : minutes % 1440 === 0
          ? minutes / 1440 + "d" : minutes % 60 === 0
            ? minutes / 60 + "h" : minutes + "m";
        const row = el("div");
        row.append(el("b", label + " · " + w.remaining + "% left"));
        if (w.resets_at)
          row.append(el("span", "Resets " + new Date(w.resets_at * 1000).toLocaleString()));
        limits.append(row);
      }
      status.textContent = (demo ? "Sample · " : "") +
        (target.value === "claude" ? "Suggested aliases only. A full model ID also works." :
          catalog.length + " models. Select the model field for choices.") +
        (saved && (!usage?.windows?.length || usage.allowed !== true)
          ? " Included usage is unavailable or unconfirmed." : "");
    } catch (error) {
      if (sequence === token) status.textContent = error.message;
    }
  }
  return () => {
    const inbox = kind?.value === "inbox";
    group.hidden = inbox;
    const saved = target.value === "chatgpt";
    model.disabled = effort.disabled = inbox;
    reserve.disabled = inbox || !saved;
    reserve.parentNode.hidden = !saved;
    const next = inbox ? "inbox" : target.value;
    if (current === next) return;
    current = next;
    sequence++;
    catalog = [];
    model.value = effort.value = reserve.value = "";
    models.replaceChildren();
    limits.replaceChildren();
    status.textContent = "";
    load.textContent = saved ? "Load models & usage" : target.value === "claude"
      ? "Show model aliases" : "Load models";
    note.textContent = saved
      ? "Local Codex only. Chat and Work tabs are unavailable. A reserve pauses the queue before sending when usage is low or unknown. It cannot cap the cost of a turn."
      : target.value === "claude"
        ? "Claude Code uses a temporary session. Chat and Cowork are unavailable. Effort support depends on the model."
        : "Temporary Codex session. App Weft still saves this job. This does not change your ChatGPT allowance.";
    renderEfforts();
    summary.textContent = saved ? "Model, effort and usage" : "Model and effort";
  };
}

async function compose(
  thread = "",
  source = "",
  src = "",
  initialKind = "text",
  initialTarget = "",
  preset = "",
  initialPrompt = "",
) {
  if (!demo) workspace.clients = await api("runtimes");
  const profiles = await api("presets");
  const key = crypto.randomUUID();
  form(thread ? "Continue thread" : "New job", "Queue job", async (data) => {
    const common = {
      target: data.target,
      kind: data.kind,
      model: data.model || "",
      effort: data.effort || "",
      min_remaining: Number(data.min_remaining || 0),
      attachments: lines(data.files),
      region:
        data.kind === "image" && source && lines(data.files)[0] === source
          ? getRegion()
          : null,
    };
    const tasks =
      data.kind === "image"
        ? lines(data.prompt).map((line) => {
            const split = line.indexOf("|");
            if (split < 1) throw Error("Enter one filename | prompt per line.");
            return {
              ...common,
              output: line.slice(0, split).trim(),
              prompt: line.slice(split + 1).trim(),
            };
          })
        : [{ ...common, prompt: data.prompt, output: data.output }];
    const created = await api("submit", {
      tasks,
      thread,
      key,
      sample: data.kind === "image" && !!data.sample,
      preset: data.preset,
    });
    selected = created.id;
    view = "jobs";
    revision = "";
    $("filter").value = "";
    $("search").value = "";
  });
  $("form").className = "composer";
  const kind = field(
    "Task",
    "kind",
    ["text", "image", "research", "inbox"],
    initialKind,
  );
  const target = field(
    "Send to",
    "target",
    ["chatgpt", "claude", "codex"],
    initialTarget || defaultTarget(),
  );
  target.options[0].text = "Codex · saved thread";
  target.options[1].text = "Claude Code · temporary";
  target.options[2].text = "Codex · temporary";
  ["Question", "Image batch", "Web research"].forEach(
    (name, i) => (kind.options[i].text = name),
  );
  kind.options[3].text = "Manual inbox";
  const hint = el("small");
  $("fields").append(hint);
  const updateRouting = routingControls(target, kind);
  target.onchange = () => {
    updateRouting();
    if (demo) {
      hint.textContent =
        "Try a sample reply. No model calls or access to your files. Reload to reset.";
      return;
    }
    const client = clientFor(target.value);
    $("send").disabled = kind.value !== "inbox" && !client.available;
    if ($("send").disabled) {
      hint.textContent = client.error;
      return;
    }
    hint.textContent =
      kind.value === "inbox"
        ? "This task waits for a person to reply."
        : target.value === "chatgpt"
          ? sourceLabel(client.source) +
            " · Uses ChatGPT sign-in and keeps a local Codex thread."
          : sourceLabel(client.source) +
            " · Runs automatically with the selected client.";
  };
  const prompt = field("Request", "prompt", "long", initialPrompt, true);
  const files = field(
    "Project files · one path per line",
    "files",
    "long",
    source,
  );
  files.placeholder = "Optional, e.g. docs/brief.pdf";
  const getRegion = src ? regionPicker(src) : () => null;
  const output = field("Save response as · optional", "output");
  output.placeholder = "reports/summary.md";
  field(
    "Preset",
    "preset",
    ["", ...Object.keys(profiles)],
    preset,
  ).options[0].text = "No preset";
  const sample = field(
    "Approve first image before continuing",
    "sample",
    "check",
    "yes",
  );
  kind.onchange = () => {
    const image = kind.value === "image";
    if (kind.value === "research" || image) {
      if (target.value === "claude") target.value = "chatgpt";
      target.options[1].disabled = true;
    } else {
      if (target.options[1].disabled && !initialTarget)
        target.value = defaultTarget();
      target.options[1].disabled = false;
    }
    target.onchange();
    prompt.parentNode.firstChild.nodeValue = image
      ? "Images · filename | prompt per line"
      : "Request";
    prompt.placeholder = image
      ? "hero.png | Wide shot of a forest at sunrise"
      : "What should they work on?";
    sample.parentNode.hidden = !image;
    output.parentNode.hidden = image;
  };
  kind.onchange();
  prompt.focus();
}
function savePreset(profile = "", settings = {}) {
  form(
    "Save a preset",
    "Save preset",
    async ({ name, style, folder, ratio }) => {
      await api("presets", { name, value: { style, folder, ratio } });
      revision = "";
      notify("Preset saved");
    },
  );
  field("Name", "name", null, profile, true).readOnly = !!profile;
  field("Brand and style instructions", "style", "long", settings.style || "");
  field("Aspect ratio", "ratio", null, settings.ratio || "").placeholder =
    "16:9";
  field("Output folder", "folder", null, settings.folder || "").placeholder =
    "public/images";
}
async function plan() {
  if (!demo) workspace.clients = await api("runtimes");
  form("Plan images from a screenshot", "Create plan", async (data) => {
    data.min_remaining = Number(data.min_remaining || 0);
    const job = await api("asset_plan", data);
    selected = job.id;
    view = "jobs";
    revision = "";
    $("search").value = $("filter").value = "";
  });
  field("Project screenshot", "screenshot", null, "", true).placeholder =
    "screenshots/home.png";
  const target = field(
    "Send to",
    "target",
    ["chatgpt", "codex", "claude"],
    defaultTarget(),
  );
  const hint = el("small");
  $("fields").append(hint);
  const updateRouting = routingControls(target);
  target.onchange = () => {
    updateRouting();
    const client = clientFor(target.value);
    $("send").disabled = !client.available;
    hint.textContent = client.error || sourceLabel(client.source);
  };
  target.onchange();
}
function tools() {
  form("Project tools", "Run", async (data) => {
    const result = await api(data.tool, JSON.parse(data.params));
    return JSON.stringify(result, null, 2);
  });
  const examples = {
    routing: { target: "chatgpt", include_usage: true },
    ask_chatgpt: { prompt: "Check this idea for edge cases" },
    ask_claude: { prompt: "Suggest a test for the preceding answer" },
    asset_plan: { screenshot: "screenshots/home.png", target: "codex" },
    presets: {
      name: "Editorial",
      value: {
        ratio: "16:9",
        style: "Soft directional daylight",
        folder: "assets",
      },
    },
    review: {
      url: "http://localhost:3000",
      selector: "img",
      candidates: [],
      folder: "reviews",
    },
    export: { job: selected, index: 0, output: "copies/hero.png" },
    submit: {
      tasks: [
        {
          target: "claude",
          prompt: "Review this change",
          attachments: ["changes.diff"],
        },
      ],
    },
    jobs: {},
    status: { job: selected },
    control: { job: selected, action: "pause" },
    attachment: { job: selected, name: "brief.pdf" },
  };
  if (demo)
    for (const key of ["review", "attachment", "export"]) delete examples[key];
  const shortcuts = el("div", "", "actions");
  shortcuts.append(
    button("New preset", savePreset),
    button("Plan from screenshot", plan),
    ...(demo ? [] : [button("Compare on page", compare)]),
  );
  $("fields").append(shortcuts);
  const choice = field("Operation", "tool", Object.keys(examples), "jobs");
  const params = field("Arguments · JSON", "params", "long", "", true);
  params.rows = 9;
  choice.onchange = () =>
    (params.value = JSON.stringify(examples[choice.value], null, 2));
  choice.onchange();
}

$("compose").onclick = () => compose().catch(notify);
function state(text) {
  const s = el(
    "span",
    text === "done" ? "Done" : text[0].toUpperCase() + text.slice(1),
    "state " + text,
  );
  return s;
}
function row(...nodes) {
  const r = el("div", "", "row");
  r.append(...nodes);
  return r;
}
async function download(job, index, name) {
  const blob = await api("download", { job, index });
  const url = URL.createObjectURL(blob);
  const link = el("a");
  link.download = demo
    ? blob.type === "image/png"
      ? "sample.png"
      : "sample.txt"
    : name.split("/").pop();
  link.href = url;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
function compare(source = "") {
  form("Compare on a local page", "Capture previews", async (data) => {
    const result = await api("review", {
      ...data,
      candidates: lines(data.candidates),
    });
    const gallery = $("comparisons");
    gallery.replaceChildren();
    for (const shot of result.previews) {
      const image = el("img");
      image.src = "data:image/png;base64," + shot.png;
      image.alt = shot.output;
      const tile = el("div");
      tile.append(
        el("b", shot.candidate || "Original"),
        el("p", shot.width + "px"),
        image,
        el("small", shot.output),
      );
      gallery.append(tile);
    }
    return "Saved " + result.previews.length + " previews.";
  });
  field("Local URL", "url", null, "http://localhost:3000", true);
  field("Image selector", "selector", null, "img", true);
  field("Candidate project paths · one per line", "candidates", "long", source);
  const gallery = el("div", "", "gallery");
  gallery.id = "comparisons";
  $("fields").append(gallery);
}
function mobile(open = false) {
  $("sidebar").classList.toggle("expanded", open);
  $("menu").setAttribute("aria-expanded", String(open));
  $("scrim").hidden = !open;
}
function navigate(page, id = "") {
  mobile();
  view = page;
  selected = id;
  $("search").value = "";
  $("filter").value = "";
  revision = "";
  window.scrollTo(0, 0);
  return refresh();
}
function help() {
  form("Connect your MCP clients", "", () => {});
  $("submitActions").hidden = true;
  const body = $("fields");
  body.append(
    el(
      "p",
      "App Weft is a local Model Context Protocol (MCP) server. Your assistants call its tools to send tasks and collect answers in the same folder.",
    ),
  );
  if (demo)
    body.append(
      el(
        "p",
        "This sample runs entirely in your browser. It cannot reach your assistants or project. Refresh to reset it.",
        "callout",
      ),
    );
  if (!demo) {
    body.append(el("h3", "Detected on this computer"));
    for (const [key, client] of Object.entries(workspace.clients)) {
      body.append(
        row(
          el("b", key === "claude" ? "Claude Code" : "Codex"),
          el("span", sourceLabel(client.source) || client.error),
        ),
      );
    }
    body.append(
      el(
        "p",
        "Either a desktop bundle or a terminal installation can provide each runtime. Open the desktop app’s Code or Codex view once to finish setup.",
      ),
    );
  }
  body.append(
    el("h3", "From your project folder"),
    el(
      "pre",
      "appweft doctor\nappweft connect claude\nappweft connect chatgpt",
      "command",
    ),
    el(
      "p",
      "Restart the clients after connecting. ChatGPT Desktop uses a local Codex thread. Ordinary cloud chats are separate.",
    ),
  );
  if (!demo) {
    const result = el("div");
    body.append(
      action("link", "Check clients", async () => {
        result.replaceChildren(el("p", "Checking local clients…"));
        try {
          const info = await api("connections");
          result.replaceChildren();
          for (const k of ["claude", "codex"])
            result.append(
              row(
                el("b", k === "claude" ? "Claude Code" : "Codex"),
                el(
                  "span",
                  info[k].error ||
                    sourceLabel(info[k].source) +
                      " · " +
                      (info[k].authenticated
                        ? "Signed in"
                        : "Sign in required"),
                ),
              ),
            );
        } catch (e) {
          result.textContent = e.message;
        }
      }),
      result,
    );
  }
  body.append(external("Installation guide", repo + "#quick-start"));
}
function buildNav() {
  const nav = $("navigation");
  for (const [key, label] of Object.entries(views)) {
    const item = action(key, label, () => navigate(key), "nav");
    item.id = "nav-" + key;
    nav.append(item);
  }
  nav.append(
    el("h3", "Project tools"),
    action(
      "image",
      "Plan images",
      () => {
        mobile();
        return plan();
      },
      "nav",
    ),
    ...(demo
      ? []
      : [
          action(
            "compare",
            "Compare on page",
            () => {
              mobile();
              compare();
            },
            "nav",
          ),
        ]),
    action(
      "tools",
      "MCP tools",
      () => {
        mobile();
        tools();
      },
      "nav",
    ),
  );
  const setup = action(
    "link",
    "MCP setup",
    () => {
      mobile();
      help();
    },
    "nav",
  );
  const git = external("Star on GitHub", repo, "nav star");
  git.prepend(icon("star"));
  const feedback = external(
    "Send feedback",
    repo + "/issues/new?template=first-run.yml",
    "nav",
  );
  feedback.prepend(icon("text"));
  $("foot").append(setup, feedback, git);
  const mark = el("span", demo ? "Interactive demo" : "Local bridge", "health");
  mark.title = demo
    ? "Samples only. No account or model calls."
    : "Connected to your local App Weft dashboard.";
  $("foot").append(mark);
  $("project").textContent = workspace.name;
  $("project").prepend(icon("files"));
  $("project").title = workspace.path;
  $("theme").onclick = () => {
    const next =
      document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    theme(next);
    localStorage.setItem("theme", next);
  };
  $("menu").onclick = () => mobile(true);
  $("scrim").onclick = () => mobile();
  $("menu").append(icon("menu"));
  $("compose").prepend(icon("plus"));
  $("close").append(icon("close"));
  $("search").parentNode.prepend(icon("search"));
  if (demo) {
    const banner = el("div", "", "demo");
    banner.append(
      el("b", "Interactive demo"),
      el("span", "Sample data only · No model calls"),
      external("Watch real run", "watch/"),
      external("Get App Weft", repo + "#quick-start"),
    );
    $("surface").prepend(banner);
  }
}
function theme(mode) {
  document.documentElement.dataset.theme = mode;
  $("theme").replaceChildren(icon(mode === "dark" ? "sun" : "moon"));
}
function hero() {
  const container = $("intro");
  const actions = el("div", "", "actions");
  actions.append(
    action("text", "Ask an agent", () => compose(), "primary"),
    action("image", "Image batch", () => compose("", "", "", "image")),
    action("research", "Research", () => compose("", "", "", "research")),
  );
  container.replaceChildren(
    el("h1", "Start a handoff"),
    el(
      "p",
      clientFor("codex").available
        ? clientFor("claude").available
          ? "Send a task to Claude, ChatGPT Desktop or Codex."
          : "Ask Codex a question, create images or research the web."
        : clientFor("claude").available
          ? "Ask Claude to review code, documents or screenshots."
          : "Open MCP setup to connect Claude Code or Codex.",
    ),
    actions,
  );
}
function block(name, more, fn) {
  const h = row(el("h2", name));
  h.classList.add("section-title");
  if (more) {
    const b = button(more, fn, "link");
    b.append(icon("arrow"));
    h.append(b);
  }
  return h;
}
function friendlyTime(timestamp) {
  const diff = Math.max(0, Math.floor(Date.now() / 1000 - timestamp));
  return diff < 60
    ? "Just now"
    : diff < 3600
      ? Math.floor(diff / 60) + "m ago"
      : diff < 86400
        ? Math.floor(diff / 3600) + "h ago"
        : new Date(timestamp * 1000).toLocaleDateString(undefined, {
            month: "short",
            day: "numeric",
          });
}
function jobsList(rows) {
  const list = el("div", "", "joblist");
  for (const job of rows) {
    const node = button("", () => navigate("jobs", job.id), "job");
    const tile = el("span", "", "tile " + job.kind);
    tile.append(icon(job.kind));
    const name = el("span", job.title, "title");
    name.title = job.title;
    const route = el(
      "span",
      job.targets.map((t) => targets[t]).join(" + "),
      "route",
    );
    const time = el("time", friendlyTime(job.updated));
    time.title = new Date(job.updated * 1000).toLocaleString();
    node.append(tile, name, route, state(job.state), time, icon("chevron"));
    if (job.count > 1)
      tile.title = job.completed + " of " + job.count + " completed";
    list.append(node);
  }
  return list;
}
function outputs(rows) {
  return rows.flatMap((j) =>
    j.files.map((f) => ({ ...f, job: j.id, thread: j.thread })),
  );
}
function picture(file, container) {
  const img = el("img");
  img.alt = file.name;
  img.decoding = "async";
  container.append(img);
  const enter = () =>
    api("preview", { job: file.job, index: file.index })
      .then((r) => {
        img.src = r.src || "data:image/png;base64," + r.png;
      })
      .catch(() => {
        img.replaceWith(el("small", "Preview unavailable"));
      });
  const obs = new IntersectionObserver(
    ([e]) => {
      if (e.isIntersecting) {
        obs.disconnect();
        enter();
      }
    },
    { rootMargin: "100px" },
  );
  obs.observe(img);
  return img;
}
function fileInfo(f) {
  return [
    f.width
      ? f.width + " × " + f.height
      : f.name.split(".").pop().toUpperCase(),
    f.size
      ? f.size < 1e6
        ? Math.ceil(f.size / 1024) + " KB"
        : (f.size / 1e6).toFixed(1) + " MB"
      : "",
  ]
    .filter(Boolean)
    .join("  ·  ");
}
function library(files) {
  const grid = el("div", "", "library");
  for (const file of files) {
    const card = button("", () => openFile(file), "file");
    const box = el("span", "", "art");
    if (file.width) picture(file, box);
    else {
      box.classList.add("paper");
      box.append(
        icon("doc"),
        el("span", file.name.split(".").pop().toUpperCase()),
      );
    }
    card.title = file.name;
    card.append(
      box,
      el("b", file.name.split("/").pop()),
      el("small", fileInfo(file)),
    );
    grid.append(card);
  }
  return grid;
}
function openFile(file) {
  form(file.name.split("/").pop(), "Download", async () => {
    await download(file.job, file.index, file.name);
  });
  const body = $("fields");
  const preview = el("div", "", "inspect");
  body.append(preview);
  if (file.width) picture(file, preview);
  else
    api("status", { job: file.job })
      .then((j) => preview.append(el("pre", j.items[file.index].answer)))
      .catch(notify);
  body.append(el("p", file.name + " · " + fileInfo(file)));
  const menu = el("div", "", "actions");
  menu.append(
    action("jobs", "View job", () => {
      $("dialog").close();
      return navigate("jobs", file.job);
    }),
    action("text", "Ask Claude", () =>
      compose(file.thread, file.name, "", "text", "claude"),
    ),
  );
  body.append(menu);
}
function empty(title, body, link = null) {
  const panel = el("div", "", "empty");
  panel.append(el("h3", title), el("p", body));
  if (link) panel.append(link);
  return panel;
}
function presetList(profiles) {
  const list = el("div", "", "profiles");
  for (const [name, p] of Object.entries(profiles)) {
    const card = el("section", "", "profile");
    const actions = el("div", "", "actions");
    actions.append(
      button("Use preset", () => compose("", "", "", "image", "chatgpt", name)),
      button("Edit", () => savePreset(name, p), "quiet"),
    );
    card.append(
      el("h3", name),
      el("p", p.style || "No style instructions"),
      el(
        "small",
        [p.folder || "Project root", p.ratio].filter(Boolean).join("  ·  "),
      ),
      actions,
    );
    list.append(card);
  }
  return list;
}
function overview(rows) {
  const pane = $("detail"),
    files = outputs(rows);
  const sorted = [
    ...files.filter((f) => f.width),
    ...files.filter((f) => !f.width),
  ];
  if (files.length) {
    pane.append(
      block("Recent files", "View all", () => navigate("files")),
      library(sorted.slice(0, 4)),
    );
  }
  if (rows.length)
    pane.append(
      block("Recent jobs", "All jobs", () => navigate("jobs")),
      jobsList(rows.slice(0, 6)),
    );
  else {
    pane.append(block("Get started"));
    const guide = el("div", "", "guide");
    for (const [glyph, title, desc, fn] of [
      [
        "link",
        "Connect your clients",
        "Set up App Weft in Claude Code and ChatGPT Desktop.",
        help,
      ],
      [
        "text",
        "Get a second opinion",
        "Try a short question with an available assistant.",
        () =>
          compose(
            "",
            "",
            "",
            "text",
            "",
            "",
            "What are two things to check before I launch a new website?",
          ),
      ],
      [
        "image",
        "Make a matching pair",
        "Start with two sample prompts and approve the first image.",
        () =>
          compose(
            "",
            "",
            "",
            "image",
            "chatgpt",
            "",
            "fox.png | An orange origami fox on a mint background\ncrab.png | A red origami crab on a mint background",
          ),
      ],
    ]) {
      const b = button("", fn, "guideItem"),
        body = el("span");
      body.append(el("b", title), el("small", desc));
      b.append(icon(glyph), body, icon("chevron"));
      guide.append(b);
    }
    pane.append(guide);
  }
}
function drawJob(job) {
  const pane = $("detail");
  pane.replaceChildren(
    row(
      action("back", "Jobs", () => navigate("jobs"), "quiet"),
      state(job.state),
    ),
    el(
      "h1",
      job.items.length > 1
        ? job.items.length +
            (job.items.every((i) => i.kind === "image") ? " images" : " tasks")
        : job.items[0].prompt.slice(0, 90),
    ),
  );
  pane.className = "reader";
  const actions = el("div", "", "actions");
  const controls = {
    running: ["pause", "cancel"],
    queued: ["pause", "cancel"],
    paused: ["resume", "cancel"],
    waiting: ["reply", "cancel"],
    cancelled: ["resume"],
    failed: ["resume"],
    interrupted: ["resume"],
    pausing: ["cancel"],
  };
  for (const action of controls[job.state] || []) {
    const label =
      action === "resume" && job.sample && job.state === "paused" && !job.error
        ? "Approve & resume"
        : action[0].toUpperCase() + action.slice(1);
    actions.append(
      button(
        label,
        async () => {
          if (action === "reply") {
            form("Reply to handoff", "Send reply", async (data) => {
              await api("control", {
                job: job.id,
                action,
                answer: data.answer,
              });
            });
            field("Answer", "answer", "long", "", true);
          } else {
            await api("control", { job: job.id, action });
            await refresh();
          }
        },
        action === "cancel" ? "" : "primary",
      ),
    );
  }
  actions.append(
    action("text", "Continue thread", () => compose(job.thread)),
    action("copy", "Copy thread ID", async () => {
      await navigator.clipboard.writeText(job.thread);
      notify("Thread ID copied");
    }),
  );
  pane.append(actions);
  const related = recent.filter(
    (j) => j.thread === job.thread && j.id !== job.id,
  );
  if (related.length) {
    const history = el("details");
    history.append(
      el(
        "summary",
        related.length +
          " related job" +
          (related.length === 1 ? "" : "s") +
          " in this thread",
      ),
    );
    related.forEach((j) =>
      history.append(
        button(j.title, () => {
          selected = j.id;
          $("search").value = $("filter").value = "";
          return refresh();
        }),
      ),
    );
    pane.append(history);
  }
  if (job.items.length > 1) {
    const strip = el("div", "", "strip");
    job.items.forEach((item, i) => {
      const part = button(
        "",
        () =>
          document
            .getElementById("item-" + i)
            ?.scrollIntoView({ block: "center" }),
        item.state,
      );
      part.title = (item.output || item.prompt) + " · " + item.state;
      part.setAttribute("aria-label", part.title);
      strip.append(part);
    });
    pane.append(strip);
  }
  if (job.error) pane.append(el("pre", job.error, "error"));
  job.items.forEach((item, index) => {
    const article = el("article", "", item.target);
    article.append(
      row(
        el(
          "b",
          { claude: "Claude", codex: "Codex", chatgpt: "ChatGPT" }[
            item.target
          ] +
            " / " +
            item.kind,
        ),
        state(item.state),
      ),
    );
    if (item.kind !== "inbox" && (item.mode || item.model || item.effort || item.min_remaining))
      article.append(el("small", [
        item.mode, item.model, item.effort && item.effort + " effort",
        item.min_remaining ? "Stop at " + item.min_remaining + "%" : "",
      ].filter(Boolean).join(" · ")));
    if (job.items.length > 1 || item.prompt.length > 90)
      article.append(el("p", item.prompt));
    if (item.attachments.length)
      article.append(el("small", item.attachments.join(" · ")));
    if (item.answer) article.append(el("pre", item.answer, "answer"));
    if (
      item.desktop_thread &&
      /^[a-zA-Z0-9_-]{8,100}$/.test(item.desktop_thread)
    ) {
      const open = el("a", "Open desktop thread ↗");
      open.href = "codex://threads/" + item.desktop_thread;
      article.append(open);
    }
    if (item.state === "done" && item.kind !== "inbox") {
      const other = item.target === "claude" ? "chatgpt" : "claude";
      article.append(
        button(other === "claude" ? "Ask Claude" : "Ask ChatGPT Desktop", () =>
          compose(job.thread, item.output || "", "", "text", other),
        ),
      );
    }
    if (item.state === "done" && item.width) {
      const img = el("img");
      img.alt = item.output;
      article.append(img);
      api("preview", { job: job.id, index })
        .then((r) => (img.src = r.src || "data:image/png;base64," + r.png))
        .catch(notify);
      article.append(
        el("small", item.width + " × " + item.height),
        button("Edit with reference", () =>
          compose(job.thread, item.output, img.src, "image"),
        ),
      );
    }
    article.id = "item-" + index;
    if (item.output) article.append(el("p", item.output, "filename"));
    if (item.state === "done" && item.output)
      article.append(
        action("down", "Download", () => download(job.id, index, item.output)),
      );
    if (!demo && item.state === "done" && item.width)
      article.append(button("Compare on page", () => compare(item.output)));
    pane.append(article);
  });
}
async function refresh() {
  const n = ++generation;
  const rows = await api("overview");
  if (n !== generation) return;
  recent = rows;
  const query = $("search").value.trim().toLowerCase(),
    filter = $("filter").value;
  const stamp = JSON.stringify([
    view,
    selected,
    filter,
    query,
    rows.map((j) => [j.id, j.updated, j.state]),
    Math.floor(Date.now() / 60000),
  ]);
  if (stamp === revision) return;
  const mode = query ? "search" : selected ? "job" : view;
  const visible = rows.filter(
    (j) =>
      [j.title, j.thread, j.id, ...j.targets, ...j.files.map((f) => f.name)]
        .join(" ")
        .toLowerCase()
        .includes(query) &&
      (!filter ||
        {
          Active: ["running", "queued", "pausing", "cancelling"],
          Waiting: ["paused", "waiting", "failed", "interrupted"],
          Finished: ["done", "cancelled"],
        }[filter].includes(j.state)),
  );
  const job = mode === "job" ? await api("status", { job: selected }) : null;
  const profiles = mode === "presets" ? await api("presets") : null;
  if (n !== generation) return;
  revision = stamp;
  for (const k of Object.keys(views))
    $("nav-" + k).setAttribute(
      "aria-current",
      k === view && !query ? "page" : "false",
    );
  $("crumb").textContent = query ? "Search" : views[view];
  $("intro").hidden = mode !== "home";
  $("list-title").hidden = ["home", "job"].includes(mode);
  $("heading").textContent = query ? "Search results" : views[view];
  $("filter").hidden = !["search", "jobs"].includes(mode);
  const pane = $("detail");
  pane.className = "";
  pane.replaceChildren();
  if (mode === "home") {
    hero();
    overview(rows);
    return;
  }
  if (job) {
    drawJob(job);
    return;
  }
  if (mode === "presets") {
    pane.append(
      block("Brand styles, ratios and folders", "New preset", () =>
        savePreset(),
      ),
    );
    if (Object.keys(profiles).length) pane.append(presetList(profiles));
    else
      pane.append(
        empty(
          "Create your first preset",
          "Save a look and an output folder for future batches.",
          action("plus", "Create preset", () => savePreset(), "primary"),
        ),
      );
    return;
  }
  if (mode === "files") {
    const files = outputs(rows);
    if (files.length) pane.append(library(files));
    else
      pane.append(
        empty(
          "No saved files yet",
          "Images and saved reports will appear here.",
          action(
            "image",
            "Image batch",
            () => compose("", "", "", "image"),
            "primary",
          ),
        ),
      );
    return;
  }
  if (visible.length) pane.append(jobsList(visible));
  else
    pane.append(
      empty(
        "No matching jobs",
        query || filter
          ? "Try a different keyword or status."
          : "Queue a task to start working.",
        button(query || filter ? "Clear search" : "New job", () =>
          query || filter ? navigate("jobs") : compose(),
        ),
      ),
    );
}
$("filter").onchange = () => refresh().catch(notify);
$("search").oninput = () => refresh().catch(notify);
document.addEventListener("keydown", (e) => {
  if ($("dialog").open) return;
  if (e.key === "Escape") {
    mobile();
    $("search").value = "";
    $("search").blur();
    refresh().catch(notify);
  }
  if (
    e.key === "/" &&
    !e.metaKey &&
    !e.ctrlKey &&
    !e.altKey &&
    e.target !== $("search")
  ) {
    e.preventDefault();
    $("search").focus();
  }
});
theme(localStorage.getItem("theme") || "light");
api("workspace")
  .then(async (p) => {
    workspace = p;
    buildNav();
    await refresh();
    if (!demo)
      setInterval(() => {
        if (!document.hidden && !$("dialog").open) refresh().catch(notify);
      }, 3500);
  })
  .catch((e) => {
    $("detail").append(empty("Couldn’t open this workspace", e.message));
  });
