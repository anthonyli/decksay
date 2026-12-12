// No browser is started. The DOM harness checks integration, not visual layout.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const {createDeckState, keyAction, viewportLayout} = require("../assets/runtime.js");
for (const [width, height] of [[1920,1080],[1440,900],[1024,768],[2560,1080],[390,844]]) {
  for (const mode of ["contain", "responsive"]) {
    const fit = viewportLayout(width,height,1600,900,mode);
    assert.ok(fit.canvasWidth >= 1600 - 1e-6 && fit.canvasHeight >= 900 - 1e-6);
    assert.ok(Math.abs(fit.stageWidth / fit.canvasWidth - fit.stageHeight / fit.canvasHeight) < 1e-6,
      "A single scale preserves text, logos and diagram proportions");
    if (mode === "responsive") {
      assert.ok(Math.abs(fit.stageWidth - width) < 1e-6 && Math.abs(fit.stageHeight - height) < 1e-6,
        "Responsive canvas reaches all viewport edges");
    } else assert.equal(fit.canvasWidth / fit.canvasHeight, 1600/900);
  }
}
assert.equal(viewportLayout(0,900,1600,900),null);
assert.equal(viewportLayout(NaN,900,1600,900),null);
const state = createDeckState([
  {cues: ["问题", "要点"]}, {cues: []}, {cues: ["收束"]},
]);
assert.equal(state.advance(), "cue");
assert.equal(state.current, 0);
assert.equal(state.cue, "问题");
assert.equal(state.advance(), "cue");
assert.equal(state.current, 0);
assert.equal(state.shown, 2);
assert.equal(state.advance(), "slide");
assert.equal(state.current, 1);
assert.equal(state.cue, "");
assert.equal(state.advance(), "slide");
assert.equal(state.current, 2);
assert.equal(state.advance(), "cue");
assert.equal(state.advance(), "end");
assert.equal(state.current, 2);
state.go(0);
assert.equal(state.shown, 0);
assert.equal(state.cue, "");
state.go(-100);
assert.equal(state.current, 0);
state.go(Infinity);
assert.equal(state.current, 0);
state.go(100);
assert.equal(state.current, 2);
assert.throws(() => createDeckState([]));

const key = (k, panel = "", edit = false, native = false, extras = {}) =>
  keyAction({key: k, ...extras}, panel, edit, native);
assert.equal(key(" "), "advance");
assert.equal(key("ArrowLeft"), "prev");
assert.equal(key("ArrowRight"), "next");
assert.equal(key("F"), "fullscreen");
assert.equal(key("O"), "overview");
assert.equal(key("N"), "notes");
assert.equal(key("ArrowRight", "overview"), "gallery-next");
assert.equal(key(" ", "overview"), null);
assert.equal(key(" ", "notes"), null);
assert.equal(key("ArrowRight", "notes"), "next");
assert.equal(key("ArrowLeft", "notes"), "prev");
assert.equal(key("PageDown", "notes"), "next");
assert.equal(key("ArrowRight", "notes", true), null);
assert.equal(key(" ", "notes", false, true), null);
assert.equal(key("Enter", "notes", false, true), null);
assert.equal(key("ArrowRight", "notes", false, true), null);
assert.equal(key("Enter", "overview", false, true), null);
assert.equal(key("Escape", "notes"), "close");
assert.equal(key(" ", "", false, true), null);
assert.equal(key("n", "", true), null);
assert.equal(key("f", "", false, false, {metaKey: true}), null);
assert.equal(key("o", "", false, false, {ctrlKey: true}), null);
assert.equal(key(" ", "", false, false, {repeat: true}), null);
assert.equal(key(" ", "", false, false, {defaultPrevented: true}), null);
console.log("PASS: cue-before-page ordering, page bounds, cue reset, modal routing, input/control and modifier guards.");

