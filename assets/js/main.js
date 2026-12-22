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

  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  };

  /* ---------- Novidades: 3D poster carousel, from assets/data/news.js ----------
     Coverflow: the front poster is flat, the others turn towards it, in an endless loop.
     Arrows, dots, keyboard, dragging, or a click on a poster at the side change it.
     It advances every 5s and waits while hovered, focused or off screen.
     No autoplay with reduced motion.
     Effect inspired by Skiper UI's Carousel_003 (skiper-ui.com, by @gurvinder-singh02),
     written here without React or Swiper. */
  const news = Array.isArray(window.SITE_NEWS) ? window.SITE_NEWS : [];
  const flow = document.querySelector("[data-flow]");

  if (flow && news.length) {
    const stage = flow.querySelector("[data-flow-stage]");
    const dotsWrap = flow.querySelector("[data-flow-dots]");
    const captions = flow.querySelector("[data-flow-captions]");
    const controls = document.querySelector("[data-flow-controls]");
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const len = news.length;

    const slides = news.map((item, i) => {
      const card = el("div", "flow__card");
      const img = el("img");
      img.src = item.poster;
      img.alt = item.alt || item.title;
      img.width = 960;
      img.height = 1200;
      img.loading = "lazy";
      img.decoding = "async";
      card.append(img);
      stage.append(card);

      const caption = el("div", "flow__caption");
      caption.append(el("h3", "h3", item.title));
      if (item.text) caption.append(el("p", "", item.text));
      let link = null;
      if (item.cta && item.cta.href) {
        link = el("a", "btn btn--primary", item.cta.label);
        link.href = item.cta.href;
        if (/^https?:/.test(item.cta.href)) { link.target = "_blank"; link.rel = "noopener"; }
        caption.append(link);
      }
      captions.append(caption);

      const dot = el("button", "flow__dot");
      dot.type = "button";
      dot.setAttribute("aria-label", `Ver cartaz ${i + 1} de ${len}: ${item.title}`);
      dot.addEventListener("click", () => go(target + offset(i, target)));
      dotsWrap.append(dot);
      return { card, caption, dot, link };
    });

    const wrap = (n) => ((n % len) + len) % len;
    // Shortest way from position `from` to slide i, going round the loop
    const offset = (i, from) => {
      const d = wrap(i - from);
      return d > len / 2 ? d - len : d;
    };

    let pos = 0;       // where the carousel is now (fractions while it moves)
    let target = 0;    // where it is heading
    let frame = 0;
    let prevTime = 0;

    const place = () => {
      const width = slides[0].card.offsetWidth;
      slides.forEach(({ card }, i) => {
        const o = offset(i, pos);
        const far = Math.abs(o);
        const side = Math.sign(o);
        const turn = Math.min(far, 1) * 40 + Math.max(far - 1, 0) * 10;
        const x = side * (Math.min(far, 1) * 0.92 + Math.max(far - 1, 0) * 0.72) * width;
        card.style.transform = `translate3d(${x.toFixed(2)}px, 0, ${(-110 * far).toFixed(2)}px) rotateY(${(-side * turn).toFixed(2)}deg)`;
        card.style.zIndex = String(100 - Math.round(far * 10));
        card.style.opacity = String(Math.max(0, Math.min(1, (Math.min(len / 2, 3.4) - far) * 3)));
        card.style.setProperty("--shade", Math.min(far, 1).toFixed(3));
        card.style.setProperty("--from", side < 0 ? "90deg" : "270deg");
      });
    };

    const mark = () => {
      const active = wrap(Math.round(target));
      slides.forEach(({ card, caption, dot }, i) => {
        caption.classList.toggle("is-active", i === active);
        card.setAttribute("aria-hidden", i === active ? "false" : "true");
        dot.setAttribute("aria-current", i === active ? "true" : "false");
      });
    };

    const glide = (time) => {
      const dt = Math.max(0, Math.min((time - prevTime) / 1000, 1 / 20));
      prevTime = time;
      pos += (target - pos) * (1 - Math.exp(-7 * dt));
      if (Math.abs(target - pos) < 0.001) pos = target;
      place();
      frame = pos === target ? 0 : requestAnimationFrame(glide);
    };

    const settle = () => {
      if (reduceMotion) { pos = target; place(); return; }
      if (frame) return;
      prevTime = performance.now();
      frame = requestAnimationFrame(glide);
    };

    const go = (n) => {
      target = Math.round(n);
      mark();
      settle();
      restartAuto();
    };

    controls.querySelector("[data-flow-prev]").addEventListener("click", () => go(target - 1));
    controls.querySelector("[data-flow-next]").addEventListener("click", () => go(target + 1));
    stage.addEventListener("keydown", (e) => {
      if (e.key === "ArrowLeft") { e.preventDefault(); go(target - 1); }
      if (e.key === "ArrowRight") { e.preventDefault(); go(target + 1); }
    });

    // Drag or swipe; a press without movement is a click on that poster
    let drag = null;
    stage.addEventListener("pointerdown", (e) => {
      if (e.button !== 0) return;
      const card = e.target.closest(".flow__card");
      drag = { id: e.pointerId, x: e.clientX, from: pos, lastX: e.clientX, lastT: performance.now(), speed: 0, moved: false, card };
    });
    window.addEventListener("pointermove", (e) => {
      if (!drag || e.pointerId !== drag.id) return;
      const dx = e.clientX - drag.x;
      if (!drag.moved) {
        if (Math.abs(dx) < 6) return;
        drag.moved = true;
        cancelAnimationFrame(frame);
        frame = 0;
        drag.from = pos;
        stage.classList.add("is-dragging");
      }
      const now = performance.now();
      const step = (e.clientX - drag.lastX) / Math.max(1, now - drag.lastT);
      drag.speed = drag.speed * 0.6 + step * 0.4;   // px per ms
      drag.lastX = e.clientX;
      drag.lastT = now;
      pos = drag.from - dx / (slides[0].card.offsetWidth * 0.92);
      place();
    });
    const release = (e) => {
      if (!drag || e.pointerId !== drag.id) return;
      const { moved, card, from, lastT } = drag;
      const speed = performance.now() - lastT > 80 ? 0 : drag.speed;
      drag = null;
      stage.classList.remove("is-dragging");
      if (moved) {
        const flick = Math.max(-1, Math.min(1, speed * 0.9));
        const start = Math.round(from);
        go(Math.max(start - 3, Math.min(start + 3, Math.round(pos - flick))));
      } else if (card && e.type === "pointerup") {
        const i = slides.findIndex((s) => s.card === card);
        const away = offset(i, target);
        if (away) go(target + away);
        else if (slides[i].link) slides[i].link.click();   // the front poster opens its link
      }
    };
    window.addEventListener("pointerup", release);
    window.addEventListener("pointercancel", release);

    // Autoplay: any manual change restarts the 5s
    let timer = 0;
    let waiting = false;
    let onScreen = true;
    function restartAuto() {
      clearInterval(timer);
      if (len < 2 || reduceMotion) return;
      timer = setInterval(() => { if (!waiting && onScreen && !drag && !document.hidden) go(target + 1); }, 5000);
    }
    flow.addEventListener("pointerenter", (e) => { if (e.pointerType === "mouse") waiting = true; });
    flow.addEventListener("pointerleave", () => { waiting = false; });
    flow.addEventListener("focusin", (e) => { if (e.target.matches(":focus-visible")) waiting = true; });
    flow.addEventListener("focusout", () => { waiting = false; });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(([entry]) => { onScreen = entry.isIntersecting; }).observe(stage);
    }

    if (len < 2) { controls.hidden = true; dotsWrap.hidden = true; }
    window.addEventListener("resize", place);
    place();
    mark();
    restartAuto();
  } else if (flow) {
    flow.closest("section").hidden = true;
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

  /* ---------- Serviços: the receipt printer ----------
     The receipt prints the first time it is seen, when "Ver todos os preços" opens, and from the button on
     the printer. Browsers only allow sound after a first tap, click or key press on the page: before that
     the paper comes out in silence. */
  const till = document.querySelector("[data-till]");
  if (till) {
    const wrap = till.querySelector(".receipt-wrap");
    const printBtn = till.querySelector("[data-till-print]");
    const soundBtn = till.querySelector("[data-till-sound]");
    const more = till.querySelector(".menu__more");
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
    // [seconds, share of the paper that is out]: the motor's bursts in talao.mp3 (from design/posters/som.py)
    const LINES = [[0.05,0],[0.16,0.065],[0.205,0.065],[0.265,0.1],[0.31,0.1],[0.395,0.15],[0.421,0.15],[0.506,0.2],[0.532,0.2],[0.642,0.265],[0.66,0.265],[0.72,0.3],[0.746,0.3],[0.831,0.35],[0.849,0.35],[0.909,0.385],[0.954,0.385],[1.064,0.45],[1.09,0.45],[1.175,0.5],[1.201,0.5],[1.261,0.535],[1.279,0.535],[1.339,0.571],[1.384,0.571],[1.469,0.621],[1.495,0.621],[1.605,0.685],[1.631,0.685],[1.741,0.75],[1.767,0.75],[1.827,0.785],[1.845,0.785],[1.93,0.835],[1.975,0.835],[2.085,0.9],[2.111,0.9],[2.196,0.95],[2.214,0.95],[2.299,1.0]];
    const PRINT_TIME = 2.3;
    const CUT = 2.58;

    let soundOn = true;
    try { soundOn = localStorage.getItem("talao-som") !== "off"; } catch (e) { /* private window */ }
    let ctx = null;
    let buffer = null;
    let playing = null;
    let run = 0;

    // Wake the audio up inside a gesture, so it may also play later, when the receipt scrolls into view
    const unlock = () => {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return Promise.resolve();
      if (!ctx) {
        ctx = new Ctx();
        buffer = fetch("assets/audio/talao.mp3")
          .then((r) => r.arrayBuffer())
          .then((data) => new Promise((ok, no) => ctx.decodeAudioData(data, ok, no)))
          .catch(() => null);
      }
      return ctx.state === "running" ? Promise.resolve() : ctx.resume().catch(() => {});
    };
    ["pointerup", "touchend", "click", "keydown"].forEach((type) => document.addEventListener(type, unlock, { passive: true }));

    const hush = () => { if (playing) { try { playing.stop(); } catch (e) { /* already over */ } playing = null; } };
    // Plays from `from` seconds in; resolves once it has started, or straight away when it can't
    const play = async (from) => {
      hush();
      if (!soundOn || !ctx) return;
      const id = run;
      const ready = (async () => { await unlock(); return buffer; })();
      const clip = await Promise.race([ready, new Promise((ok) => setTimeout(ok, 400, null))]);
      if (!clip || !soundOn || id !== run || ctx.state !== "running") return;
      const gain = ctx.createGain();
      gain.gain.value = 0.4;
      playing = ctx.createBufferSource();
      playing.buffer = clip;
      playing.connect(gain).connect(ctx.destination);
      playing.start(0, from);
    };
    const busy = (seconds, id) => {
      till.classList.add("is-printing");
      setTimeout(() => { if (id === run) till.classList.remove("is-printing"); }, seconds * 1000);
    };

    const print = async () => {
      const id = ++run;
      if (calm.matches || !wrap.animate) {
        till.classList.remove("is-waiting");
        return play(0);
      }
      wrap.getAnimations().forEach((a) => a.cancel());
      if (!till.classList.contains("is-waiting")) {   // tear the old one off first
        await wrap.animate([{ transform: "none", opacity: 1 }, { transform: "translateY(3rem) rotate(1.5deg)", opacity: 0 }], { duration: 260, easing: "ease-in" }).finished.catch(() => {});
        if (id !== run) return;
        till.classList.add("is-waiting");
      }
      await play(0);
      if (id !== run) return;
      busy(CUT, id);
      const frames = [[0, 0], ...LINES].map(([t, out]) => ({ offset: Math.min(t / PRINT_TIME, 1), transform: `translateY(${(out - 1) * 100}%)` }));
      wrap.animate([...frames, { offset: 1, transform: "none" }], { duration: PRINT_TIME * 1000 });
      till.classList.remove("is-waiting");
    };

    printBtn.hidden = soundBtn.hidden = false;
    const showSound = () => soundBtn.setAttribute("aria-pressed", String(soundOn));
    showSound();
    printBtn.addEventListener("click", () => { unlock(); print(); });
    soundBtn.addEventListener("click", () => {
      soundOn = !soundOn;
      showSound();
      if (!soundOn) hush();
      try { localStorage.setItem("talao-som", soundOn ? "on" : "off"); } catch (e) { /* private window */ }
    });
    more.addEventListener("toggle", () => {
      const id = ++run;
      till.classList.remove("is-printing", "is-waiting");
      if (!more.open) return hush();
      unlock();
      play(CUT - 1.45);   // the last stretch, so the cut lands when the paper stops
      if (!calm.matches) busy(1.2, id);
    });

    if ("IntersectionObserver" in window && !calm.matches) {
      till.classList.add("is-waiting");
      const io = new IntersectionObserver(([entry]) => {
        if (!entry.isIntersecting) return;
        io.disconnect();
        if (till.classList.contains("is-waiting")) print();
      }, { rootMargin: "0px 0px -40% 0px" });
      io.observe(till);
      wrap.addEventListener("focusin", () => till.classList.remove("is-waiting"), { once: true });
      window.addEventListener("beforeprint", () => till.classList.remove("is-waiting"));
    }
  }

  /* ---------- Footer year ---------- */
  const year = document.querySelector("[data-year]");
  if (year) year.textContent = new Date().getFullYear();
})();
