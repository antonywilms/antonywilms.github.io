// Prototype controls only: never part of a page, blocked in every measurement.
// Loaded in <head> without defer so a forced theme applies before the first paint.
// The site itself has no theme toggle (decision D5); this exists to judge both themes.
(() => {
  "use strict";

  const html = document.documentElement;
  const store = {
    get(key) {
      try {
        return window.localStorage.getItem(key);
      } catch {
        return null;
      }
    },
    set(key, value) {
      try {
        window.localStorage.setItem(key, value);
      } catch {
        // Storage can be off (private mode, file:// policy); the choice then lasts one page.
      }
    },
  };

  const applyTheme = (value) => {
    if (value === "light" || value === "dark") html.dataset.theme = value;
    else delete html.dataset.theme;
  };
  applyTheme(store.get("proto.theme"));
  html.classList.toggle("proto-hide-drafts", store.get("proto.drafts") === "hide");

  // The page's own default: the variant the server rendered visible (build.py names it per
  // direction). Read once, before any choice is applied.
  let pageDefault = "a";
  const applyHeadline = (value) => {
    const variants = [...document.querySelectorAll("[data-headline]")];
    const chosen = variants.some((node) => node.dataset.headline === value) ? value : pageDefault;
    variants.forEach((node) => {
      node.hidden = node.dataset.headline !== chosen;
    });
    return chosen;
  };

  const wire = (name, current, apply) => {
    const group = document.querySelector(`[data-proto="${name}"]`);
    if (!group) return;
    group.hidden = false;
    group.querySelectorAll("input[type=radio]").forEach((input) => {
      input.checked = input.value === current;
      input.addEventListener("change", () => {
        if (!input.checked) return;
        store.set(`proto.${name}`, input.value);
        apply(input.value);
      });
    });
  };

  document.addEventListener("DOMContentLoaded", () => {
    // A valid stored choice wins; a missing or unknown one falls back to the page's default.
    const shown = document.querySelector("[data-headline]:not([hidden])");
    if (shown) pageDefault = shown.dataset.headline;
    const headline = applyHeadline((store.get("proto.headline") || pageDefault).toLowerCase());
    if (document.querySelector("[data-headline]")) wire("headline", headline, applyHeadline);
    wire("theme", store.get("proto.theme") || "system", applyTheme);

    const drafts = document.querySelector('[data-proto="drafts"]');
    if (drafts) {
      drafts.hidden = false;
      const box = drafts.querySelector("input");
      box.checked = !html.classList.contains("proto-hide-drafts");
      box.addEventListener("change", () => {
        html.classList.toggle("proto-hide-drafts", !box.checked);
        store.set("proto.drafts", box.checked ? "show" : "hide");
      });
    }
  });
})();
