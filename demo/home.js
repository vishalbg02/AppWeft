"use strict";
const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const video = $("video");
if (matchMedia("(max-width:560px) and (orientation:portrait)").matches)
  video.poster = "launch/portrait.jpg";
function playAt(seconds) {
  // A first chapter click may precede metadata on mobile connections.
  video.onloadedmetadata = null;
  if (video.readyState) video.currentTime = seconds;
  else video.onloadedmetadata = () => { video.currentTime = seconds; };
  video.play().catch(() => video.focus());
  video.scrollIntoView({ block: "center" });
}
$("[data-play]").onclick = (event) => {
  event.preventDefault();
  playAt(0);
};
const chapters = $$("[data-at]");
for (const button of chapters) button.onclick = () => playAt(+button.dataset.at);
video.ontimeupdate = () => {
  const current = chapters.filter(b => +b.dataset.at <= video.currentTime).pop();
  chapters.forEach(b => b.setAttribute("aria-current", String(current === b)));
};

let price = 50, fixed = false;
function delivery(cart) {
  return (fixed ? cart >= 50 : cart > 50) ? 0 : 5;
}
function checkout() {
  const charge = delivery(price);
  const passed = [[49,5],[50,0],[51,0]].filter(([cart,expected]) => delivery(cart) === expected).length;
  for (const b of $$("[data-price]"))
    b.setAttribute("aria-pressed", String(price === +b.dataset.price));
  $("#fee").textContent = charge ? "Delivery +$5" : "Free delivery";
  $("#total").textContent = "$" + (price + charge);
  $("#expression").textContent = fixed ? "cart >= 50" : "cart > 50";
  $("#fix").textContent = fixed ? "Undo fix" : "Apply fix";
  $("#fix").setAttribute("aria-pressed", String(fixed));
  $("#verdict").textContent = passed === 3 ? "3/3 pass · All carts match the offer" : passed + "/3 pass · $50 is overcharged";
  $("#verdict").classList.toggle("ok", passed === 3);
}
for (const b of $$("[data-price]")) b.onclick = () => { price = +b.dataset.price; checkout(); };
$("#fix").onclick = () => { fixed = !fixed; checkout(); };

const setup = $("#setup-code");
const dashboard = setup.textContent;
const [runner, flag, packageSpec] = dashboard.split(" ");
const launcher = [runner, flag, packageSpec].join(" ");
const setupModes = {
  npm: {
    start: [dashboard, $("#setup-hint").textContent],
    tools: [launcher + " tools", "Expect 13 tools including routing. This checks the launcher without a model call."],
    config: [
      JSON.stringify({mcpServers: {appweft: {
        command: runner,
        args: [flag, packageSpec, "--project", "/absolute/path/to/project", "mcp"]
      }}}, null, 2),
      "Your client must be able to start npx. Replace the project path, using forward slashes on Windows. Merge the entry into mcpServers and restart the client."
    ]
  },
  pip: {
    start: ["python -m pip install --upgrade appweft", "Use an activated Python 3.11+ virtual environment. Then run appweft dashboard in your trusted project folder."],
    tools: ["appweft tools", "Keep the environment active. Expect 13 tools including routing. This check makes no model call."],
    config: ["appweft config", "Run in your trusted project with the environment active. Merge the printed entry into mcpServers and restart the client. The absolute paths work even if the client cannot find appweft on PATH. Keep the environment in place."]
  }
};
function updateSetup() {
  const pkg = $("[data-package][aria-pressed=true]").dataset.package;
  const step = $("[data-setup][aria-pressed=true]").dataset.setup;
  const [code, hint] = setupModes[pkg][step];
  setup.textContent = code;
  setup.nextElementSibling.textContent = "Copy";
  $("#setup-hint").textContent = hint;
}
for (const button of $$("#setup-options button")) button.onclick = () => {
  for (const peer of button.parentElement.children)
    peer.setAttribute("aria-pressed", String(peer === button));
  updateSetup();
};
$("#setup-options").hidden = false;

let agent = "codex";
const model = $("#model"), effort = $("#effort");
function command() {
  const prompt = agent === "claude" ? "Check the free shipping rule at USD 49, 50 and 51." : "Look for a boundary bug in the delivery fee.";
  const options = [model.value && "--model " + model.value, effort.value && "--effort " + effort.value].filter(Boolean);
  $("#ask").textContent = [launcher,"ask",agent,'"' + prompt + '"',"--attach shipping.py", ...options].join(" ");
}
function levels() {
  effort.disabled = model.value === "haiku";
  effort.replaceChildren(new Option("Default",""));
  if (!effort.disabled) {
    for (const value of ["low","medium","high"]) effort.add(new Option(value,value));
    if (model.value) effort.value = agent === "claude" ? "medium" : "low";
  }
  command();
}
function configure(name) {
  agent = name;
  for (const b of $$("[data-agent]")) b.setAttribute("aria-pressed",String(b.dataset.agent === agent));
  model.replaceChildren(new Option("Default",""));
  for (const value of agent === "claude" ? ["sonnet","opus","haiku"] : ["gpt-6.2-sol"])
    model.add(new Option(value,value));
  model.selectedIndex = 1;
  $("#availability").textContent = "Examples from the paper shop. Check your own options with " + launcher + " models " + agent + ". Run inside the extracted folder. With pip, replace " + launcher + " with appweft. This page only previews commands.";
  levels();
}
model.onchange = levels;
effort.onchange = command;
for (const b of $$("[data-agent]")) b.onclick = () => configure(b.dataset.agent);
configure(agent);
for (const b of $$(".command button")) {
  b.onclick = async () => {
    const code = b.previousElementSibling;
    try {
      await navigator.clipboard.writeText(code.textContent);
      b.textContent = "Copied";
    } catch {
      window.getSelection().selectAllChildren(code);
      b.textContent = "Selected";
    }
    setTimeout(() => { b.textContent = "Copy"; },2000);
  };
}
