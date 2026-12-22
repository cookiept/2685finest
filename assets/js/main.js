/* ==========================================================
   2685 Finest — interactions
   ========================================================== */
(function () {
  "use strict";

  const config = window.SITE_CONFIG || {};
  document.documentElement.classList.remove("no-js");

  /* ---------- Mobile nav ---------- */
  const toggle = document.querySelector("[data-nav-toggle]");
  const nav = document.getElementById("nav");

  const setNav = (open) => {
    toggle.setAttribute("aria-expanded", String(open));
    nav.classList.toggle("is-open", open);
    document.body.style.overflow = open ? "hidden" : "";
  };

  toggle.addEventListener("click", () => setNav(toggle.getAttribute("aria-expanded") !== "true"));
  nav.addEventListener("click", (e) => { if (e.target.closest("a")) setNav(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") setNav(false); });

  /* ---------- "Aberto agora" line in the hero (shop time = Lisbon) ---------- */
  const openStatus = document.querySelector("[data-open-status]");
  if (openStatus && config.hours) {
    const DAYS = ["domingo", "segunda", "terça", "quarta", "quinta", "sexta", "sábado"];
    const parts = Object.fromEntries(new Intl.DateTimeFormat("en-GB", {
      timeZone: "Europe/Lisbon", weekday: "short", hour: "2-digit", minute: "2-digit", hour12: false,
    }).formatToParts(new Date()).map((p) => [p.type, p.value]));
    const today = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(parts.weekday);
    const now = parts.hour.replace("24", "00") + ":" + parts.minute;
    const hours = config.hours[today];

    let text;
    let open = false;
    if (hours && now >= hours[0] && now < hours[1]) {
      open = true;
      text = `Aberto agora · até às ${hours[1]}`;
    } else if (hours && now < hours[0]) {
      text = `Fechado agora · abre hoje às ${hours[0]}`;
    } else {
      let d = (today + 1) % 7;
      while (!config.hours[d] && d !== today) d = (d + 1) % 7;
      const when = d === (today + 1) % 7 ? "amanhã" : `${DAYS[d]}`;
      text = config.hours[d] ? `Fechado agora · abre ${when} às ${config.hours[d][0]}` : "Fechado";
    }
    openStatus.textContent = text;
    openStatus.parentElement.classList.toggle("is-open", open);
  }

  /* ---------- Novidades: card stack of banners, from assets/data/news.js ----------
     The banners are fanned out like a hand of cards: the active one in front, the others
     tilted behind it. Arrows, dots, keyboard, a click on a card behind, or dragging the
     front card all change it. It advances every 5s, pauses while hovered or focused.
     No autoplay with reduced motion. */
  const news = Array.isArray(window.SITE_NEWS) ? window.SITE_NEWS : [];
  const fan = document.querySelector("[data-fan]");

  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  };

  const ctaLink = (cta, className) => {
    const link = el("a", className, cta.label);
    link.href = cta.href;
    if (/^https?:/.test(cta.href)) { link.target = "_blank"; link.rel = "noopener"; }
    return link;
  };

  const banner = (item, i) => {
    const slide = el("article", "banner");
    slide.setAttribute("role", "group");
    slide.setAttribute("aria-roledescription", "slide");
    slide.setAttribute("aria-label", `${i + 1} de ${news.length}`);

    // A finished banner image (made elsewhere) replaces the drawn banner
    if (item.banner) {
      slide.classList.add("banner--image");
      const img = el("img");
      img.src = item.banner;
      img.alt = [item.title, item.text].filter(Boolean).join(". ");
      img.loading = i ? "lazy" : "eager";
      if (item.cta && item.cta.href) {
        const link = ctaLink({ href: item.cta.href, label: "" }, "banner__cover-link");
        link.append(img);
        slide.append(link);
      } else {
        slide.append(img);
      }
      return slide;
    }

    slide.classList.add("banner--" + (item.theme || "green"));
    const copy = el("div", "banner__copy");
    const kicker = [item.tag, item.date].filter(Boolean).join(" · ");
    if (kicker) copy.append(el("p", "banner__kicker", kicker));
    copy.append(el("h3", "banner__title", item.title));
    if (item.text) copy.append(el("p", "banner__text", item.text));
    if (Array.isArray(item.list)) {
      const list = el("ul", "banner__list");
      item.list.forEach(([name, value]) => {
        const row = el("li");
        row.append(el("span", "", name), el("span", "", value));
        list.append(row);
      });
      copy.append(list);
    }
    if (item.cta && item.cta.href) copy.append(ctaLink(item.cta, "btn banner__btn"));

    if (item.image) {
      const img = el("img", "banner__art");
      img.src = item.image;
      img.alt = item.alt || "";
      img.loading = i ? "lazy" : "eager";
      img.decoding = "async";
      slide.append(img);
    }
    slide.append(copy);

    // Optional props drawn next to the copy; each theme styles its own
    const prop = el("div", "banner__prop");
    prop.setAttribute("aria-hidden", "true");

    // a phone with a WhatsApp-style chat: [["in" | "out", "text"], ...]
    if (Array.isArray(item.chat)) {
      const phone = el("div", "banner__phone");
      item.chat.forEach(([side, text]) => phone.append(el("p", "bubble bubble--" + side, text)));
      prop.append(phone);
    }
    // a ticket stub with a big word or number on it
    if (item.stub) {
      prop.append(el("span", "banner__stub-big", item.stub.big));
      if (item.stub.small) prop.append(el("span", "banner__stub-small", item.stub.small));
    }
    // a loyalty card with frog stamps: { total, filled }
    if (item.stamps) {
      const card = el("div", "banner__stampcard");
      for (let n = 0; n < item.stamps.total; n++) {
        const slot = el("span", n < item.stamps.filled ? "is-stamped" : "");
        slot.style.setProperty("--r", `${(n * 37) % 30 - 15}deg`);
        card.append(slot);
      }
      prop.append(card);
    }
    if (prop.childElementCount) slide.append(prop);

    // a rubber stamp across the art
    if (item.stamp) {
      const stamp = el("span", "banner__stamp", item.stamp);
      stamp.setAttribute("aria-hidden", "true");
      slide.append(stamp);
    }

    // Tear-off tabs along the bottom, like a job ad on a lamp post (one already taken)
    if (item.tabs) {
      const strip = el("div", "banner__tabs");
      strip.setAttribute("aria-hidden", "true");
      for (let t = 0; t < 8; t++) strip.append(el("span", t === 2 ? "is-torn" : "", item.tabs));
      slide.append(strip);
    }
    return slide;
  };


  if (fan && news.length) {
    const stage = fan.querySelector("[data-fan-stage]");
    const dotsWrap = fan.querySelector("[data-fan-dots]");
    const controls = document.querySelector("[data-fan-controls]");
    const current = controls.querySelector("[data-fan-current]");
    controls.querySelector("[data-fan-total]").textContent = String(news.length).padStart(2, "0");

    const len = news.length;
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const cards = news.map((item, i) => {
      const card = banner(item, i);
      card.classList.add("fan__card");
      const inner = el("div", "fan__inner");
      inner.append(...card.childNodes);
      card.append(inner);
      stage.append(card);
      return card;
    });

    const dots = cards.map((_, i) => {
      const dot = el("button", "fan__dot");
      dot.type = "button";
      dot.setAttribute("aria-label", `Ver novidade ${i + 1}: ${news[i].title}`);
      dot.addEventListener("click", () => { restartAuto(); setActive(i); });
      dotsWrap.append(dot);
      return dot;
    });

    // Fan geometry (same idea as a CardStack: spacing from overlap, angle per step, depth)
    const OVERLAP = 0.5;
    const STEP_DEG = 9;
    const DEPTH = 140;
    const TILT_X = 10;
    const LIFT = 18;
    const MAX_OFFSET = 2;

    const wrap = (n) => ((n % len) + len) % len;
    const signedOffset = (i, a) => {
      const raw = i - a;
      if (len <= 1) return raw;
      const alt = raw > 0 ? raw - len : raw + len;
      return Math.abs(alt) < Math.abs(raw) ? alt : raw;
    };

    let active = 0;
    let dragX = 0;

    const layout = () => {
      const w = cards[0].offsetWidth;
      const spacing = Math.max(10, Math.round(w * (1 - OVERLAP)));
      cards.forEach((card, i) => {
        const off = signedOffset(i, active);
        const abs = Math.abs(off);
        const isActive = off === 0;
        const x = off * spacing + (isActive ? dragX : 0);
        const y = abs * 12 - (isActive ? LIFT : 0);
        const rotZ = off * STEP_DEG + (isActive ? dragX / 40 : 0);
        const scale = isActive ? 1.02 : 0.92;
        card.style.transform =
          `translateX(-50%) translate3d(${x}px, ${y}px, ${-abs * DEPTH}px) ` +
          `rotateZ(${rotZ}deg) rotateX(${isActive ? 0 : TILT_X}deg) scale(${scale})`;
        card.style.zIndex = String(100 - abs);
        card.classList.toggle("is-active", isActive);
        card.classList.toggle("is-hidden", abs > MAX_OFFSET);
        card.inert = !isActive;
        card.setAttribute("aria-hidden", isActive ? "false" : "true");
      });
      dots.forEach((d, n) => d.setAttribute("aria-current", n === active ? "true" : "false"));
      current.textContent = String(active + 1).padStart(2, "0");
    };

    const setActive = (i) => { active = wrap(i); layout(); };
    const next = () => setActive(active + 1);
    const prev = () => setActive(active - 1);

    // Clicking a card behind brings it to the front
    stage.addEventListener("click", (e) => {
      const card = e.target.closest(".fan__card");
      if (!card || card.classList.contains("is-active")) return;
      restartAuto();
      setActive(cards.indexOf(card));
    });

    controls.querySelector("[data-fan-prev]").addEventListener("click", () => { restartAuto(); prev(); });
    controls.querySelector("[data-fan-next]").addEventListener("click", () => { restartAuto(); next(); });
    stage.addEventListener("keydown", (e) => {
      if (e.key === "ArrowLeft") { e.preventDefault(); restartAuto(); prev(); }
      if (e.key === "ArrowRight") { e.preventDefault(); restartAuto(); next(); }
    });

    // Drag / swipe the front card
    let start = null;
    stage.addEventListener("pointerdown", (e) => {
      const card = e.target.closest(".fan__card.is-active");
      if (!card || e.button !== 0) return;
      start = { x: e.clientX, t: performance.now(), card, moved: false };
    });
    window.addEventListener("pointermove", (e) => {
      if (!start) return;
      const dx = e.clientX - start.x;
      if (!start.moved && Math.abs(dx) < 6) return;
      if (!start.moved) { start.moved = true; start.card.setPointerCapture?.(e.pointerId); stage.classList.add("is-dragging"); restartAuto(); }
      dragX = dx * 0.85;
      layout();
    });
    const endDrag = (e) => {
      if (!start) return;
      const { moved, x, t, card } = start;
      start = null;
      stage.classList.remove("is-dragging");
      if (!moved) return;
      const travel = e.clientX - x;
      const velocity = travel / Math.max(1, performance.now() - t); // px per ms
      const threshold = Math.min(140, card.offsetWidth * 0.22);
      dragX = 0;
      if (travel > threshold || velocity > 0.65) prev();
      else if (travel < -threshold || velocity < -0.65) next();
      else layout();
      // a drag is not a click on the button inside the card
      card.addEventListener("click", (ev) => { ev.preventDefault(); ev.stopPropagation(); }, { capture: true, once: true });
    };
    window.addEventListener("pointerup", endDrag);
    window.addEventListener("pointercancel", endDrag);

    // Autoplay every 5s on every screen. Paused while hovered or focused; any manual
    // change restarts the 5s count so the card someone picked stays a moment.
    const canAuto = len > 1 && !reduceMotion;
    let timer = 0;
    let hovering = false;
    function restartAuto() {
      clearInterval(timer);
      if (!canAuto) return;
      timer = setInterval(() => { if (!hovering && !start && !document.hidden) next(); }, 5000);
    }
    fan.addEventListener("mouseenter", () => { hovering = true; });
    fan.addEventListener("mouseleave", () => { hovering = false; });
    fan.addEventListener("focusin", (e) => { if (e.target.matches(":focus-visible")) hovering = true; });
    fan.addEventListener("focusout", () => { hovering = false; });

    if (len < 2) { controls.hidden = true; dotsWrap.hidden = true; }
    window.addEventListener("resize", layout);
    layout();
    requestAnimationFrame(() => fan.classList.add("is-ready")); // enable transitions after first layout
    restartAuto();
  } else if (fan) {
    fan.closest("section").hidden = true;
  }

  /* ---------- Galeria: photo grid, from assets/data/gallery.js ----------
     A click on a photo opens it bigger in a <dialog>. */
  const gallery = Array.isArray(window.SITE_GALLERY) ? window.SITE_GALLERY : [];
  const grid = document.querySelector("[data-gallery]");
  const box = document.querySelector("[data-lightbox]");

  if (grid && gallery.length) {
    gallery.forEach((g) => {
      const item = el("li", "photo-grid__item");
      const btn = el("button", "photo-grid__btn");
      btn.type = "button";
      const frame = el("span", "photo-grid__frame");
      const img = el("img");
      img.src = g.image;
      img.alt = g.alt || "";
      img.loading = "lazy";
      img.decoding = "async";
      frame.append(img);
      btn.append(frame);
      if (g.title) {
        const cap = el("span", "photo-grid__caption");
        cap.append(el("strong", "", g.title));
        if (g.subtitle) cap.append(" · " + g.subtitle);
        btn.append(cap);
      }
      btn.addEventListener("click", () => {
        if (!box || typeof box.showModal !== "function") return;
        box.querySelector("[data-lightbox-img]").src = g.image;
        box.querySelector("[data-lightbox-img]").alt = g.alt || "";
        box.querySelector("[data-lightbox-caption]").textContent = [g.title, g.text].filter(Boolean).join(" · ");
        box.showModal();
      });
      item.append(btn);
      grid.append(item);
    });

    if (box) {
      box.querySelector("[data-lightbox-close]").addEventListener("click", () => box.close());
      // a click on the dark backdrop closes it too
      box.addEventListener("click", (e) => { if (e.target === box) box.close(); });
    }
  } else if (grid) {
    grid.closest("section").hidden = true;
  }

  /* ---------- Service tabs (WAI-ARIA tabs pattern) ---------- */
  document.querySelectorAll("[data-tabs]").forEach((root) => {
    const tabs = Array.from(root.querySelectorAll('[role="tab"]'));

    const select = (tab) => {
      tabs.forEach((t) => {
        const selected = t === tab;
        t.setAttribute("aria-selected", String(selected));
        t.tabIndex = selected ? 0 : -1;
        document.getElementById(t.getAttribute("aria-controls")).hidden = !selected;
      });
      tab.focus();
    };

    tabs.forEach((tab, i) => {
      tab.addEventListener("click", () => select(tab));
      tab.addEventListener("keydown", (e) => {
        const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
        if (step) select(tabs[(i + step + tabs.length) % tabs.length]);
        if (e.key === "Home") select(tabs[0]);
        if (e.key === "End") select(tabs[tabs.length - 1]);
      });
    });
  });

  /* ---------- WhatsApp ---------- */
  const waLink = (text) =>
    `https://wa.me/${config.whatsapp}${text ? `?text=${encodeURIComponent(text)}` : ""}`;

  const floatBtn = document.querySelector("[data-wa-float]");
  if (config.whatsapp) {
    floatBtn.href = waLink("Olá 2685 Finest!");
    floatBtn.target = "_blank";
    floatBtn.rel = "noopener";
  }

  /* ---------- Contact form → WhatsApp message ---------- */
  const form = document.querySelector("[data-contact-form]");
  const status = document.querySelector("[data-form-status]");

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    status.classList.remove("is-error");

    const name = form.elements.name;
    const message = form.elements.message;
    let valid = true;
    [name, message].forEach((field) => {
      const empty = !field.value.trim();
      field.setAttribute("aria-invalid", String(empty));
      if (empty) valid = false;
    });

    if (!valid) {
      status.textContent = "Preenche o nome e a mensagem, por favor.";
      status.classList.add("is-error");
      (name.value.trim() ? message : name).focus();
      return;
    }

    const text = [
      `Olá 2685 Finest! Sou o/a ${name.value.trim()}.`,
      `Assunto: ${form.elements.topic.value}`,
      `Barbeiro: ${form.elements.barber.value}`,
      "",
      message.value.trim()
    ].join("\n");

    if (config.whatsapp) {
      window.open(waLink(text), "_blank", "noopener");
      status.textContent = "A abrir o WhatsApp…";
      form.reset();
    } else {
      status.textContent = "O WhatsApp ainda não está configurado. Marca pelo Booksy.";
      status.classList.add("is-error");
    }
  });

  /* ---------- Plants: a breeze where the mouse passes ----------
     The plants are photos, so the photo itself bends: it is drawn on a WebGL grid whose
     points are damped springs. A moving pointer pushes the points near it the way it
     travels; they swing and settle. A resting pointer adds nothing.
     data-hang=".1": hangs from the top, the first 10% stays still.
     data-rim=".64": stands in a pot, everything below 64% stays still.
     Without WebGL (or opened from file://) the whole plant just sways a little. */
  const canHover = window.matchMedia("(hover: hover) and (prefers-reduced-motion: no-preference)").matches;

  if (canHover) {
    const STIFFNESS = 24;   // pull back to rest
    const DAMPING = 3.6;    // lower = longer, softer settling
    const COUPLING = 70;    // how much neighbouring points follow each other
    const REACH = 95;       // px around the pointer that feel the wind
    const PUSH = 1.3;       // strength of the wind
    const MAX = 16;         // px a leaf can travel
    const CELL = 14;        // px between grid points
    const PAD = 24;         // px of canvas around the photo, room for leaves to move

    const VERT = "attribute vec2 a; attribute vec2 d; uniform vec2 s; varying vec2 t;" +
      "void main(){ t = a / s; vec2 p = (a + d + " + PAD + ".0) / (s + " + PAD * 2 + ".0);" +
      "gl_Position = vec4(p.x * 2.0 - 1.0, 1.0 - p.y * 2.0, 0.0, 1.0); }";
    const FRAG = "precision mediump float; varying vec2 t; uniform sampler2D i; void main(){ gl_FragColor = texture2D(i, t); }";

    const program = (gl) => {
      const p = gl.createProgram();
      [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]].forEach(([type, src]) => {
        const sh = gl.createShader(type);
        gl.shaderSource(sh, src);
        gl.compileShader(sh);
        gl.attachShader(p, sh);
      });
      gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error("plant shader");
      return p;
    };

    const plants = Array.from(document.querySelectorAll(".plant")).map((el) => ({
      el, img: el.querySelector("img"), w: 0, h: 0, moving: false,
    }));

    // How freely a point moves: 0 where the plant is attached, 1 at the tips
    const freedom = (el, y) => {
      const t = el.dataset.rim
        ? (Number(el.dataset.rim) - y) / 0.4
        : (y - Number(el.dataset.hang || 0)) / 0.6;
      const c = Math.max(0, Math.min(1, t));
      return c * (2 - c);
    };

    const build = (p) => {
      const w = p.img.clientWidth;
      const h = p.img.clientHeight;
      const ratio = Math.min(window.devicePixelRatio || 1, 2);
      if (p.w === w && p.h === h && p.ratio === ratio) return;
      Object.assign(p, { w, h, ratio });

      p.cols = Math.ceil(w / CELL) + 1;
      p.rows = Math.ceil(h / CELL) + 1;
      const n = p.cols * p.rows;
      p.rest = new Float32Array(n * 2);
      p.off = new Float32Array(n * 2);
      p.vel = new Float32Array(n * 2);
      p.free = new Float32Array(n);
      p.gain = new Float32Array(n);
      for (let k = 0; k < n; k++) {
        const cx = (k % p.cols) / (p.cols - 1);
        const cy = Math.floor(k / p.cols) / (p.rows - 1);
        p.rest[k * 2] = cx * w;
        p.rest[k * 2 + 1] = cy * h;
        p.free[k] = freedom(p.el, cy);
        p.gain[k] = 0.5 + Math.random();   // uneven, so leaves don't move as one block
      }

      if (p.flat) return;
      try {
        if (!p.canvas) {
          p.canvas = document.createElement("canvas");
          p.gl = p.canvas.getContext("webgl", { alpha: true, premultipliedAlpha: true, antialias: true });
          if (!p.gl) throw new Error("no webgl");
          p.canvas.addEventListener("webglcontextlost", () => {
            p.flat = true;
            p.el.classList.remove("is-live");
            p.canvas.remove();
          });
        }
        const { gl, canvas } = p;
        canvas.width = Math.round((w + PAD * 2) * ratio);
        canvas.height = Math.round((h + PAD * 2) * ratio);
        canvas.style.cssText = `left:-${PAD}px;top:-${PAD}px;width:${w + PAD * 2}px;height:${h + PAD * 2}px`;
        gl.viewport(0, 0, canvas.width, canvas.height);

        // Scale the photo to its size on screen first, so it stays as sharp as the <img>
        const small = document.createElement("canvas");
        small.width = Math.round(w * ratio);
        small.height = Math.round(h * ratio);
        const ctx = small.getContext("2d");
        ctx.imageSmoothingQuality = "high";
        ctx.drawImage(p.img, 0, 0, small.width, small.height);

        if (!p.prog) {
          p.prog = program(gl);
          gl.useProgram(p.prog);
          gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
          [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach((k) => gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE));
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
          gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
          gl.enable(gl.BLEND);
          gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
          p.bufRest = gl.createBuffer();
          p.bufOff = gl.createBuffer();
          p.bufIndex = gl.createBuffer();
        }
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, small);
        gl.uniform2f(gl.getUniformLocation(p.prog, "s"), w, h);

        const index = [];
        for (let r = 0; r < p.rows - 1; r++) {
          for (let c = 0; c < p.cols - 1; c++) {
            const k = r * p.cols + c;
            index.push(k, k + 1, k + p.cols, k + 1, k + p.cols + 1, k + p.cols);
          }
        }
        p.count = index.length;
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, p.bufIndex);
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(index), gl.STATIC_DRAW);

        const attr = (name, buffer, data, usage) => {
          const at = gl.getAttribLocation(p.prog, name);
          gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
          gl.bufferData(gl.ARRAY_BUFFER, data, usage);
          gl.enableVertexAttribArray(at);
          gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
        };
        attr("a", p.bufRest, p.rest, gl.STATIC_DRAW);
        attr("d", p.bufOff, p.off, gl.DYNAMIC_DRAW);   // stays bound for draw()

        if (!canvas.isConnected) p.el.appendChild(canvas);
        draw(p);
        p.el.classList.add("is-live");
      } catch (err) {
        p.flat = true;
        if (p.canvas) p.canvas.remove();
        p.el.classList.remove("is-live");
        p.el.style.transformOrigin = p.el.dataset.rim ? "50% 100%" : "50% 0";
      }
    };

    const draw = (p) => {
      if (p.flat) {
        let sum = 0;
        for (let k = 0; k < p.free.length; k++) sum += p.off[k * 2];
        const lean = (sum / p.free.length) * (p.el.dataset.rim ? 0.3 : -0.3);
        p.el.style.transform = Math.abs(lean) > 0.01 ? `rotate(${lean.toFixed(2)}deg)` : "";
        return;
      }
      const { gl } = p;
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, p.off);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.drawElements(gl.TRIANGLES, p.count, gl.UNSIGNED_SHORT, 0);
    };

    const advance = (p, dt) => {
      const { off, vel, free, cols, rows } = p;
      let energy = 0;
      for (let k = 0; k < free.length; k++) {
        if (!free[k]) continue;
        const c = k % cols;
        const r = (k - c) / cols;
        const left = c ? k - 1 : k;
        const right = c < cols - 1 ? k + 1 : k;
        const up = r ? k - cols : k;
        const down = r < rows - 1 ? k + cols : k;
        for (let a = 0; a < 2; a++) {
          const o = off[k * 2 + a];
          const mean = (off[left * 2 + a] + off[right * 2 + a] + off[up * 2 + a] + off[down * 2 + a]) / 4;
          vel[k * 2 + a] += (-STIFFNESS * o + COUPLING * (mean - o) - DAMPING * vel[k * 2 + a]) * dt;
        }
      }
      for (let k = 0; k < free.length; k++) {
        const limit = MAX * free[k];
        for (let a = k * 2; a < k * 2 + 2; a++) {
          off[a] = Math.max(-limit, Math.min(limit, off[a] + vel[a] * dt));
          energy = Math.max(energy, Math.abs(off[a]), Math.abs(vel[a]) / 5);
        }
      }
      if (energy < 0.06) {
        off.fill(0);
        vel.fill(0);
        p.moving = false;
      }
    };

    let last = null;
    let running = false;
    let prevTime = 0;

    const step = (time) => {
      const dt = Math.max(0, Math.min((time - prevTime) / 1000, 1 / 30));
      prevTime = time;
      plants.forEach((p) => {
        if (!p.moving) return;
        advance(p, dt);
        draw(p);
      });
      running = plants.some((p) => p.moving);
      if (running) requestAnimationFrame(step);
    };

    document.addEventListener("pointermove", (e) => {
      const now = performance.now();
      const prev = last;
      last = { x: e.clientX, y: e.clientY, t: now };
      if (e.pointerType === "touch" || !prev || now - prev.t > 100) return;
      const dx = Math.max(-60, Math.min(60, e.clientX - prev.x));
      const dy = Math.max(-60, Math.min(60, e.clientY - prev.y));

      plants.forEach((p) => {
        if (!p.img.complete || !p.img.naturalWidth) return;
        const box = p.el.getBoundingClientRect();
        if (!box.width || e.clientX < box.left - REACH || e.clientX > box.right + REACH ||
            e.clientY < box.top - REACH || e.clientY > box.bottom + REACH) return;
        build(p);
        const x = e.clientX - box.left;
        const y = e.clientY - box.top;
        for (let k = 0; k < p.free.length; k++) {
          if (!p.free[k]) continue;
          const d = Math.hypot(x - p.rest[k * 2], y - p.rest[k * 2 + 1]);
          if (d > REACH) continue;
          const near = 1 - d / REACH;
          const push = PUSH * near * near * (3 - 2 * near) * p.free[k] * p.gain[k];
          p.vel[k * 2] += dx * push;
          p.vel[k * 2 + 1] += dy * push * 0.5;
          p.moving = true;
        }
      });

      if (!running && plants.some((p) => p.moving)) {
        running = true;
        prevTime = now;
        requestAnimationFrame(step);
      }
    }, { passive: true });
  }

  /* ---------- Footer year ---------- */
  const year = document.querySelector("[data-year]");
  if (year) year.textContent = new Date().getFullYear();
})();
