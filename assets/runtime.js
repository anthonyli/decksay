/* Standalone presentation controls. No editor or external service dependencies. */
(function () {
  "use strict";
  function createDeckState(slides) {
    if (!Array.isArray(slides) || !slides.length) throw new Error("A deck needs slides");
    let current = 0, shown = 0;
    return {
      get current() { return current; },
      get shown() { return shown; },
      get cue() { return shown ? slides[current].cues[shown - 1] : ""; },
      go(index) {
        if (!Number.isFinite(index)) return false;
        const next = Math.max(0, Math.min(slides.length - 1, Math.trunc(index)));
        if (next === current) return false;
        current = next; shown = 0;
        return true;
      },
      advance() {
        if (shown < (slides[current].cues || []).length) { shown++; return "cue"; }
        return this.go(current + 1) ? "slide" : "end";
      },
    };
  }

  function keyAction(event, panel, editable, nativeControl) {
    if (event.defaultPrevented || event.repeat || event.ctrlKey || event.metaKey || event.altKey || editable) return null;
    const key = event.key.toLowerCase();
    if (key === "escape") return "close";
    if (key === "o") return "overview";
    if (key === "n") return "notes";
    if (key === "f") return "fullscreen";
    if (panel === "notes" && !["arrowleft", "arrowright", "pageup", "pagedown", "home", "end"].includes(key)) return null;
    if (panel === "overview") {
      if (["arrowup", "arrowleft", "pageup"].includes(key)) return "gallery-prev";
      if (["arrowdown", "arrowright", "pagedown"].includes(key)) return "gallery-next";
      if (key === "home" || key === "end") return "gallery-" + key;
      if (key === "enter" && !nativeControl) return "gallery-go";
      return null;
    }
    if (nativeControl) return null;
    if (key === " ") return "advance";
    if (key === "arrowright" || key === "pagedown") return "next";
    if (key === "arrowleft" || key === "pageup") return "prev";
    if (key === "home") return "home";
    if (key === "end") return "end";
    return null;
  }
  function viewportLayout(width, height, baseWidth, baseHeight, mode = "contain") {
    if (![width, height, baseWidth, baseHeight].every(n => Number.isFinite(n) && n > 0)) return null;
    const scale = Math.min(width / baseWidth, height / baseHeight);
    const canvasWidth = mode === "responsive" ? width / scale : baseWidth;
    const canvasHeight = mode === "responsive" ? height / scale : baseHeight;
    return {scale, canvasWidth, canvasHeight,
      stageWidth: canvasWidth * scale, stageHeight: canvasHeight * scale};
  }
  if (typeof module !== "undefined" && module.exports) module.exports = {createDeckState, keyAction, viewportLayout};
  if (typeof document === "undefined") return;

  const byId = id => document.getElementById(id);
  const data = JSON.parse(byId("deck-manifest").textContent);
  const slides = Array.from(byId("deck").children);
  const state = createDeckState(data.slides);
  const overview = byId("overview"), notes = byId("notes"), gallery = byId("gallery");
  let selected = 0, previousFocus = null, statusTimer, wheelAt = -Infinity;

  function notesOpen() { return notes.dataset.open === "true"; }
  function panel() { return overview.open ? "overview" : notesOpen() ? "notes" : ""; }
  function resize() {
    const bounds = byId("viewport").getBoundingClientRect();
    const layout = viewportLayout(bounds.width, bounds.height, data.width, data.height, data.viewport);
    if (!layout) return;
    byId("stage").style.width = layout.stageWidth + "px";
    byId("stage").style.height = layout.stageHeight + "px";
    byId("deck").style.width = layout.canvasWidth + "px";
    byId("deck").style.height = layout.canvasHeight + "px";
    byId("deck").style.transform = `scale(${layout.scale})`;
    if (overview.open) renderGallery();
  }
  function render(updateHash = true) {
    slides.forEach((slide, i) => {
      slide.hidden = i !== state.current;
      slide.inert = slide.hidden;
      slide.setAttribute("aria-hidden", String(slide.hidden));
      if (slide.hidden) slide.querySelectorAll("audio,video").forEach(media => media.pause());
    });
    const item = data.slides[state.current];
    byId("cue").textContent = state.cue;
    byId("cue").hidden = !state.cue || !!panel();
    byId("cue").scrollTop = 0;
    byId("notes-title").textContent = item.title;
    byId("notes-title").title = item.title;
    byId("notes-count").textContent = `${state.current + 1} / ${slides.length}`;
    byId("notes-prev").disabled = state.current === 0;
    byId("notes-next").disabled = state.current === slides.length - 1;
    byId("notes-body").textContent = item.notes || "本页没有讲述备注。";
    byId("notes-body").scrollTop = 0;
    document.title = `${item.title} · ${data.title}`;
    if (updateHash) {
      try { history.replaceState(null, "", "#slide-" + item.id); } catch (_) { /* Local-file hosts can restrict history. */ }
    }
  }
  function setNotesOpen(open) {
    notes.dataset.open = String(open);
    notes.inert = !open;
    notes.setAttribute("aria-hidden", String(!open));
    byId("cue").hidden = !state.cue || open;
  }
  function closePanels(restore = true) {
    if (overview.open) overview.close();
    setNotesOpen(false);
    if (restore && previousFocus?.isConnected) previousFocus.focus();
  }
  function toggle(target) {
    if (target === notes ? notesOpen() : target.open) { closePanels(); return; }
    if (!panel()) previousFocus = document.activeElement;
    closePanels(false);
    if (target === notes) {
      setNotesOpen(true);
      byId("notes-body").scrollTop = 0;
      byId("notes-body").focus({preventScroll: true});
    } else {
      byId("cue").hidden = true;
      byId("overview-count").textContent = slides.length + " 页";
      target.showModal();
      selected = state.current; renderGallery(true);
    }
  }
  function preview(index) {
    const clone = slides[index].cloneNode(true);
    clone.hidden = false; clone.inert = true; clone.setAttribute("aria-hidden", "true");
    clone.querySelectorAll("script,.note,audio,video,iframe").forEach(el => el.remove());
    const nodes = [clone, ...clone.querySelectorAll("*")], ids = new Map();
    nodes.forEach(el => {
      if (el.id) { const newId = `preview-${index}-${el.id}`; ids.set(el.id, newId); el.id = newId; }
      Array.from(el.attributes).forEach(attr => { if (/^on/i.test(attr.name)) el.removeAttribute(attr.name); });
      el.removeAttribute("autofocus");
      if (el.matches("a,button,input,select,textarea,[tabindex]")) el.setAttribute("tabindex", "-1");
    });
    const rewrite = value => value.replace(/url\(\s*(['"]?)#([^)'"]+)\1\s*\)/g,
      (all, quote, id) => ids.has(id) ? `url(#${ids.get(id)})` : all);
    nodes.forEach(el => Array.from(el.attributes).forEach(attr => {
      if (attr.name === "id") return;
      let value = rewrite(attr.value);
      if (["href", "xlink:href"].includes(attr.name) && value.startsWith("#") && ids.has(value.slice(1)))
        value = "#" + ids.get(value.slice(1));
      el.setAttribute(attr.name, value);
    }));
    clone.querySelectorAll("style").forEach(el => { el.textContent = rewrite(el.textContent); });
    // Imported adaptive SVGs can restore their base viewBox and anchors for thumbnails.
    window.DeckSayLayout?.preparePreview?.(clone);
    return clone;
  }
  function moveGallery(delta) {
    selected = Math.max(0, Math.min(slides.length - 1, selected + delta));
    renderGallery(true);
  }
  function renderGallery(focus = false) {
    const count = Math.min(slides.length, window.innerHeight < 410 ? 1 : window.innerHeight < 760 ? 3 : 5);
    // Center the selection when possible, filling the rail at the ends of a deck.
    const start = Math.max(0, Math.min(slides.length - count, selected - Math.floor(count / 2)));
    focus = focus || gallery.contains(document.activeElement);
    gallery.style.setProperty("--rows", count);
    const height = Math.max(1, gallery.clientHeight / count - 20);
    const width = Math.min(gallery.clientWidth * .48, height * data.width / data.height);
    gallery.replaceChildren();
    for (let index = start; index < start + count; index++) {
      const offset = index - selected;
      const button = document.createElement("button"), thumb = document.createElement("div");
      button.type = "button"; button.className = "gallery-card";
      button.dataset.selected = String(offset === 0);
      button.title = data.slides[index].title;
      button.setAttribute("aria-label", `第 ${index + 1} 页，${button.title}${offset ? "，选择" : "，跳转"}`);
      if (index === state.current) button.setAttribute("aria-current", "page");
      thumb.className = "thumb"; thumb.style.width = width + "px";
      const clone = preview(index); clone.style.transform = `scale(${width / data.width})`;
      thumb.append(clone); button.append(thumb);
      const label = document.createElement("span");
      label.className = "gallery-label";
      const number = document.createElement("span"), title = document.createElement("span");
      number.className = "gallery-number";
      number.textContent = String(index + 1).padStart(2, "0") + (index === state.current ? "　当前页" : "");
      title.className = "gallery-title"; title.textContent = button.title;
      label.append(number, title);
      button.append(label);
      button.onclick = () => {
        if (offset) moveGallery(offset);
        else dispatch("gallery-go");
      };
      gallery.append(button);
    }
    byId("gallery-prev").disabled = selected === 0;
    byId("gallery-next").disabled = selected === slides.length - 1;
    if (focus) gallery.querySelector('[data-selected="true"]')?.focus();
  }
  async function fullscreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch (_) {
      byId("status").hidden = false;
      byId("status").textContent = "当前环境不支持全屏，可用浏览器窗口播放。";
      clearTimeout(statusTimer);
      statusTimer = setTimeout(() => { byId("status").hidden = true; }, 3000);
    }
  }
  function dispatch(action) {
    switch (action) {
      case "close": closePanels(); break;
      case "overview": toggle(overview); break;
      case "notes": toggle(notes); break;
      case "fullscreen": fullscreen(); break;
      case "advance": state.advance(); render(); break;
      case "next": state.go(state.current + 1); render(); break;
      case "prev": state.go(state.current - 1); render(); break;
      case "home": state.go(0); render(); break;
      case "end": state.go(slides.length - 1); render(); break;
      case "gallery-prev": moveGallery(-1); break;
      case "gallery-next": moveGallery(1); break;
      case "gallery-home": selected = 0; renderGallery(true); break;
      case "gallery-end": selected = slides.length - 1; renderGallery(true); break;
      case "gallery-go": state.go(selected); render(); closePanels(); break;
    }
  }
  document.addEventListener("keydown", event => {
    const path = event.composedPath();
    const editable = path.some(el => el.isContentEditable || el.matches?.("input,textarea,select,[role=textbox]"));
    const native = path.some(el => el.matches?.("button,a[href],audio,video,[role=button]"));
    // Panel navigation buttons keep Space/Enter activation and allow slide arrow keys.
    const action = keyAction(event, panel(), editable, native && !path.includes(notes));
    if (action) { event.preventDefault(); dispatch(action); }
  });
  for (const [id, action] of Object.entries({
    "gallery-prev": "gallery-prev", "gallery-next": "gallery-next", "gallery-go": "gallery-go",
    "notes-prev": "prev", "notes-next": "next",
  })) byId(id).onclick = () => dispatch(action);
  document.querySelectorAll("[data-close]").forEach(button => { button.onclick = () => closePanels(); });
  overview.addEventListener("cancel", event => { event.preventDefault(); closePanels(); });
  gallery.addEventListener("wheel", event => {
    event.preventDefault();
    if (event.deltaY && performance.now() - wheelAt > 160) {
      wheelAt = performance.now(); moveGallery(Math.sign(event.deltaY));
    }
  }, {passive: false});
  function followHash() {
    const id = location.hash.slice(1);
    const index = data.slides.findIndex(slide => "slide-" + slide.id === id);
    if (index >= 0) { state.go(index); render(false); }
  }
  window.addEventListener("hashchange", followHash);
  window.addEventListener("resize", resize);
  document.addEventListener("fullscreenchange", resize);
  render(false); followHash(); resize();
})();
