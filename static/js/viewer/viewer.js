// The nutriapp case study's screens: a tap on a screen opens it full size in a dialog on the
// page, instead of leaving the page for the image file. Plain JavaScript, no library.
//
// - Without this script (or without <dialog>), each link still opens the image file.
// - The dialog is a native modal: focus moves into it, Tab stays inside, Escape closes it.
//   "Close", a tap outside the image and Escape all close it, and focus goes back to the
//   screen's link, so the page is where the reader left it.
// - The dialog opens at once on the thumbnail the page already shows, then swaps in the
//   full-size file (the link's own href) once it has arrived; if it never does, the
//   thumbnail stays, so the dialog never stands empty.
// - Every word comes from the page: the image's alt and its figure's caption.
(() => {
  "use strict";

  const dialog = document.querySelector("[data-viewer]");
  if (!dialog || typeof dialog.showModal !== "function") return;
  const image = dialog.querySelector("[data-viewer-image]");
  const caption = dialog.querySelector("[data-viewer-caption]");
  let opener = null;
  let opening = 0; // which opening a late full-size file belongs to

  // A plain click only: a click with a modifier key (a new tab, a download) keeps the link's
  // own behaviour.
  const plain = (event) =>
    event.button === 0 && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey;

  document.querySelectorAll("[data-viewer-link]").forEach((link) => {
    link.addEventListener("click", (event) => {
      if (event.defaultPrevented || !plain(event)) return;
      event.preventDefault();
      const thumbnail = link.querySelector("img");
      const full = link.href;
      image.src = thumbnail?.currentSrc || full;
      image.alt = thumbnail ? thumbnail.alt : "";
      caption.textContent = link.closest("figure")?.querySelector("figcaption")?.textContent ?? "";
      opener = link;
      dialog.showModal();
      if (image.src === full) return;
      const mine = ++opening;
      const loader = new Image();
      loader.addEventListener("load", () => {
        if (mine === opening && dialog.open) image.src = full;
      });
      loader.src = full;
    });
  });

  // The figure lets taps through (layout.css), so a tap anywhere but the image, its caption
  // and the button lands on the dialog itself: that is a tap outside. Only a tap that also
  // began outside counts, so a drag from the image to the edge does not close it.
  let pressedOutside = false;
  dialog.addEventListener("pointerdown", (event) => {
    pressedOutside = event.target === dialog;
  });
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog && pressedOutside) dialog.close();
    pressedOutside = false;
  });

  dialog.addEventListener("close", () => {
    opening += 1; // a full-size file still on its way is for a dialog now closed
    image.removeAttribute("src");
    opener?.focus();
    opener = null;
  });
})();
