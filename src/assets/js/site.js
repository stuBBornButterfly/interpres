{
  const root = document.documentElement;
  root.classList.add("js");
  const bn = root.lang === "bn";
  const T = bn ? {
    menu: "মেনু", close: "বন্ধ", copied: "কপি হয়েছে", copy: "কপি",
    badEmail: "সঠিক ইমেইল ঠিকানা লিখুন।",
    sub: (to) => `আপনার ইমেইল অ্যাপে সাবস্ক্রাইব করার অনুরোধ খোলা হয়েছে। পাঠান চাপলেই হবে। না খুললে ${to} ঠিকানায় লিখুন।`,
    contact: (to) => `আপনার ইমেইল অ্যাপে বার্তাটি তৈরি হয়ে খুলেছে। পাঠান চাপলেই হবে। না খুললে ${to} ঠিকানায় লিখুন। এখনো কিছু পাঠানো হয়নি।`,
    pause: "স্লাইড থামান", play: "স্লাইড চালু করুন"
  } : {
    menu: "Menu", close: "Close", copied: "Copied", copy: "Copy",
    badEmail: "Enter a valid email address.",
    sub: (to) => `Your email app should open with a subscribe request ready to send. If it doesn't, write to ${to}.`,
    contact: (to) => `Your email app should open with your message ready to send. If it doesn't, write to ${to}. Nothing has been sent yet.`,
    pause: "Pause slideshow", play: "Play slideshow"
  };
  const okEmail = (s) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s);

  // Mobile menu
  const menu = document.querySelector(".menu");
  const nav = document.getElementById("site-nav");
  if (menu && nav) {
    const label = menu.querySelector("span");
    const icon = menu.querySelector("i");
    const set = (open) => {
      nav.classList.toggle("open", open);
      menu.setAttribute("aria-expanded", String(open));
      label.textContent = open ? T.close : T.menu;
      icon.className = open ? "fa-solid fa-xmark" : "fa-solid fa-bars";
    };
    menu.addEventListener("click", () => set(!nav.classList.contains("open")));
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && nav.classList.contains("open")) { set(false); menu.focus(); } });
  }

  // Home slideshow: native scroll-snap, with buttons, dots, arrow keys and gentle autoplay
  const hero = document.querySelector(".hero");
  if (hero) {
    const track = hero.querySelector(".slides");
    const slides = [...track.children];
    const dots = [...hero.querySelectorAll(".dots button")];
    const playBtn = hero.querySelector("[data-play]");
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let idx = 0, timer = null, playing = !reduce;
    const go = (i) => {
      idx = (i + slides.length) % slides.length;
      track.scrollTo({ left: idx * track.clientWidth, behavior: reduce ? "auto" : "smooth" });
    };
    const mark = () => dots.forEach((d, i) => d.setAttribute("aria-current", String(i === idx)));
    let st;
    track.addEventListener("scroll", () => {
      clearTimeout(st);
      st = setTimeout(() => { idx = Math.round(track.scrollLeft / track.clientWidth); mark(); }, 80);
    });
    const stop = () => { clearInterval(timer); timer = null; };
    const start = () => { stop(); if (playing) timer = setInterval(() => go(idx + 1), 7000); };
    const showPlay = () => {
      playBtn.innerHTML = playing ? '<i class="fa-solid fa-pause" aria-hidden="true"></i>' : '<i class="fa-solid fa-play" aria-hidden="true"></i>';
      playBtn.setAttribute("aria-label", playing ? T.pause : T.play);
    };
    hero.querySelector("[data-prev]").addEventListener("click", () => { go(idx - 1); start(); });
    hero.querySelector("[data-next]").addEventListener("click", () => { go(idx + 1); start(); });
    dots.forEach((d, i) => d.addEventListener("click", () => { go(i); start(); }));
    playBtn.addEventListener("click", () => { playing = !playing; showPlay(); start(); });
    hero.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight") { go(idx + 1); start(); }
      if (e.key === "ArrowLeft") { go(idx - 1); start(); }
    });
    hero.addEventListener("mouseenter", stop);
    hero.addEventListener("mouseleave", start);
    hero.addEventListener("focusin", stop);
    document.addEventListener("visibilitychange", () => (document.hidden ? stop() : start()));
    addEventListener("resize", () => track.scrollTo({ left: idx * track.clientWidth }));
    mark(); showPlay(); start();
  }

  // Newsletter: posts to a mailing-list service if one is set in config.json,
  // otherwise opens the visitor's email app with a subscribe request.
  for (const form of document.querySelectorAll(".sub-form")) {
    const action = form.dataset.action;
    if (action) { form.action = action; form.method = "post"; form.target = "_blank"; }
    form.addEventListener("submit", (e) => {
      const input = form.querySelector("input[type=email]");
      const msg = form.querySelector(".sub-msg");
      if (!okEmail(input.value.trim())) { e.preventDefault(); msg.hidden = false; msg.textContent = T.badEmail; input.focus(); return; }
      if (action) return;
      e.preventDefault();
      const to = form.dataset.to;
      msg.hidden = false;
      msg.textContent = T.sub(to);
      location.href = `mailto:${to}?subject=${encodeURIComponent("Subscribe")}&body=${encodeURIComponent("Please add " + input.value.trim() + " to the newsletter.")}`;
    });
  }

  // Contact form: no server, so it opens the visitor's email app with the message filled in
  const cform = document.getElementById("contact-form");
  if (cform) {
    cform.addEventListener("submit", (e) => {
      e.preventDefault();
      const d = new FormData(cform);
      const msg = document.getElementById("form-msg");
      if (!okEmail(String(d.get("email") || "").trim())) { msg.hidden = false; msg.textContent = T.badEmail; return; }
      const to = cform.dataset.to;
      const subject = `[${d.get("topic")}] ${d.get("name")}`;
      const body = `${d.get("message")}\n\n${d.get("name")}\n${d.get("org") || ""}\n${d.get("email")}`;
      msg.hidden = false;
      msg.textContent = T.contact(to);
      location.href = `mailto:${to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    });
  }

  // Copy buttons
  for (const btn of document.querySelectorAll("[data-copy]")) {
    btn.hidden = false;
    btn.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(btn.dataset.copy); btn.textContent = T.copied; }
      catch { btn.textContent = btn.dataset.copy; }
      setTimeout(() => { btn.textContent = T.copy; }, 2400);
    });
  }
}
