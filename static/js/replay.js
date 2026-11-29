// The project replays on Home (V.7 item 6; ADR-0010). Plain JavaScript, no library, no
// network. The engine is V.7 part 1b's, ported to direction C's screens.
//
// The HTML already shows each replay's final state (the server renders it), so the page is
// complete without this script. Here the same elements are re-rendered, one state at a time,
// from the replay's JSON block (services builds it). This file holds no text of its own: every
// word and glyph it writes comes from that data.
//
// - A replay plays when it reaches the upper two thirds of the screen, one second of replay
//   per second, and stops at the end. It pauses while the tab is hidden or the stage is out of
//   view and goes on when it is back; it never starts or resumes against the reader's own
//   Pause or Step.
// - Pause / Play and Step forward are real buttons, created here (so none exists without the
//   script), in the "Replay" bar, which stays on screen while the stage scrolls past.
// - Every state takes the same room: each block that changes keeps the height of its tallest
//   state, so the page barely moves while the replay plays. The reserve is set before the
//   first paint (a link can jump straight to a stage, so it cannot wait for the stage to come
//   near), again only if the fonts were not in yet, and when the stage's width changes. Each
//   renderer measures only what can differ in size, so it stays a short task.
// - Reduced motion: never plays by itself; shows the final state; Step forward advances.
// - A polite live region announces what the data marks (the reveal, the end) while playing,
//   and the narration of each step when the reader steps, the end and a return to the start
//   included. Timer ticks are never announced.
(() => {
  "use strict";

  const TICK_MS = 200;
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");

  const setText = (node, text) => {
    if (node && node.textContent !== String(text)) node.textContent = String(text);
  };

  const OUTCOMES = ["outcome-correct", "outcome-incorrect", "outcome-pending", "outcome-none"];
  const outcome = (node, value) => {
    if (!node || !value) return;
    node.classList.remove(...OUTCOMES);
    if (value.cls) node.classList.add(value.cls);
    setText(node.querySelector('[data-ql="glyph"]'), value.glyph);
    setText(node.querySelector('[data-ql="text"]'), value.text);
  };

  // The QuizLive screens: host (question, ring, answers, tiles, leaderboard) and phone.
  const quizRenderer = (root, data) => {
    const labels = data.labels;
    const one = (name) => root.querySelector(`[data-ql="${name}"]`);
    const all = (name) => [...root.querySelectorAll(`[data-ql="${name}"]`)];
    const el = {
      labels: all("label"),
      questions: all("question"),
      timers: all("timer"),
      ring: one("ring"),
      count: one("count"),
      bar: one("bar"),
      hostTiles: [...root.querySelectorAll('[data-ql-options="host"] > li')],
      playerTiles: [...root.querySelectorAll('[data-ql-options="player"] > li')],
      caption: one("caption"),
      rows: [...root.querySelectorAll("[data-ql-row]")],
      result: one("result"),
      status: one("player-status"),
      gain: one("player-gain"),
      rank: one("player-rank"),
      points: one("player-points"),
    };

    const makeMark = (kind) => {
      const mark = document.createElement("span");
      mark.dataset.ql = `mark-${kind}`;
      if (kind === "correct") {
        mark.className = "replay-mark";
        const glyph = document.createElement("span");
        glyph.setAttribute("aria-hidden", "true");
        glyph.textContent = labels.glyph_correct;
        mark.append(glyph, ` ${labels.correct}`);
      } else {
        mark.className = "replay-mark replay-mark-mine";
        mark.textContent = labels.your_answer;
      }
      return mark;
    };

    // A tile carries the marks that apply, in this order: "correct", then "mine", exactly as
    // the template renders them.
    const setMarks = (item, kinds) => {
      const current = [...item.querySelectorAll('[data-ql^="mark-"]')];
      const wanted = kinds.map((kind) => `mark-${kind}`);
      if (current.map((mark) => mark.dataset.ql).join() === wanted.join()) return;
      current.forEach((mark) => mark.remove());
      kinds.forEach((kind) => item.append(makeMark(kind)));
    };

    const tile = (item, option, marks) => {
      if (!item) return;
      setText(item.querySelector('[data-ql="option-text"]'), option.text);
      item.classList.toggle("is-correct", option.correct);
      item.classList.toggle("is-dim", option.dim);
      setMarks(item, marks);
    };

    // Rows keep their place in the table; a player who changes rank slides from the old row
    // (transform only, so nothing else moves and no layout shift is recorded). Reads come
    // first, then the writes, then one reflow for every moved row. Setting a style property
    // from a script is CSSOM, which the CSP's style-src allows.
    const renderRows = (snap, animate) => {
      const before = el.rows.map((row) => row.querySelector('[data-ql="name"]').textContent);
      // Read only to animate: a read here lays the page out, once per state in reserve().
      const height =
        animate && el.rows.length > 1 ? el.rows[1].offsetTop - el.rows[0].offsetTop : 0;
      const moved = [];
      snap.rows.forEach((value, i) => {
        const row = el.rows[i];
        if (!row) return;
        setText(row.querySelector('[data-ql="name"]'), value.name);
        setText(row.querySelector('[data-ql="points"]'), value.points);
        const me = value.name === snap.player.name;
        row.classList.toggle("is-me", me);
        const tag = row.querySelector('[data-ql="me"]');
        if (tag) tag.hidden = !me;
        const from = before.indexOf(value.name);
        if (animate && height && from !== -1 && from !== i) {
          row.style.transition = "none";
          row.style.transform = `translateY(${(from - i) * height}px)`;
          moved.push(row);
        }
      });
      if (!moved.length) return;
      void el.rows[0].offsetHeight; // the rows start from their old places
      moved.forEach((row) => {
        row.style.transition = "";
      });
      window.requestAnimationFrame(() => {
        moved.forEach((row) => {
          row.style.transform = "";
        });
      });
    };

    // Seconds left at this instant of the clock; the clock stands still while paused, so a
    // paused timer shows where it stopped.
    const left = (snap, clock) => {
      if (snap.timerEnd === null) return snap.timer;
      return Math.max(0, snap.timerEnd - clock);
    };

    const renderClock = (snap, clock) => {
      const now = left(snap, clock);
      const text = labels.seconds.replace("{n}", String(Math.ceil(now)));
      el.timers.forEach((node) => setText(node, text));
      // The ring is drawn with pathLength 100: the offset is the share of time gone.
      if (el.ring) el.ring.style.strokeDashoffset = String(100 - (100 * now) / snap.seconds);
    };

    const render = (snap, animate) => {
      el.labels.forEach((node) => setText(node, snap.label));
      el.questions.forEach((node) => setText(node, snap.question));
      setText(el.count, snap.count);
      if (el.bar) el.bar.value = snap.share;
      snap.options.forEach((option, i) => {
        tile(el.hostTiles[i], option, option.correct ? ["correct"] : []);
        tile(el.playerTiles[i], option, [
          ...(option.correct ? ["correct"] : []),
          ...(option.mine ? ["mine"] : []),
        ]);
        el.playerTiles[i]?.classList.toggle("is-mine", option.mine);
      });
      setText(el.caption, snap.caption);
      renderRows(snap, animate && !reduced.matches);
      outcome(el.status, snap.player.status);
      setText(el.gain, snap.player.gain);
      setText(el.rank, snap.player.rank);
      setText(el.points, snap.player.points);
    };

    // The blocks whose height changes from state to state (a longer question, a mark on a
    // tile, the phone's status line). Each one is measured in every state and keeps the
    // height of its tallest, as a min-height (CSSOM, like the rows).
    const sized = [
      ...el.questions,
      ...el.hostTiles,
      ...el.playerTiles,
      el.caption,
      el.result,
    ].filter(Boolean);
    const reserve = (snaps) => {
      sized.forEach((node) => {
        node.style.minHeight = "";
      });
      const tallest = sized.map(() => 0);
      // Many states differ only in the timer or the count, which keep their size: a state is
      // drawn and measured only when what the measured blocks show is new.
      const seen = new Set();
      snaps.forEach((snap) => {
        const shown = JSON.stringify([snap.question, snap.options, snap.caption, snap.player]);
        if (seen.has(shown)) return;
        seen.add(shown);
        render(snap, false);
        sized.forEach((node, i) => {
          tallest[i] = Math.max(tallest[i], node.getBoundingClientRect().height);
        });
      });
      sized.forEach((node, i) => {
        node.style.minHeight = `${Math.ceil(tallest[i])}px`;
      });
    };

    return { render, reserve, clock: renderClock };
  };

  // The second replay (item 6b) reveals one element per moment, with a running clock, a status
  // word and running totals, all written from its JSON block. A later element keeps its room
  // while hidden (visibility, in layout.css), so nothing moves as it appears.
  const nutriRenderer = (root, data) => {
    const labels = data.labels;
    const one = (name) => root.querySelector(`[data-nu="${name}"]`);
    const steps = [...root.querySelectorAll("[data-nu-step]")].map((node) => [
      node,
      Number(node.dataset.nuStep),
    ]);
    const lines = [...root.querySelectorAll("[data-nu-line]")].map((node) => [
      node,
      Number(node.dataset.nuLine),
    ]);
    const el = {
      rec: one("rec"),
      status: one("status"),
      energy: one("energy"),
      protein: one("protein"),
      carbs: one("carbs"),
      fat: one("fat"),
    };

    const mmss = (seconds) => {
      const whole = Math.floor(seconds);
      const pad = (n) => String(n).padStart(2, "0");
      return `${pad(Math.floor(whole / 60))}:${pad(whole % 60)}`;
    };

    const render = (snap) => {
      steps.forEach(([node, step]) => node.classList.toggle("is-later", step > snap.step));
      lines.forEach(([node, n]) => node.classList.toggle("is-cited", snap.cited.includes(n)));
      root.classList.toggle("is-recording", snap.recording);
      el.status?.classList.toggle("is-approved", snap.approved);
      setText(el.status, snap.approved ? labels.approved : labels.approve);
      setText(el.energy, snap.totals.energy);
      setText(el.protein, snap.totals.protein);
      setText(el.carbs, snap.totals.carbs);
      setText(el.fat, snap.totals.fat);
    };

    // The clock runs while the state says so, and stands still while paused.
    const renderClock = (snap, clock) => {
      const seconds = snap.recording ? snap.rec + Math.max(0, clock - snap.t) : snap.rec;
      const label = snap.recording ? labels.rec : labels.recorded;
      setText(el.rec, label.replace("{time}", mmss(seconds)));
    };

    // The texts that change keep the room of their longest state (as the quiz does). Only
    // these texts change size, and their digits are tabular, so each distinct shape of text
    // ("REC 00:00", "000 g") is measured once, every text in the same pass: a few layouts,
    // not one per state.
    const TOTALS = ["energy", "protein", "carbs", "fat"];
    const sized = [el.rec, el.status, ...TOTALS.map((key) => el[key])].filter(Boolean);
    const reserve = (snaps) => {
      const shapes = new Map(sized.map((node) => [node, new Map()]));
      const add = (node, text, approved = false) => {
        shapes.get(node)?.set(text.replace(/\d/g, "0"), [text, approved]);
      };
      snaps.forEach((snap) => {
        add(el.rec, labels.rec.replace("{time}", mmss(snap.rec)));
        add(el.rec, labels.recorded.replace("{time}", mmss(snap.rec)));
        add(el.status, snap.approved ? labels.approved : labels.approve, snap.approved);
        TOTALS.forEach((key) => add(el[key], snap.totals[key]));
      });
      const texts = sized.map((node) => [...shapes.get(node).values()]);
      const widest = sized.map(() => [0, 0]);
      sized.forEach((node) => {
        node.style.minWidth = "";
        node.style.minHeight = "";
      });
      const rounds = Math.max(...texts.map((list) => list.length));
      for (let k = 0; k < rounds; k += 1) {
        sized.forEach((node, i) => {
          const [text, approved] = texts[i][k] ?? [];
          if (text === undefined) return;
          setText(node, text);
          if (node === el.status) node.classList.toggle("is-approved", approved);
        });
        sized.forEach((node, i) => {
          if (!texts[i][k]) return;
          const box = node.getBoundingClientRect();
          widest[i] = [Math.max(widest[i][0], box.width), Math.max(widest[i][1], box.height)];
        });
      }
      sized.forEach((node, i) => {
        node.style.minWidth = `${Math.ceil(widest[i][0])}px`;
        node.style.minHeight = `${Math.ceil(widest[i][1])}px`;
      });
    };

    return { render, reserve, clock: renderClock };
  };

  const RENDERERS = { quiz: quizRenderer, nutri: nutriRenderer };

  const start = (root) => {
    const source = root.querySelector('script[type="application/json"]');
    const make = RENDERERS[root.dataset.replay];
    if (!source || !make) return;
    let data;
    try {
      data = JSON.parse(source.textContent);
    } catch {
      return; // the server-rendered final state stays
    }
    if (!data || !Array.isArray(data.snapshots) || !data.snapshots.length) return;
    const snaps = data.snapshots;
    const labels = data.labels;
    const lastIndex = snaps.length - 1;
    const screens = make(root, data);
    const live = root.querySelector("[data-replay-live]");

    // The controls exist only when this script runs: two real buttons in the bar's reserved
    // slot; the bar stays on screen (layout.css), so whoever sees the motion can stop it.
    const makeButton = (text) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "btn btn-secondary";
      button.textContent = text;
      return button;
    };
    const controls = document.createElement("div");
    controls.className = "replay-controls";
    controls.setAttribute("role", "group");
    controls.setAttribute("aria-label", labels.controls);
    const toggle = makeButton(labels.pause);
    const stepper = makeButton(labels.step);
    stepper.setAttribute("aria-label", labels.step_name);
    controls.append(toggle, stepper);
    (root.querySelector("[data-replay-controls]") ?? root).append(controls);

    let index = lastIndex; // the state the server-rendered HTML shows
    let clock = snaps[lastIndex].t;
    let playing = false;
    let auto = true; // the first play waits until the stage is in view
    let held = false; // paused by the page (hidden tab, stage out of view), not by the reader
    // Two questions, two observers: is any of the stage on screen (a replay nobody can see is
    // paused), and is it in the upper two thirds (where the first play starts by itself).
    let inView = !("IntersectionObserver" in window);
    let inZone = inView;
    let lastTick = 0;
    let intervalId = 0;

    const announce = (text) => {
      if (!live || !text) return;
      live.textContent = "";
      window.requestAnimationFrame(() => {
        live.textContent = text;
      });
    };

    const show = (animate) => {
      screens.render(snaps[index], animate);
      screens.clock?.(snaps[index], clock);
    };

    const fit = () => {
      screens.reserve?.(snaps);
      show(false);
    };

    const setToggle = () => {
      toggle.textContent = playing ? labels.pause : labels.play;
      toggle.hidden = reduced.matches;
      // Loops drawn in CSS move only while the replay plays.
      root.classList.toggle("is-playing", playing);
    };

    const tick = () => {
      const now = performance.now();
      clock += Math.min(1, (now - lastTick) / 1000);
      lastTick = now;
      while (index < lastIndex && snaps[index + 1].t <= clock) {
        index += 1;
        screens.render(snaps[index], true);
        announce(snaps[index].announce);
      }
      screens.clock?.(snaps[index], clock);
      if (index === lastIndex) pause();
    };

    function play() {
      if (reduced.matches) return;
      const first = auto; // the page's first play starts from the final state the server drew
      auto = false;
      held = false;
      if (index === lastIndex) {
        index = 0;
        clock = snaps[0].t;
        show(false);
        // A reader's restart replaces the last run's "finished", as a step past the end does;
        // the first play is not a restart, so it says nothing.
        if (first) {
          if (live) live.textContent = "";
        } else announce(labels.restarted);
      }
      playing = true;
      lastTick = performance.now();
      window.clearInterval(intervalId);
      intervalId = window.setInterval(tick, TICK_MS);
      setToggle();
    }

    // The clock stops where it is: only the timer and the ring are redrawn.
    function pause() {
      playing = false;
      window.clearInterval(intervalId);
      screens.clock?.(snaps[index], clock);
      setToggle();
    }

    // The page pauses a replay nobody can see, and lets it go on when it is seen again.
    const hold = () => {
      if (!playing) return;
      pause();
      held = true;
    };
    const resume = () => {
      if (document.hidden) return;
      if ((held && inView) || (auto && inZone)) play();
    };
    // A press of either button is the reader's choice: the page no longer starts or resumes.
    const byReader = () => {
      auto = false;
      held = false;
    };

    const step = () => {
      byReader();
      if (playing) pause();
      const wrapped = index === lastIndex;
      index = wrapped ? 0 : index + 1;
      clock = snaps[index].t;
      show(true);
      const snap = snaps[index];
      const said = index === lastIndex && snap.announce ? snap.announce : snap.say;
      announce(wrapped ? `${labels.restarted} ${said}` : said);
    };

    toggle.addEventListener("click", () => {
      byReader();
      if (playing) pause();
      else play();
    });
    stepper.addEventListener("click", step);
    // Turned on mid-replay (playing, or paused by the page and waiting to go on): stop and show
    // the final state, as on a first visit. A replay the reader paused stays where they left it.
    reduced.addEventListener("change", () => {
      if (reduced.matches && (playing || held)) {
        byReader();
        pause();
        index = lastIndex;
        clock = snaps[lastIndex].t;
        show(false);
      }
      setToggle();
    });
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) hold();
      else resume();
    });

    setToggle();
    fit();
    // Measured again once the fonts are in, unless they already were.
    if (document.fonts && document.fonts.status !== "loaded") document.fonts.ready.then(fit);
    if ("ResizeObserver" in window) {
      let width = root.clientWidth;
      new ResizeObserver(() => {
        if (root.clientWidth === width) return;
        width = root.clientWidth;
        fit();
      }).observe(root);
    }
    if ("IntersectionObserver" in window) {
      new IntersectionObserver((seen) => {
        inView = seen[seen.length - 1].isIntersecting;
        if (inView) resume();
        else hold();
      }).observe(root);
      new IntersectionObserver(
        (seen) => {
          inZone = seen[seen.length - 1].isIntersecting;
          if (inZone) resume();
        },
        { rootMargin: "0px 0px -35% 0px" },
      ).observe(root);
    } else {
      resume();
    }
  };

  document.querySelectorAll("[data-replay]").forEach(start);
})();
