// The QuizLive proof panel as a scripted replay. Plain JavaScript, no library, no network.
//
// The HTML already shows the replay's final state (build.py renders it), so the page is
// complete without this script. Here the same elements are re-rendered, one state at a
// time, from window.QL_REPLAY (assets/replay-data.js, generated from copy.yaml). This file
// holds no text of its own: every word and glyph it writes comes from that data.
//
// - Plays when the panel reaches the upper two thirds of the screen, one second of replay
//   per second; pauses while the tab is hidden; stops at the end.
// - Pause / Play and Step forward are real buttons, shown only when this script runs, next
//   to the "Simulated replay" label.
// - Reduced motion: never plays by itself; shows the final state; Step forward advances.
// - A polite live region announces the reveal and, once, "Replay finished" with the final
//   result while playing, and the log line of each step when the reader steps. Timer ticks
//   are never announced.
// - The server log scrolls to its newest entry only if the reader was already at the end
//   and is not inside it; its top edge always falls on an entry boundary.
(() => {
  "use strict";

  const data = window.QL_REPLAY;
  const root = document.querySelector("[data-ql-replay]");
  if (!data || !root) return;

  const TICK_MS = 200;
  const snaps = data.snapshots;
  const labels = data.labels;
  const lastIndex = snaps.length - 1;
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const one = (name) => root.querySelector(`[data-ql="${name}"]`);
  const all = (name) => [...root.querySelectorAll(`[data-ql="${name}"]`)];
  const OUTCOMES = ["outcome-correct", "outcome-incorrect", "outcome-pending", "outcome-none"];

  const el = {
    labels: all("label"),
    questions: all("question"),
    timers: all("timer"),
    status: one("status"),
    hostOptions: [...root.querySelectorAll('[data-ql-options="host"] > li')],
    playerOptions: [...root.querySelectorAll('[data-ql-options="player"] > li')],
    caption: one("caption"),
    rows: [...root.querySelectorAll("[data-ql-row]")],
    playerStatus: one("player-status"),
    playerPoints: one("player-points"),
    log: one("log"),
    logScroll: one("log-scroll"),
    controls: one("controls"),
    toggle: one("toggle"),
    step: one("step"),
    live: one("live"),
  };

  let index = lastIndex; // the state the server-rendered HTML shows
  let clock = snaps[lastIndex].t;
  let playing = false;
  let hiddenPause = false;
  let lastTick = 0;
  let intervalId = 0;

  const setText = (node, text) => {
    if (node && node.textContent !== String(text)) node.textContent = String(text);
  };

  const outcome = (node, value) => {
    if (!node) return;
    node.classList.remove(...OUTCOMES);
    if (value.cls) node.classList.add(value.cls);
    setText(node.querySelector('[data-ql="glyph"]'), value.glyph);
    setText(node.querySelector('[data-ql="text"]'), value.text);
  };

  // Answer marks exist only where they apply, as in the server-rendered HTML.
  const makeMark = (kind) => {
    const mark = document.createElement("span");
    mark.dataset.ql = `mark-${kind}`;
    if (kind === "correct") {
      mark.className = "outcome outcome-correct ql-mark";
      const glyph = document.createElement("span");
      glyph.setAttribute("aria-hidden", "true");
      glyph.textContent = labels.glyph_correct;
      mark.append(glyph, ` ${labels.correct}`);
    } else {
      mark.className = "ql-mark ql-mark-mine";
      mark.textContent = labels.your_answer;
    }
    return mark;
  };

  // An option carries the marks that apply, in this order: "correct", then "mine" (both when
  // the player's choice is the right one), exactly as build.py renders them.
  const setMarks = (item, kinds) => {
    const current = [...item.querySelectorAll('[data-ql^="mark-"]')];
    const wanted = kinds.map((kind) => `mark-${kind}`);
    if (current.map((mark) => mark.dataset.ql).join() === wanted.join()) return;
    current.forEach((mark) => mark.remove());
    kinds.forEach((kind) => item.append(makeMark(kind)));
  };

  const timerText = (snap) => {
    if (!playing || snap.timerEnd === null) return snap.timerText;
    const left = Math.max(0, Math.ceil(snap.timerEnd - clock));
    return labels.seconds.replace("{n}", String(left));
  };

  const announce = (text) => {
    if (!el.live || !text) return;
    el.live.textContent = "";
    window.requestAnimationFrame(() => {
      el.live.textContent = text;
    });
  };

  // Rows keep their place in the table; a player who changes rank slides from the old row
  // (transform only, so nothing else moves and no layout shift is recorded).
  const renderRows = (snap, animate) => {
    const before = el.rows.map((row) => row.querySelector('[data-ql="name"]').textContent);
    const height = el.rows.length > 1 ? el.rows[1].offsetTop - el.rows[0].offsetTop : 0;
    snap.rows.forEach((value, i) => {
      const row = el.rows[i];
      if (!row) return;
      setText(row.querySelector('[data-ql="name"]'), value.name);
      outcome(row.querySelector('[data-ql="result"]'), value.result);
      setText(row.querySelector('[data-ql="points"]'), value.points);
      const from = before.indexOf(value.name);
      if (animate && height && from !== -1 && from !== i) {
        row.style.transition = "none";
        row.style.transform = `translateY(${(from - i) * height}px)`;
        row.getBoundingClientRect();
        row.style.transition = "";
        window.requestAnimationFrame(() => {
          row.style.transform = "";
        });
      }
    });
  };

  // Scroll so the newest entry is in view and the top edge sits on an entry boundary.
  const alignLog = () => {
    const box = el.logScroll;
    const items = el.log ? [...el.log.children] : [];
    if (!box || !items.length) return;
    const last = items[items.length - 1];
    const end = last.offsetTop + last.offsetHeight;
    const top = items.find((item) => end - item.offsetTop <= box.clientHeight) ?? last;
    // offsetTop is measured from the pane (position: relative), like the snap points.
    box.scrollTop = top === items[0] ? 0 : top.offsetTop;
  };

  const logAtEnd = () => {
    const box = el.logScroll;
    const last = el.log?.lastElementChild;
    if (!box || !last) return true;
    return last.offsetTop + last.offsetHeight <= box.scrollTop + box.clientHeight + 2;
  };

  const renderLog = (snap) => {
    if (!el.log) return;
    const follow = logAtEnd() && !el.logScroll?.contains(document.activeElement);
    const entries = el.log.children;
    while (entries.length > snap.log) el.log.lastElementChild.remove();
    for (let i = entries.length; i < snap.log; i += 1) {
      const item = document.createElement("li");
      item.className = "log-entry";
      const seq = document.createElement("span");
      seq.className = "log-seq";
      seq.textContent = String(i + 1);
      const text = document.createElement("span");
      text.textContent = snaps[i].say;
      item.append(seq, text);
      el.log.append(item);
    }
    [...entries].forEach((item, i) => item.classList.toggle("log-entry-key", i === snap.key));
    if (follow) alignLog();
  };

  const render = (snap, animate) => {
    el.labels.forEach((node) => setText(node, snap.label));
    el.questions.forEach((node) => setText(node, snap.question));
    el.timers.forEach((node) => setText(node, timerText(snap)));
    outcome(el.status, snap.status);
    snap.options.forEach((option, i) => {
      const host = el.hostOptions[i];
      if (host) {
        setText(host.querySelector('[data-ql="option-text"]'), option.text);
        host.classList.toggle("is-correct", option.correct);
        setMarks(host, option.correct ? ["correct"] : []);
      }
      const player = el.playerOptions[i];
      if (player) {
        setText(player.querySelector('[data-ql="option-text"]'), option.text);
        player.classList.toggle("is-correct", option.correct);
        player.classList.toggle("is-mine", option.mine);
        setMarks(player, [...(option.correct ? ["correct"] : []), ...(option.mine ? ["mine"] : [])]);
      }
    });
    setText(el.caption, snap.caption);
    renderRows(snap, animate && !reduced.matches);
    outcome(el.playerStatus, snap.player.status);
    setText(el.playerPoints, snap.player.points);
    renderLog(snap);
  };

  const setToggle = () => {
    if (!el.toggle) return;
    el.toggle.textContent = playing ? labels.pause : labels.play;
    el.toggle.hidden = reduced.matches;
  };

  const tick = () => {
    const now = performance.now();
    clock += Math.min(1, (now - lastTick) / 1000);
    lastTick = now;
    while (index < lastIndex && snaps[index + 1].t <= clock) {
      index += 1;
      render(snaps[index], true);
      announce(snaps[index].announce);
    }
    el.timers.forEach((node) => setText(node, timerText(snaps[index])));
    if (index === lastIndex) pause();
  };

  function play() {
    if (reduced.matches) return;
    if (index === lastIndex) {
      index = 0;
      clock = snaps[0].t;
      render(snaps[0], false);
    }
    playing = true;
    lastTick = performance.now();
    window.clearInterval(intervalId);
    intervalId = window.setInterval(tick, TICK_MS);
    setToggle();
  }

  function pause() {
    playing = false;
    window.clearInterval(intervalId);
    render(snaps[index], false);
    setToggle();
  }

  const step = () => {
    if (playing) pause();
    hiddenPause = false;
    index = index === lastIndex ? 0 : index + 1;
    clock = snaps[index].t;
    render(snaps[index], true);
    announce(snaps[index].say);
  };

  el.toggle?.addEventListener("click", () => {
    hiddenPause = false;
    if (playing) pause();
    else play();
  });
  el.step?.addEventListener("click", step);
  reduced.addEventListener("change", () => {
    if (reduced.matches && playing) pause();
    setToggle();
  });
  // A hidden tab does not play on unseen; it resumes where it stopped when shown again.
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && playing) {
      hiddenPause = true;
      pause();
    } else if (!document.hidden && hiddenPause) {
      hiddenPause = false;
      play();
    }
  });

  if (el.controls) el.controls.hidden = false;
  setToggle();
  // The server-rendered log ends at its key entry (the reveal); show it, aligned. Entry
  // heights change when the web font arrives or the width changes, so align again then,
  // unless the reader is inside the log.
  alignLog();
  const realign = () => {
    if (!el.logScroll?.contains(document.activeElement)) alignLog();
  };
  document.fonts?.ready.then(realign);
  window.addEventListener("resize", realign);
  if (reduced.matches) return;

  if ("IntersectionObserver" in window) {
    const watch = new IntersectionObserver(
      (seen) => {
        if (seen.some((entry) => entry.isIntersecting)) {
          watch.disconnect();
          play();
        }
      },
      { rootMargin: "0px 0px -35% 0px" },
    );
    watch.observe(root);
  } else {
    play();
  }
})();
