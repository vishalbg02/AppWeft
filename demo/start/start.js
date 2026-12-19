"use strict";
const byId = id => document.getElementById(id);
const { version } = document.body.dataset;
const project = "https://github.com/vishalbg02/AppWeft";
const names = {claude: "Claude Code", codex: "Codex"};
const routes = {both: ["claude", "codex"], reverse: ["codex", "claude"],
                claude: ["claude"], codex: ["codex"]};
const question = "Free delivery starts at INR 500. The code gives free delivery only above 500. Explain the bug and write the expected results at 499, 500 and 501.";
const check = "Check the attached answer against the rule that free delivery starts at INR 500. Give the corrected comparison and three boundary tests at 499, 500 and 501.";
const privacy = "Selected text and files go to the provider. Your account limits apply.";
function element(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}
function step(title, text, command) {
  const item = document.createElement("li");
  item.append(element("h3", title), element("p", text));
  if (command) {
    const block = document.createElement("div");
    block.className = "command";
    const code = element("code", command);
    const button = element("button", "Copy");
    button.setAttribute("aria-label", "Copy · " + title);
    button.onclick = async () => {
      try {
        await navigator.clipboard.writeText(command);
        button.textContent = "Copied";
        byId("notice").textContent = "Copied " + title;
        setTimeout(() => { button.textContent = "Copy"; }, 2000);
      } catch {
        const range = document.createRange();
        range.selectNodeContents(code);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        button.textContent = "Selected";
        byId("notice").textContent = "Copy the selected text using your keyboard.";
      }
    };
    block.append(code, button);
    item.append(block);
  }
  byId("steps").append(item);
  return item;
}
function link(parent, label, href) {
  const a = element("a", label);
  a.href = href;
  parent.append(a);
}
function render() {
  const platform = byId("platform").value;
  const win = platform === "win";
  const intel = platform === "intel";
  const method = byId("method");
  for (const option of method.options) {
    option.disabled = intel && ["node", "desktop"].includes(option.value);
  }
  if (method.selectedOptions[0].disabled) method.value = "python";
  const route = byId("route").value;
  const [first, second] = routes[route];
  byId("skip").hidden = method.value === "installed";
  byId("skip").href = "?method=installed&route=" + route + "#guide";
  const terminal = win ? "PowerShell" : "Terminal";
  const source = names[first];
  const dashboardName = target => target === "codex" ? "ChatGPT Desktop (local Codex)" : names[target];
  const prompts = second ? "two requests" : "one request";
  byId("heading").textContent = second ? source + " → " + names[second] : "Run with " + source;
  byId("signin").textContent = "Sign in to " + (second ? "both clients" : source) +
    " in the CLI or desktop app. Use Claude’s Code tab or local Codex. Ordinary Chat, Work and Cowork are separate.";
  byId("steps").replaceChildren();
  byId("notice").textContent = "";
  if (method.value === "desktop") {
    const file = "App-Weft-" + version + (win ? "-Windows-amd64.zip" : "-macOS-arm64.zip");
    byId("prepare").textContent = "Create an empty project folder. The ZIP includes Python. Keep the extracted app separate from your project.";
    const download = step("Verify the download", "These builds are unsigned. Check the ZIP against SHA256SUMS before opening it.");
    link(download, "Download " + (win ? "Windows" : "macOS") + " ZIP ↓", project + "/releases/download/v" + version + "/" + file);
    link(download, "How to verify ↗", project + "#portable-builds");
    step("Open setup", win ? "Select Extract All, then open appweft.exe in the extracted folder." :
         "Unzip the download and open Terminal in the folder containing the appweft executable.", win ? "" : "./appweft");
    step("Choose your project", "Paste the path to your empty folder. Press Enter to skip client registration for this dashboard trial. Keep setup running and open the dashboard it provides.");
    step("Ask " + source, "Click Ask an agent, then choose " + dashboardName(first) + ". Set Save response as to " + (second ? "policy.md" : "tests.md") + ". " + privacy, question);
    if (second) step("Check with " + names[second], "After policy.md appears, choose " + dashboardName(second) + " for a new request. Enter policy.md under Project files and set Save response as to tests.md.", check);
    byId("support").textContent = "Keep the whole extracted folder together. If a client is missing, sign in and reopen setup.";
    return;
  }
  const pip = method.value === "python";
  const installed = method.value === "installed";
  const bin = win ? ".\\.venv\\Scripts\\" : "./.venv/bin/";
  const cli = installed ? "appweft" : pip ? bin + (win ? "appweft.exe" : "appweft") : "npx --yes appweft@" + version;
  byId("prepare").textContent = "Open " + terminal + " in a new, empty project folder. Run each step there. This exercise makes " + prompts + " after the tool and sign-in checks.";
  if (pip) {
    step("Create a virtual environment", "Use Python 3.11 or newer. No activation is needed.", (win ? "py -3" : "python3") + " -m venv .venv");
    step("Install from PyPI", "This installs App Weft and its dependencies inside .venv.", bin + (win ? "python.exe" : "python") + " -m pip install appweft==" + version);
  }
  const prerequisite = installed ? "Use a terminal where appweft is on PATH. If you used pip in a virtual environment, activate it first. " :
    pip ? "" : "Node 20+ downloads the launcher and native package on first use. ";
  step("Check the tools", prerequisite + "Look for 13 tools including routing and status. No model request.", cli + " tools");
  step("Check your sign-in", "Look for authenticated = true under " + (second ? "both clients" : first) + ". Fix sign-in or installation errors for the selected clients before continuing. Keep this output private.", cli + " doctor");
  function ask(target, prompt, output, attach) {
    return cli + " ask " + target + ' "' + prompt + '"' + (attach ? " --attach policy.md" : "") + " --output " + output + " --key first-" + target + "-" + output.split(".")[0];
  }
  const output = second ? "policy.md" : "tests.md";
  step("Ask " + source, privacy + " Wait for " + output + " to appear and read it.", ask(first, question, output, false));
  if (second) step("Check with " + names[second], "This sends policy.md to the second assistant. Compare tests.md with policy.md.", ask(second, check, "tests.md", true));
  step("Inspect the result", "Check for completed jobs and saved files. To try a different route, start in another empty folder. Reusing the same key retrieves the original job.", cli + " overview");
  byId("support").textContent = "If a request times out, use " + cli + " wait JOB_ID with the job ID printed in your terminal. For edited prompts, use a new key and output path.";
}
byId("skip").addEventListener("click", event => {
  event.preventDefault();
  byId("method").value = "installed";
  render();
  byId("method").focus();
  byId("guide").scrollIntoView();
});
for (const field of document.querySelectorAll("select")) field.addEventListener("change", render);
if (navigator.platform.startsWith("Win")) byId("platform").value = "win";
const params = new URLSearchParams(location.search);
for (const id of ["method", "route"]) {
  const field = byId(id);
  if ([...field.options].some(option => option.value === params.get(id))) field.value = params.get(id);
}
render();
byId("guide").hidden = false;
