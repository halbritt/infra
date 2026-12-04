"use strict";
const source = document.getElementById("source");
const statusLine = document.getElementById("status");
const editor = document.getElementById("editor");
const edit = document.getElementById("edit");
edit.onclick = () => {
  editor.hidden = !editor.hidden;
  edit.setAttribute("aria-expanded", String(!editor.hidden));
  edit.textContent = editor.hidden ? "Edit source" : "Hide source";
  if (!editor.hidden) source.focus();
};

async function start() {
  const {React, createRoot, Renderer, openuiChatLibrary} = window.__OpenUI;
  const root = createRoot(document.getElementById("report"));
  function render() {
    statusLine.textContent = source.value.trim() ? "" : "Enter OpenUI source to preview a report.";
    root.render(React.createElement(Renderer, {
      library: openuiChatLibrary, response: source.value, publishObservability: false,
      onError: errors => {if (errors.length) statusLine.textContent = errors.map(e => e.message).join(" · ");},
    }));
  }
  document.getElementById("preview").onclick = render;
  const slug = new URLSearchParams(location.search).get("report") ?? "hull-review";
  if (!/^[a-z0-9][a-z0-9-]{0,79}$/.test(slug)) throw new Error("Invalid report name.");
  const response = await fetch("reports/" + slug + ".oui", {cache: "no-cache"});
  if (!response.ok) throw new Error("Could not load " + slug + " (HTTP " + response.status + ").");
  source.value = await response.text();
  render();
}
start().catch(error => {statusLine.textContent = error.message;});
