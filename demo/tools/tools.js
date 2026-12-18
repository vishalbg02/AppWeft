"use strict";
const filter = document.querySelector("#filter");
const sections = [...document.querySelectorAll("section")];
const links = [...document.querySelectorAll("nav a")];
function search() {
  const query = filter.value.toLowerCase().trim();
  const exact = sections.some(section => section.id === query);
  let count = 0;
  sections.forEach((section, i) => {
    const match = exact ? section.id === query : section.textContent.toLowerCase().includes(query);
    links[i].hidden = section.hidden = !match;
    if (match) count++;
    if (links[i].hash === location.hash) links[i].setAttribute("aria-current", "location");
    else links[i].removeAttribute("aria-current");
  });
  document.querySelector("#matches").textContent = count + (count === 1 ? " tool" : " tools");
  document.querySelector("#empty").hidden = count !== 0;
}
function reveal() {
  const selected = document.getElementById(location.hash.slice(1));
  if (selected?.matches("section") && selected.hidden) {
    filter.value = "";
    search();
    selected.scrollIntoView();
  } else search();
}
filter.addEventListener("input", search);
window.addEventListener("hashchange", reveal);
for (const link of document.querySelectorAll(".paths a")) link.onclick = () => {
  filter.value = "";
  search();
};
for (const button of document.querySelectorAll("section button")) {
  button.hidden = false;
  button.onclick = async () => {
    const code = button.closest("section").querySelector("pre");
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = "Copied";
    } catch {
      window.getSelection().selectAllChildren(code);
      button.textContent = "Selected";
    }
    setTimeout(() => { button.textContent = "Copy JSON"; }, 1800);
  };
}
reveal();
