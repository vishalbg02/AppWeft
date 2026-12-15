const $ = (id) => document.getElementById(id);
const token = location.hash.slice(1) || sessionStorage.getItem("session");
sessionStorage.setItem("session", token);
history.replaceState(null, "", "/");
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
  $("title").textContent = title;
  $("send").textContent = action;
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
async function compose(
  thread = "",
  source = "",
  src = "",
  initialKind = "text",
  initialTarget = "chatgpt",
) {
  const profiles = await api("presets");
  const key = crypto.randomUUID();
  form(thread ? "Continue thread" : "New job", "Queue job", async (data) => {
    const common = {
      target: data.target,
      kind: data.kind,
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
    $("filter").value = "";
    $("search").value = "";
  });
  const kind = field(
    "Task",
    "kind",
    ["text", "image", "research", "inbox"],
    source ? "image" : initialKind,
  );
  const target = field(
    "Send to",
    "target",
    ["chatgpt", "claude", "codex"],
    initialTarget,
  );
  target.options[0].text = "ChatGPT Desktop · local Codex thread";
  target.options[1].text = "Claude Code";
  target.options[2].text = "Codex CLI · temporary";
  kind.options[3].text = "Manual inbox";
  const hint = el("small");
  $("fields").append(hint);
  target.onchange = () => {
    hint.textContent =
      kind.value === "inbox"
        ? "This task waits for a person to reply."
        : target.value === "chatgpt"
          ? "Uses ChatGPT sign-in. The local thread stays in desktop history."
          : "Runs automatically with the selected client.";
  };
  const prompt = field("Request", "prompt", "long", "", true);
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
  field("Preset", "preset", ["", ...Object.keys(profiles)]);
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
}
function savePreset() {
  form(
    "Save a preset",
    "Save preset",
    async ({ name, style, folder, ratio }) => {
      await api("presets", { name, value: { style, folder, ratio } });
      notify("Preset saved");
    },
  );
  field("Name", "name", null, "", true);
  field("Brand and style instructions", "style", "long");
  field("Aspect ratio", "ratio").placeholder = "16:9";
  field("Output folder", "folder").placeholder = "public/images";
}
function plan() {
  form("Plan images from a screenshot", "Create plan", async (data) => {
    const job = await api("asset_plan", data);
    selected = job.id;
    $("search").value = $("filter").value = "";
  });
  field("Project screenshot", "screenshot", null, "", true).placeholder =
    "screenshots/home.png";
  field("Send to", "target", ["chatgpt", "codex", "claude"], "chatgpt");
}
function tools() {
  form("Project tools", "Run", async (data) => {
    const result = await api(data.tool, JSON.parse(data.params));
    return JSON.stringify(result, null, 2);
  });
  const examples = {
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
  const shortcuts = el("div", "", "actions");
  shortcuts.append(
    button("New preset", savePreset),
    button("Plan from screenshot", plan),
    button("Compare on page", compare),
  );
  $("fields").append(shortcuts);
  const choice = field("Operation", "tool", Object.keys(examples), "presets");
  const params = field("Arguments · JSON", "params", "long", "", true);
  params.rows = 9;
  choice.onchange = () =>
    (params.value = JSON.stringify(examples[choice.value], null, 2));
  choice.onchange();
}
$("options").onclick = tools;
$("compose").onclick = () => compose().catch(notify);
function state(text) {
  return el("span", text, "state " + text);
}
function row(...nodes) {
  const r = el("div", "", "row");
  r.append(...nodes);
  return r;
}
function empty(title, text) {
  const empty = el("div", "", "empty");
  empty.append(
    el("i"),
    el("h1", title),
    el("p", text),
    button("Ask an agent", () => compose(), "primary"),
    button("Image batch", () => compose("", "", "", "image")),
    button("Research", () => compose("", "", "", "research")),
    button("New preset", savePreset),
  );
  $("detail").replaceChildren(empty);
}
async function download(job, index, name) {
  const url = URL.createObjectURL(await api("download", { job, index }));
  const link = el("a");
  link.download = name.split("/").pop();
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
function drawJob(job) {
  const pane = $("detail");
  pane.replaceChildren(
    row(el("code", "Thread " + job.thread.slice(0, 10)), state(job.state)),
    el(
      "h1",
      job.items.length > 1
        ? job.items.length +
            (job.items.every((i) => i.kind === "image") ? " images" : " tasks")
        : job.items[0].prompt.slice(0, 90),
    ),
  );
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
      action === "resume" && job.sample && job.state === "paused"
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
    button("Continue thread", () => compose(job.thread)),
    button("Copy thread ID", async () => {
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
    if (job.items.length > 1 || item.prompt.length > 90)
      article.append(el("p", item.prompt));
    if (item.attachments.length)
      article.append(el("small", item.attachments.join(" · ")));
    if (item.answer) article.append(el("pre", item.answer));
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
          compose(job.thread, "", "", "text", other),
        ),
      );
    }
    if (item.state === "done" && item.width) {
      const img = el("img");
      img.alt = item.output;
      article.append(img);
      api("preview", { job: job.id, index })
        .then((r) => (img.src = "data:image/png;base64," + r.png))
        .catch(notify);
      article.append(
        el("small", item.width + " × " + item.height + " · "),
        button("Edit with reference", () =>
          compose(job.thread, item.output, img.src),
        ),
      );
    }
    article.id = "item-" + index;
    if (item.output) article.append(el("p", item.output));
    if (item.state === "done" && item.output)
      article.append(
        button("Download", () => download(job.id, index, item.output)),
      );
    if (item.state === "done" && item.width)
      article.append(button("Compare on page", () => compare(item.output)));
    pane.append(article);
  });
}
let recent = [];
async function refresh() {
  const n = ++generation;
  const rows = await api("jobs", { limit: 150 });
  if (n !== generation) return;
  const filter = $("filter").value;
  recent = rows;
  const query = $("search").value.trim().toLowerCase();
  const visible = rows.filter(
    (j) =>
      [j.title, j.thread, j.id, ...j.targets]
        .join(" ")
        .toLowerCase()
        .includes(query) &&
      (!filter ||
        {
          Active: ["running", "queued", "pausing", "cancelling"],
          Waiting: ["paused", "failed", "waiting", "interrupted"],
          Finished: ["done", "cancelled"],
        }[filter].includes(j.state)),
  );
  if (!visible.some((j) => j.id === selected)) selected = visible[0]?.id || "";
  const stamp = JSON.stringify([selected, filter, query, rows]);
  if (stamp === revision) return;
  const job = selected ? await api("status", { job: selected }) : null;
  if (n !== generation) return;
  revision = stamp;
  $("queue").replaceChildren();
  for (const j of visible) {
    const node = button(
      "",
      () => {
        selected = j.id;
        return refresh();
      },
      "job" + (j.id === selected ? " selected" : ""),
    );
    node.append(
      el("p", j.title),
      row(
        el(
          "small",
          j.targets.join(" + ") + " · " + j.completed + "/" + j.count,
        ),
        state(j.state),
      ),
    );
    $("queue").append(node);
  }
  if (job) drawJob(job);
  else if (rows.length)
    empty(
      "No matching jobs",
      "Choose another filter to see the rest of your queue.",
    );
  else
    empty(
      "Start a handoff",
      "Ask Claude to review a file, send Codex a batch of images, or leave a request for another open client.",
    );
}
$("filter").onchange = () => refresh().catch(notify);
$("search").oninput = () => refresh().catch(notify);
document.documentElement.dataset.theme =
  localStorage.getItem("theme") || "light";
$("theme").onclick = () => {
  const next =
    document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  localStorage.setItem("theme", next);
};
api("workspace")
  .then((project) => {
    $("project").textContent = project.name;
    $("project").title = project.path;
    refresh().catch(notify);
    setInterval(() => {
      if (!document.hidden) refresh().catch(notify);
    }, 2500);
  })
  .catch(notify);
