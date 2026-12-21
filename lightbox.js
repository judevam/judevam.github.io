// Click a photo to view it full-screen. Works with the <a class="zoom"> links that
// build.py puts around every gallery photo (without JS they just open the full image).
// Keys: Esc closes, Left/Right arrows move between photos.
(() => {
  const links = Array.from(document.querySelectorAll("a.zoom"));
  if (!links.length) return;

  let index = -1, opener = null;
  const box = document.createElement("div");
  box.className = "lightbox";
  box.hidden = true;
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-modal", "true");
  box.setAttribute("aria-label", "Image viewer");
  box.innerHTML =
    '<button class="lb-btn lb-close" aria-label="Close">&times;</button>' +
    '<button class="lb-btn lb-prev" aria-label="Previous photo">&#8249;</button>' +
    '<figure class="lb-figure"><img class="lb-img" alt=""><figcaption class="lb-cap"></figcaption></figure>' +
    '<button class="lb-btn lb-next" aria-label="Next photo">&#8250;</button>';
  document.body.appendChild(box);

  const img = box.querySelector(".lb-img");
  const cap = box.querySelector(".lb-cap");
  const prev = box.querySelector(".lb-prev");
  const next = box.querySelector(".lb-next");
  const close = box.querySelector(".lb-close");
  if (links.length < 2) { prev.hidden = true; next.hidden = true; }

  function show(i) {
    index = (i + links.length) % links.length;
    const a = links[index];
    const thumb = a.querySelector("img");
    img.src = a.href;
    img.alt = thumb ? thumb.alt : "";
    const text = a.dataset.caption || "";
    cap.textContent = (text ? text + "  \u00b7  " : "") + (index + 1) + " / " + links.length;
    // warm the cache for the neighbours so arrow keys feel instant
    [index - 1, index + 1].forEach(n => { new Image().src = links[(n + links.length) % links.length].href; });
  }

  function open(i, from) {
    opener = from;
    box.hidden = false;
    document.body.style.overflow = "hidden";
    show(i);
    close.focus();
  }

  function shut() {
    box.hidden = true;
    img.removeAttribute("src");
    document.body.style.overflow = "";
    if (opener) opener.focus();
  }

  links.forEach((a, i) => a.addEventListener("click", e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return; // let "open in new tab" work
    e.preventDefault();
    open(i, a);
  }));
  close.addEventListener("click", shut);
  prev.addEventListener("click", () => show(index - 1));
  next.addEventListener("click", () => show(index + 1));
  box.addEventListener("click", e => { if (e.target === box || e.target.classList.contains("lb-figure")) shut(); });

  document.addEventListener("keydown", e => {
    if (box.hidden) return;
    if (e.key === "Escape") shut();
    else if (e.key === "ArrowLeft") show(index - 1);
    else if (e.key === "ArrowRight") show(index + 1);
    else if (e.key === "Tab") {           // keep keyboard focus inside the viewer
      const btns = Array.from(box.querySelectorAll("button")).filter(b => !b.hidden);
      const first = btns[0], last = btns[btns.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
})();