// Use the real shell's IDs so removed controls cannot be silently provided by mocks.
// An optional built HTML path also exercises the initializer/build output.
async function checkDOM() {
  const html = fs.readFileSync(process.argv[2] || path.join(__dirname, "../assets/shell.html"), "utf8");
  const rawManifest = html.match(/<script id="deck-manifest"[^>]*>([\s\S]*?)<\/script>/)[1];
  const data = rawManifest.includes("{{MANIFEST}}")
    ? {title: "演示", width: 1600, height: 900,
      slides: [{id: "one", title: "第一页", notes: "完整备注", cues: ["提示一", "提示二"]},
        ...Array.from({length: 6}, (_, i) => ({id: "s" + i, title: "第" + (i+2) + "页", notes: "", cues: []}))]}
    : JSON.parse(rawManifest);
  const elements = new Map(), events = {}, windowEvents = {};
  let bounds = {width: 1920, height: 1080};
  let document;
  class Element {
    constructor() {
      this.style = {setProperty(name, value) { this[name] = value; }};
      this.dataset = {}; this.children = []; this.attributes = [];
      this.open = false; this.isConnected = true; this.clientWidth = 390; this.clientHeight = 800;
    }
    setAttribute(name, value) { this[name] = value; }
    removeAttribute() {}
    matches() { return false; }
    querySelectorAll() { return []; }
    querySelector() { return this.children.find(child => child.dataset.selected === "true"); }
    getBoundingClientRect() { return bounds; }
    contains(child) { return this.children.includes(child); }
    append(...children) { this.children.push(...children); }
    replaceChildren() { this.children = []; }
    cloneNode() { return new Element(); }
    addEventListener() {}
    showModal() { this.open = true; }
    close() { this.open = false; }
    focus() { document.activeElement = this; }
  }
  for (const [, id] of html.matchAll(/\bid="([^"]+)"/g)) elements.set(id, new Element());
  for (const id of ["toolbar", "position", "prev", "next", "cue-count", "next-title",
    "open-overview", "open-notes", "fullscreen"]) assert.equal(elements.has(id), false, id);
  const get = id => elements.get(id);
  assert.match(html, /<aside\b[^>]*\bid="notes"/, "Notes use a non-modal bottom panel");
  get("notes").dataset.open = "false";
  get("notes").inert = true;
  get("notes").showModal = () => { throw new Error("Notes must not open a modal"); };
  get("deck-manifest").textContent = JSON.stringify(data);
  get("deck").children = data.slides.map(() => new Element());
  document = {
    getElementById: id => get(id) || null,
    querySelectorAll: () => [],
    createElement: () => new Element(),
    addEventListener: (name, handler) => { events[name] = handler; },
    activeElement: new Element(),
    documentElement: {requestFullscreen: async () => { document.fullscreenElement = true; }},
    exitFullscreen: async () => { document.fullscreenElement = null; },
  };
  let preparedPreviews = 0;
  const context = {document, window: {innerHeight: 1080,
    DeckSayLayout: {preparePreview() { preparedPreviews++; }},
    addEventListener: (name, handler) => { windowEvents[name] = handler; }},
    history: {replaceState() {}}, location: {hash: ""},
    performance: {now: () => 0}, setTimeout, clearTimeout};
  const runtime = process.argv[2] ? html.match(/<script>([\s\S]*?)<\/script>/)[1]
    : fs.readFileSync(path.join(__dirname, "../assets/runtime.js"), "utf8");
  vm.runInNewContext(runtime, context);
  const press = key => events.keydown({key, composedPath: () => [], preventDefault() {}});
  const current = () => get("deck").children.findIndex(slide => !slide.hidden);
  assert.equal(current(), 0);
  assert.equal(get("cue").hidden, true);
  for (const cue of data.slides[0].cues) {
    press(" ");
    assert.equal(current(), 0);
    assert.equal(get("cue").textContent, cue);
    assert.equal(get("cue").hidden, false);
  }
  press(" ");
  assert.equal(current(), 1);
  press("ArrowLeft");
  assert.equal(current(), 0);
  assert.equal(get("cue").hidden, true);
  const originalFocus = document.activeElement;
  if (data.slides[0].cues.length) press(" ");
  const cueBeforeNotes = get("cue").textContent;
  press("n");
  assert.equal(get("notes").dataset.open, "true");
  assert.equal(get("notes").inert, false);
  assert.equal(get("notes")["aria-hidden"], "false");
  assert.equal(document.activeElement, get("notes-body"), "Long notes can scroll from the keyboard");
  assert.equal(get("cue").hidden, true);
  assert.equal(get("notes-body").textContent, data.slides[0].notes || "本页没有讲述备注。");
  assert.equal(get("notes-count").textContent, "1 / " + data.slides.length);
  assert.equal(get("notes-prev").disabled, true);
  assert.equal(get("notes-next").disabled, false);
  press(" ");
  assert.equal(current(), 0, "Space does not advance behind notes");
  press("n");
  assert.equal(document.activeElement, originalFocus, "Closing notes restores focus");
  assert.equal(get("cue").textContent, cueBeforeNotes);
  assert.equal(get("cue").hidden, !cueBeforeNotes);
  press("o");
  assert.equal(get("cue").hidden, true, "The overview hides the active cue");
  press("Escape");
  assert.equal(get("cue").hidden, !cueBeforeNotes, "Canceling the overview restores the cue");
  press("n");
  get("notes-body").scrollTop = 200;
  press("ArrowRight");
  assert.equal(current(), 1, "Notes remain open while navigating");
  assert.equal(get("notes").dataset.open, "true");
  assert.equal(get("notes-title").textContent, data.slides[1].title);
  assert.equal(get("notes-body").textContent, data.slides[1].notes || "本页没有讲述备注。");
  assert.equal(get("notes-body").scrollTop, 0);
  get("notes-prev").onclick();
  assert.equal(current(), 0);
  get("notes-next").onclick();
  assert.equal(current(), 1);
  assert.equal(get("notes-count").textContent, "2 / " + data.slides.length);
  press("ArrowLeft");
  press("n");
  assert.equal(get("notes").dataset.open, "false");
  assert.equal(get("notes").inert, true);
  assert.equal(get("notes")["aria-hidden"], "true");
  press("n");
  press("o");
  assert.equal(get("notes").dataset.open, "false", "Overview replaces notes");
  assert.equal(get("overview").open, true);
  const cards = () => get("gallery").children;
  const selected = () => cards().find(child => child.dataset.selected === "true");
  assert.equal(get("overview-count").textContent, data.slides.length + " 页");
  assert.equal(cards().length, Math.min(5, data.slides.length));
  assert.equal(selected(), cards()[0], "No empty slots above the first slide");
  assert.equal(document.activeElement, selected(), "Enter activates the selected preview on open");
  assert.equal(selected()["aria-current"], "page");
  const [thumb, label] = selected().children;
  assert.equal(thumb.className, "thumb");
  assert.equal(label.children[1].textContent, data.slides[0].title, "Title is separate from the thumbnail");
  assert.ok(preparedPreviews > 0, "Preview layout hook runs after cloning");
  press("End");
  assert.equal(selected(), cards()[cards().length - 1], "No empty slots after the last slide");
  assert.equal(get("gallery-next").disabled, true);
  for (const [height, count] of [[620, 3], [320, 1], [1080, 5]]) {
    context.window.innerHeight = height;
    windowEvents.resize();
    assert.equal(cards().length, Math.min(count, data.slides.length));
    assert.equal(document.activeElement, selected(), "Resize preserves gallery focus");
  }
  press("Home");
  const last = cards().length - 1;
  cards()[last].onclick();
  assert.equal(selected().title, data.slides[last].title);
  assert.equal(current(), 0, "Previewing a slide does not navigate");
  get("gallery-go").onclick();
  assert.equal(current(), last);
  assert.equal(document.activeElement, originalFocus);
  press("Home");
  press("o");
  press("ArrowRight");
  assert.equal(current(), 0);
  selected().onclick();
  assert.equal(current(), 1);
  assert.equal(get("overview").open, false);
  press("o"); press("ArrowLeft"); press("Enter");
  assert.equal(current(), 0);
  assert.equal(get("overview").open, false);
  press("o"); press("o");
  assert.equal(get("overview").open, false);
  press("n"); press("Escape");
  assert.equal(get("notes").dataset.open, "false");
  press("n"); press("n"); press("n");
  assert.equal(get("notes").dataset.open, "true", "Rapid toggles keep the last requested state");
  press("Escape");
  press("f");
  await Promise.resolve();
  assert.equal(document.fullscreenElement, true);
  press("f");
  await Promise.resolve();
  assert.equal(document.fullscreenElement, null);

  for (const [width, height] of [[1920,1080], [1024,768], [2560,1080], [390,844], [800,300]]) {
    bounds = {width, height};
    windowEvents.resize();
    const w = parseFloat(get("stage").style.width), h = parseFloat(get("stage").style.height);
    const scale = Number(get("deck").style.transform.match(/scale\(([^)]+)\)/)[1]);
    assert.ok(w <= width + 1e-6 && h <= height + 1e-6, "Complete slide fits viewport");
    if (data.viewport === "responsive") {
      assert.ok(Math.abs(w-width)<1e-6 && Math.abs(h-height)<1e-6, "Responsive stage fills both axes");
    } else assert.ok(Math.abs(w / h - data.width / data.height) < 1e-6, "Fixed canvas aspect ratio preserved");
    assert.ok(Math.abs(w - width) < 1e-6 || Math.abs(h - height) < 1e-6, "Full available viewport used");
    const cw = parseFloat(get("deck").style.width), ch = parseFloat(get("deck").style.height);
    assert.ok(Math.abs(w-cw*scale)<1e-6 && Math.abs(h-ch*scale)<1e-6);
    events.fullscreenchange();
    assert.equal(parseFloat(get("stage").style.width),w,"Fullscreen events refit the same viewport");
  }
  console.log("PASS: bottom notes panel, navigation/focus/cue restoration, rapid toggles, F/O/N/Esc integration, viewport sizing, fullscreen refit and uniform scaling across five viewport ratios.");
}
checkDOM().catch(error => { console.error(error); process.exitCode = 1; });
