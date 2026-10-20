// No browser is started. These checks cover navigation state and key routing only.
const assert = require("node:assert/strict");
const {createDeckState, keyAction} = require("../assets/runtime.js");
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
assert.equal(key("ArrowRight", "notes"), null);
assert.equal(key("Enter", "overview", false, true), null);
assert.equal(key("Escape", "notes"), "close");
assert.equal(key(" ", "", false, true), null);
assert.equal(key("n", "", true), null);
assert.equal(key("f", "", false, false, {metaKey: true}), null);
assert.equal(key("o", "", false, false, {ctrlKey: true}), null);
assert.equal(key(" ", "", false, false, {repeat: true}), null);
assert.equal(key(" ", "", false, false, {defaultPrevented: true}), null);
console.log("PASS: cue-before-page ordering, page bounds, cue reset, modal routing, input/control and modifier guards.");
