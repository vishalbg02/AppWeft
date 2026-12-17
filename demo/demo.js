// No project access. Only load the four bundled images, never a visitor-supplied URL.
window.weftSample = (() => {
  const assets = ["fox.png", "crab.png", "pear.png", "boat.png"];
  const profiles = new Map([
    [
      "Paper studio",
      {
        style: "Folded paper, soft daylight, mint background",
        folder: "art",
        ratio: "1:1",
      },
    ],
  ]);
  const start = Date.now() / 1000;
  const jobs = [];
  function make(id, thread, age, items) {
    const j = {
      id,
      thread,
      state: "done",
      items: items.map((i) => ({
        state: "done",
        attachments: [],
        output: "",
        kind: "text",
        ...i,
      })),
      updated: start - age,
      error: "",
    };
    jobs.push(j);
    return j;
  }
  const art = (prompt, idx, size) => ({
    target: "chatgpt",
    kind: "image",
    prompt,
    output: "art/" + assets[idx],
    asset: idx,
    width: 1254,
    height: 1254,
    size,
  });
  make("review", "paper-collection", 160, [
    {
      target: "claude",
      prompt: "Review the new icons for the homepage",
      attachments: ["art/fox.png", "art/crab.png"],
      answer:
        "The orange fox and red crab share a mint background. Keep the two images square so the ears and claws stay in frame.",
    },
  ]);
  make("paper", "paper-collection", 480, [
    art("Create a matching set of origami animals", 0, 1413240),
    art("Use the fox as a style reference for a red origami crab.", 1, 1672868),
  ]);
  make("research", "accessibility", 1500, [
    {
      target: "codex",
      kind: "research",
      prompt: "Find guidance on writing image descriptions",
      answer:
        "Use the W3C image decision tree to decide when an image needs alternative text.\nhttps://www.w3.org/WAI/tutorials/images/decision-tree/",
    },
  ]);
  make("pear", "fruit", 3200, [
    art("Generate a yellow paper pear for the product page", 2, 1651415),
  ]);
  make("accessibility", "accessibility", 7000, [
    {
      target: "claude",
      prompt: "Draft alt text for the new illustrations",
      answer:
        "A folded yellow pear with a green leaf.\nAn orange paper fox sitting upright.\nA red origami crab with raised claws.",
    },
  ]);
  make("boat", "nautical", 8800, [
    art("Create the sailboat illustration", 3, 1468087),
  ]);
  function summary(j) {
    return {
      ...j,
      items: undefined,
      title: j.items[0].prompt,
      kind: j.items[0].kind,
      targets: [...new Set(j.items.map((i) => i.target))],
      count: j.items.length,
      completed: j.items.filter((i) => i.state === "done").length,
      files: j.items.flatMap((i, index) =>
        i.output && i.state === "done"
          ? [
              {
                index,
                name: i.output,
                width: i.width,
                height: i.height,
                size: i.size,
              },
            ]
          : [],
      ),
    };
  }
  function finish(j) {
    j.state = "running";
    j.updated = Date.now() / 1000;
    const i = j.items.find((x) => x.state !== "done");
    if (!i) j.state = "done";
    else if (i.kind === "inbox") j.state = "waiting";
    else {
      i.state = "done";
      if (i.kind === "image") {
        const idx = Math.max(
          0,
          assets.findIndex((a) =>
            i.prompt.toLowerCase().includes(a.split(".")[0]),
          ),
        );
        Object.assign(i, {
          width: 1254,
          height: 1254,
          asset: idx,
          answer:
            "Sample output from a previous run. No new image was generated.",
        });
      } else {
        i.answer =
          "Sample reply · No model call\n\n" +
          (i.target === "claude"
            ? "I’d keep both illustrations square and check their crops on mobile."
            : "Use a consistent background and lighting across the set. Save each icon separately, then ask Claude to review the results.");
      }
      j.state =
        j.sample && j.items.length > 1 && j.items[0] === i
          ? "paused"
          : "running";
      if (j.state === "running") finish(j);
    }
  }
  return async (tool, p) => {
    if (tool === "workspace")
      return { name: "Paper Studio", path: "Sample workspace" };
    if (tool === "overview" || tool === "jobs") return jobs.map(summary);
    if (tool === "routing") return {
      models: [{ id: p.target === "claude" ? "sonnet" : "sample-model", default: true,
        efforts: ["low", "medium", "high"] }],
      usage: p.include_usage ? { allowed: true, windows: [
        { minutes: 300, remaining: 72 }, { minutes: 10080, remaining: 48 },
      ] } : null,
    };
    if (tool === "presets") {
      if (p.name && p.value) profiles.set(p.name, p.value);
      return Object.fromEntries(profiles);
    }
    if (tool === "review" || tool === "attachment" || tool === "export")
      throw Error(
        "This action needs a local project. Install App Weft to use it.",
      );
    if (["submit", "ask_claude", "ask_chatgpt", "asset_plan"].includes(tool)) {
      const id = crypto.randomUUID(),
        tasks =
          tool === "submit"
            ? p.tasks
            : [
                {
                  target: tool === "ask_claude" ? "claude" : "chatgpt",
                  model: p.model, effort: p.effort, min_remaining: p.min_remaining,
                  prompt: p.prompt || "Plan images for the homepage",
                },
              ];
      if (
        !Array.isArray(tasks) ||
        !tasks.length ||
        tasks.length > 100 ||
        tasks.some((t) => typeof t?.prompt !== "string" || !t.prompt.trim())
      )
        throw Error("Enter between 1 and 100 requests.");
      const folder = profiles.get(p.preset)?.folder;
      const items = tasks.map((t) => ({
        target: ["claude", "codex", "chatgpt"].includes(t.target)
          ? t.target
          : "codex",
        kind: ["text", "image", "inbox", "research"].includes(t.kind)
          ? t.kind
          : "text",
        prompt: t.prompt,
        model: t.model,
        effort: t.effort,
        min_remaining: t.min_remaining,
        attachments: Array.isArray(t.attachments) ? t.attachments : [],
        output: t.output
          ? [folder, String(t.output)].filter(Boolean).join("/")
          : "",
        state: "pending",
      }));
      const j = {
        id,
        thread: p.thread || id,
        items,
        sample: !!p.sample,
        error: "",
      };
      jobs.unshift(j);
      finish(j);
      return summary(j);
    }
    const j = jobs.find((x) => x.id === p.job);
    if (!j) throw Error("Choose an example job first.");
    const i = j.items[p.index || 0];
    if (tool === "status") return j;
    if (tool === "control") {
      if (p.action === "cancel") j.state = "cancelled";
      else if (
        p.action === "resume" &&
        ["paused", "cancelled"].includes(j.state)
      )
        finish(j);
      else if (p.action === "reply" && j.state === "waiting") {
        Object.assign(
          j.items.find((x) => x.state === "pending"),
          { answer: p.answer, state: "done" },
        );
        finish(j);
      } else
        throw Error("This action is unavailable for the selected example.");
      j.updated = Date.now() / 1000;
      return summary(j);
    }
    if (!i) throw Error("Choose a valid item.");
    if (tool === "preview") return { src: assets[i.asset] };
    if (tool === "download")
      return i.width
        ? (await fetch(assets[i.asset])).blob()
        : new Blob([i.answer], { type: "text/plain" });
    throw Error("This action needs a local installation.");
  };
})();
