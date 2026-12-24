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

  /* ---------- Galeria: photos under shaving foam, from assets/data/gallery.js ----------
     One sheet of foam covers all the photos, with a frog drawn by finger over each face. On arrival the razor
     makes one pass along the line of eyes; the rest is for the visitor: move the mouse or swipe a finger to shave,
     click or tap a photo to have it finished. The foam is a height map lit in WebGL: `mask` holds what was shaved,
     `draw` the finger lines. It only redraws while something changes. */
  const gallery = Array.isArray(window.SITE_GALLERY) ? window.SITE_GALLERY : [];
  const wall = document.querySelector("[data-foam]");

  if (wall && gallery.length) {
    const list = wall.querySelector("[data-gallery]");
    gallery.forEach((g) => {
      const item = el("li", "foam__photo");
      const img = el("img");
      img.src = g.image;
      img.alt = g.alt || "";
      img.loading = "lazy";
      img.decoding = "async";
      img.draggable = false;
      const [ex, ey] = g.eyes || [0.5, 0.45];
      item.style.setProperty("--ex", ex);
      item.style.setProperty("--ey", ey);
      item.style.setProperty("--zoom", g.zoom || 1.1);
      item.append(img);
      if (g.title) {
        const cap = el("p");
        cap.append(el("strong", "", g.title));
        if (g.subtitle) cap.append(g.subtitle);
        item.append(cap);
      }
      list.append(item);
    });
    startFoam();
  } else if (wall) {
    wall.closest("section").hidden = true;
  }

  function startFoam() {
    const layer = wall.querySelector("[data-foam-layer]");
    const razor = wall.querySelector("[data-foam-razor]");
    const bar = document.querySelector("[data-foam-bar]");
    const list = wall.querySelector("[data-gallery]");
    const allBtn = document.querySelector("[data-foam-all]");
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
    const gl = layer.getContext("webgl", { alpha: true, premultipliedAlpha: true, antialias: false });
    if (!gl) return;

    const VERT = "attribute vec2 p;varying vec2 uv;void main(){uv=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}";
    const FRAG = `
      precision highp float;
      varying vec2 uv;
      uniform sampler2D foam, mask, draw;
      uniform vec2 size;      // of the wall, in css px
      uniform float unit;     // 1 on a big wall, smaller on phones: scales everything about the foam
      float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
        return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
      float shaved(vec2 px){ vec2 e = 3.6 * unit / size, c = px / size;
        return (texture2D(mask, c).r * 2. + texture2D(mask, c + vec2(e.x, 0)).r + texture2D(mask, c - vec2(e.x, 0)).r + texture2D(mask, c + vec2(0, e.y)).r + texture2D(mask, c - vec2(0, e.y)).r) / 6.; }
      vec2 tile(vec2 px){ return px / (unit * vec2(1500., 750.)); }
      // height of the foam in px: its edge, the finger lines and, through the brightness of the photo, its puffs
      float height(vec2 px){
        vec2 q = px / unit;
        float s = shaved(px), c = 1. - s;
        float ragged = (noise(q * .07) - .5) * .8 + (noise(q * .23) - .5) * .4;
        float body = smoothstep(.25, .95, c + ragged * s * c * 3.);
        vec3 d = texture2D(draw, px / size).rgb;
        return body * (20. + d.g * 6. - d.r * 15.) + 9. * smoothstep(.08, .5, s) * smoothstep(.92, .5, s);
      }
      void main(){
        vec2 px = uv * size;
        float h = height(px), e = 1.5 * unit;
        vec2 g = vec2(height(px + vec2(e, 0)) - height(px - vec2(e, 0)), height(px + vec2(0, e)) - height(px - vec2(0, e))) / (2. * e) * unit;
        vec3 n = normalize(vec3(-g * .8, 1.)), L = normalize(vec3(-.5, -.7, .62));
        float light = dot(n, L) - L.z;                                        // 0 where the foam is flat
        vec3 col = texture2D(foam, tile(px)).rgb;
        float groove = texture2D(draw, px / size).r;
        col = mix(col, vec3(.93, .95, .94), groove * .5);                     // the finger smooths what it touches
        col *= 1. + (light < 0. ? max(light, -.75) * .32 : light * .12);
        col = mix(col, col * vec3(.93, .955, .94), clamp(-light * 1.4, 0., 1.) + groove * .25);   // shade leans to the green of the room
        float a = smoothstep(3., 7.5, h);
        // shadow of the foam on the photo, away from the light
        float sh = (1. - a) * (.34 * smoothstep(.2, .85, 1. - shaved(px + vec2(-6., -9.) * unit)) + .22 * smoothstep(.1, .8, 1. - shaved(px + vec2(-13., -19.) * unit)));
        gl_FragColor = vec4(min(col, 1.) * a, a + sh);
      }`;
    const compile = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const prog = gl.createProgram();
    gl.attachShader(prog, compile(gl.VERTEX_SHADER, VERT));
    gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, FRAG));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return;
    gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(gl.getAttribLocation(prog, "p"));
    gl.vertexAttribPointer(gl.getAttribLocation(prog, "p"), 2, gl.FLOAT, false, 0, 0);
    const texture = (unit, name, wrap = gl.CLAMP_TO_EDGE) => {
      const t = gl.createTexture();
      gl.activeTexture(gl.TEXTURE0 + unit);
      gl.bindTexture(gl.TEXTURE_2D, t);
      [[gl.TEXTURE_WRAP_S, wrap], [gl.TEXTURE_WRAP_T, wrap], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(([k, v]) => gl.texParameteri(gl.TEXTURE_2D, k, v));
      gl.uniform1i(gl.getUniformLocation(prog, name), unit);
      return (canvas) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, canvas); };
    };
    const sendMask = texture(0, "mask");
    const sendDraw = texture(1, "draw");
    const sendFoam = texture(2, "foam", gl.REPEAT);   // 2048 x 1024, tiles both ways
    const uSize = gl.getUniformLocation(prog, "size");
    const uUnit = gl.getUniformLocation(prog, "unit");

    const mask = document.createElement("canvas");
    const mctx = mask.getContext("2d");
    const SCALE = 0.32;            // mask pixels per css px: its softness is the slope of the foam
    const COLS = 10, ROWS = 12;   // cells per photo, to know how much of it is shaved
    let W = 0, H = 0, cols = 4, rows = 1, pw = 0, ph = 0, unit = 1, blade = 100;
    let cells = [];
    let done = [];
    let dirty = true, queued = false;

    const draw = () => {
      queued = false;
      if (!dirty || !W) return;
      dirty = false;
      sendMask(mask);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    };
    const refresh = () => { dirty = true; if (!queued) { queued = true; requestAnimationFrame(draw); } };

    /* A frog's face as a finger would draw it: a few thick lines that swell, overshoot and never close neatly.
       Points are in units of the face's size, from its centre. */
    const FACES = [
      { mouth: [[-.86, .1], [-.55, .34], [-.1, .43], [.4, .37], [.84, .06]], look: .06 },
      { mouth: [[-.82, .26], [-.4, .3], [.05, .27], [.45, .3], [.84, .2]], look: -.08, lid: true },
      { mouth: [[-.86, .08], [-.5, .33], [0, .41], [.5, .32], [.86, .08]], look: 0, tongue: true },
      { mouth: [[-.8, .32], [-.35, .3], [.1, .31], [.5, .2], [.84, -.02]], look: .1, lid: true }
    ];
    const frog = (ctx, cx, cy, s, i) => {
      let seed = 7 + i * 13;
      const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647 - 0.5; };
      rnd(); rnd();
      const f = FACES[i % FACES.length];
      const arc = (x, y, rx, ry, from, to, n = 16) => Array.from({ length: n + 1 }, (_, k) => {
        const a = from + (to - from) * k / n;
        return [x + Math.cos(a) * rx, y + Math.sin(a) * ry];
      });
      // the outline in one go: up the left cheek, round one eye, across, round the other, down and under the chin
      const lines = [
        [[-.62, .72], [-.98, .52], [-1.12, .16], [-1.02, -.16], ...arc(-.56, -.56, .38, .38, Math.PI * .8, Math.PI * 2.12, 12), [0, -.4], ...arc(.56, -.58, .38, .38, Math.PI * .88, Math.PI * 2.2, 12), [1.04, -.16], [1.13, .18], [.97, .55], [.55, .78], [0, .86], [-.5, .8], [-.7, .7]],
        f.mouth,
        [[-.13, -.06], [-.11, -.03]], [[.13, -.07], [.15, -.04]]
      ];
      [-.56, .56].forEach((x) => {   // the flat pupil of a frog, and a sleepy lid
        lines.push([[x - .1 + f.look, -.53], [x + f.look, -.52], [x + .1 + f.look, -.53]]);
        if (f.lid) lines.push([[x - .34, -.68 + rnd() * .04], [x, -.71], [x + .34, -.67 + rnd() * .04]]);
      });
      if (f.tongue) lines.push([[.16, .43], [.15, .6], [.28, .7], [.41, .6], [.4, .38]]);
      const strokes = lines.map((pts) => {
        // drift, then a smooth line through the points
        const p = pts.map(([x, y]) => [cx + (x + rnd() * .035) * s, cy + (y + rnd() * .035) * s]);
        const path = new Path2D();
        path.moveTo(...p[0]);
        for (let k = 1; k < p.length - 1; k++) path.quadraticCurveTo(p[k][0], p[k][1], (p[k][0] + p[k + 1][0]) / 2, (p[k][1] + p[k + 1][1]) / 2);
        path.lineTo(...p[p.length - 1]);
        return [path, .9 + rnd() * .28];
      });
      ctx.lineCap = ctx.lineJoin = "round";
      ctx.globalCompositeOperation = "lighter";
      // green: the lip pushed up beside the finger. red: the groove
      [["#001a00", [.25, .225, .2, .18, .16, .14]], ["#240000", [.135, .12, .105, .09, .075, .06, .045]]].forEach(([color, widths]) => {
        ctx.strokeStyle = color;
        strokes.forEach(([path, swell]) => widths.forEach((w) => { ctx.lineWidth = w * swell * s; ctx.stroke(path); }));
      });
      ctx.globalCompositeOperation = "source-over";
    };

    // Slow graphics get a coarser foam instead of a slow razor
    let sharp = Math.min(window.devicePixelRatio || 1, 1.5), slow = 0;
    const resolution = () => {
      layer.width = Math.round(W * sharp);
      layer.height = Math.round(H * sharp);
      gl.viewport(0, 0, layer.width, layer.height);
    };
    const pace = (ms) => {
      if (ms > 45 && ++slow > 4 && sharp > .7) { slow = 0; sharp = Math.max(.7, sharp * .7); resolution(); refresh(); }
    };

    const layout = () => {
      const r = wall.getBoundingClientRect();
      if (!r.width || (Math.abs(r.width - W) < 1 && Math.abs(r.height - H) < 1)) return;
      const kept = W ? done.slice() : [];
      W = r.width;
      H = r.height;
      cols = getComputedStyle(list).gridTemplateColumns.split(" ").length;
      rows = Math.ceil(gallery.length / cols);
      pw = W / cols;
      ph = H / rows;
      unit = Math.min(1, Math.max(.5, ph / 560));
      blade = ph * .27;
      wall.style.setProperty("--razor", `${blade * 1.1}px`);
      resolution();
      gl.uniform2f(uSize, W, H);
      gl.uniform1f(uUnit, unit);
      mask.width = Math.round(W * SCALE);
      mask.height = Math.round(H * SCALE);
      const art = document.createElement("canvas");
      art.width = Math.round(W);
      art.height = Math.round(H);
      const actx = art.getContext("2d");
      actx.fillStyle = "#000";
      actx.fillRect(0, 0, W, H);
      gallery.forEach((_, i) => frog(actx, pw * (i % cols + .5), ph * (Math.floor(i / cols) + .49), Math.min(pw * .335, ph * .3), i));
      sendDraw(art);
      cover();
      kept.forEach((d, i) => { if (d) clearPhoto(i, 1); });
      refresh();
    };
    const list_ = () => wall.querySelector("[data-gallery]");

    const cover = () => {
      mctx.fillStyle = "#000";
      mctx.globalAlpha = 1;
      mctx.fillRect(0, 0, mask.width, mask.height);
      cells = gallery.map(() => new Uint8Array(COLS * ROWS));
      done = gallery.map(() => false);
      wall.classList.add("is-foamy");
      allBtn.textContent = "Rapar tudo";
      bar.classList.remove("is-done");
    };
    const clearPhoto = (i, amount) => {
      mctx.globalAlpha = amount;
      mctx.fillStyle = "#fff";
      const x = i % cols, y = Math.floor(i / cols);
      mctx.fillRect(Math.floor(x * pw * SCALE), Math.floor(y * ph * SCALE), Math.ceil(pw * SCALE) + 1, Math.ceil(ph * SCALE) + 1);
      mctx.globalAlpha = 1;
      done[i] = true;
      if (done.every(Boolean)) {
        wall.classList.remove("is-foamy");
        allBtn.textContent = "Pôr espuma outra vez";
        bar.classList.add("is-done");
        hideRazor();
      }
    };
    // what is left of a nearly finished photo melts away
    const melt = (i) => {
      if (done[i]) return;
      let n = 0;
      const step = () => {
        clearPhoto(i, calm.matches ? 1 : .09);
        refresh();
        if (++n < 40 && !calm.matches) requestAnimationFrame(step); else { clearPhoto(i, 1); refresh(); }
      };
      step();
    };

    /* One stroke of the blade from a to b */
    const shave = (a, b) => {
      mctx.strokeStyle = "#fff";
      mctx.lineCap = "round";
      [[1, .3], [.95, .5], [.9, 1]].forEach(([w, alpha]) => {
        mctx.globalAlpha = alpha;
        mctx.lineWidth = blade * w * SCALE;
        mctx.beginPath();
        mctx.moveTo(a[0] * SCALE, a[1] * SCALE);
        mctx.lineTo(b[0] * SCALE + .01, b[1] * SCALE);
        mctx.stroke();
      });
      mctx.globalAlpha = 1;
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]), steps = Math.max(1, Math.ceil(len / (blade * .3))), r = blade * .45;
      for (let k = 0; k <= steps; k++) {
        const x = a[0] + (b[0] - a[0]) * k / steps, y = a[1] + (b[1] - a[1]) * k / steps;
        gallery.forEach((_, i) => {
          if (done[i]) return;
          const px = (i % cols) * pw, py = Math.floor(i / cols) * ph, cw = pw / COLS, ch = ph / ROWS;
          if (x < px - r || x > px + pw + r || y < py - r || y > py + ph + r) return;
          for (let cy = Math.max(0, Math.floor((y - r - py) / ch)); cy <= Math.min(ROWS - 1, Math.floor((y + r - py) / ch)); cy++)
            for (let cx = Math.max(0, Math.floor((x - r - px) / cw)); cx <= Math.min(COLS - 1, Math.floor((x + r - px) / cw)); cx++)
              if (Math.hypot(px + (cx + .5) * cw - x, py + (cy + .5) * ch - y) < r) cells[i][cy * COLS + cx] = 1;
          if (cells[i].reduce((s, v) => s + v, 0) > COLS * ROWS * .72) melt(i);
        });
      }
      refresh();
    };

    /* The razor is pulled by its handle, so the handle points where it is going */
    let angle = 0, turned = false;
    const showRazor = (p, dx, dy, quick) => {
      if (Math.hypot(dx, dy) > 1.5) {
        const want = Math.atan2(-dx, dy);
        let d = want - angle;
        d = Math.atan2(Math.sin(d), Math.cos(d));
        angle += d * (quick || !turned ? 1 : Math.min(1, Math.hypot(dx, dy) / 60));
        turned = true;
      }
      const w = blade * 1.1;
      razor.style.transform = `translate(${p[0] - w / 2}px, ${p[1] - w * 2.25 * .118}px) rotate(${angle}rad)`;
      razor.classList.add("is-on");
    };
    const hideRazor = () => { razor.classList.remove("is-on"); turned = false; };

    let auto = 0;       // running automatic pass, 0 when the visitor has the razor
    const along = (points, speed, id) => new Promise((ok) => {
      let k = 0, at = points[0].slice(), last = performance.now();
      const step = (now) => {
        if (id !== auto) return ok(false);
        pace(now - last);
        let left = Math.min(150, now - last) * speed;
        last = now;
        const from = at.slice();
        while (left > 0 && k < points.length - 1) {
          const to = points[k + 1], d = Math.hypot(to[0] - at[0], to[1] - at[1]), go = Math.min(d, left), prev = at.slice();
          if (d > 0) at = [at[0] + (to[0] - at[0]) * go / d, at[1] + (to[1] - at[1]) * go / d];
          shave(prev, at);
          left -= go || .001;
          if (go >= d) k++;
        }
        showRazor(at, at[0] - from[0], at[1] - from[1]);
        if (k >= points.length - 1) return ok(true);
        requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    });

    /* Arrival: one pass along the eyes, row by row */
    const firstPass = async () => {
      const id = ++auto;
      for (let r = 0; r < rows; r++) {
        const y = ph * (r + .385), pts = [];
        for (let k = 0; k <= 24; k++) pts.push([-blade + (W + blade * 2) * k / 24, y + Math.sin(k * .9 + r) * ph * .012]);
        if (r % 2) pts.reverse();
        if (calm.matches) { for (let k = 1; k < pts.length; k++) shave(pts[k - 1], pts[k]); continue; }
        turned = false;
        if (!await along(pts, W / 1500, id)) return;
      }
      hideRazor();
      if (id === auto) auto = 0;
    };
    /* Finish one photo: down and up in vertical strokes */
    const finish = async (i) => {
      if (done[i]) return;
      if (calm.matches) return melt(i);
      const id = ++auto, x0 = (i % cols) * pw, y0 = Math.floor(i / cols) * ph, n = Math.ceil(pw / (blade * .8)), pts = [];
      for (let k = 0; k < n; k++) {
        const x = x0 + pw * (k + .5) / n, ends = [[x, y0 + blade * .1], [x, y0 + ph - blade * .1]];
        pts.push(...(k % 2 ? ends.reverse() : ends));
      }
      const ok = await along(pts, ph * n / 900, id);
      if (!ok) return;
      melt(i);
      hideRazor();
      auto = 0;
    };

    const where = (e) => { const r = wall.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
    let last = null, down = null;
    wall.addEventListener("pointermove", (e) => {
      const p = where(e);
      if (done.every(Boolean)) return;
      if (e.pointerType !== "mouse" && !down) return;
      auto = 0;
      if (last) {
        shave(last, p);
        showRazor(p, p[0] - last[0], p[1] - last[1]);
      }
      last = p;
    });
    wall.addEventListener("pointerdown", (e) => { down = where(e); if (e.pointerType !== "mouse") last = down; });
    const lift = (e) => { down = null; if (e.pointerType !== "mouse") { last = null; hideRazor(); } };
    wall.addEventListener("pointerup", lift);
    wall.addEventListener("pointercancel", lift);
    wall.addEventListener("pointerleave", () => { last = null; down = null; if (!auto) hideRazor(); });
    wall.addEventListener("click", (e) => {
      const p = where(e), i = Math.floor(p[1] / ph) * cols + Math.floor(p[0] / pw);
      if (i < gallery.length) finish(i);
    });
    allBtn.addEventListener("click", async () => {
      if (done.every(Boolean)) { cover(); refresh(); return firstPass(); }
      auto = 0;
      for (let i = 0; i < gallery.length; i++) { if (done[i]) continue; melt(i); if (!calm.matches) await new Promise((ok) => setTimeout(ok, 160)); }
    });
    layer.addEventListener("webglcontextlost", () => { layer.hidden = razor.hidden = bar.hidden = true; wall.classList.remove("is-foamy"); });

    const foam = new Image();
    foam.onload = () => {
      sendFoam(foam);
      layer.hidden = razor.hidden = bar.hidden = false;
      layout();
      if ("ResizeObserver" in window) new ResizeObserver(layout).observe(wall); else window.addEventListener("resize", layout);
      if ("IntersectionObserver" in window && !calm.matches) {
        const io = new IntersectionObserver(([entry]) => {
          if (!entry.isIntersecting) return;
          io.disconnect();
          if (!last) firstPass();
        }, { threshold: .45 });
        io.observe(wall);
      } else {
        firstPass();
      }
    };
    // fetched only when the gallery is getting close
    const load = () => {
      const photos = [...list.querySelectorAll("img")];
      photos.forEach((img) => { img.loading = "eager"; });
      const ready = Promise.all(photos.map((img) => (img.decode ? img.decode().catch(() => {}) : null)));
      Promise.race([ready, new Promise((ok) => setTimeout(ok, 4000))]).then(() => { foam.src = "assets/images/gallery/espuma.webp"; });
    };
    if ("IntersectionObserver" in window) {
      const near = new IntersectionObserver(([entry]) => { if (entry.isIntersecting) { near.disconnect(); load(); } }, { rootMargin: "1200px 0px" });
      near.observe(wall);
    } else {
      load();
    }
  }

  /* ---------- Avaliações: one head per review ----------
     The counts come from the three answer buttons in index.html. Everyone nods when the section arrives and when the
     mouse passes over them; an answer button leaves only its own people in colour, and they answer again.
     The heads are renders (design/posters/cabecas.py): one column per haircut, seven rows of nodding and a row of
     capes, plus a last column where the first haircut turns the head. */
  const crowd = document.querySelector("[data-crowd]");
  if (crowd) startCrowd();

  function startCrowd() {
    const section = crowd.closest("[data-reviews]");
    const buttons = [...section.querySelectorAll("[data-answer]")];
    const ctx = crowd.getContext("2d");
    if (!ctx) return;
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
    const NODS = 7, TURNS = 5;
    const CELL = 240, HEAD = 166, CAPE = 230;  // sheet: width of a column, height of a head row and of the cape row under them
    const FOG = "#f2f4f0";
    // How often each column of the sheet sits down (fade, taper, buzz, afro, curls, bleached, mullet, bald, grey, kid, lines, bun, ginger)
    const WEIGHTS = [22, 14, 9, 8, 11, 6, 6, 5, 7, 7, 8, 4, 4];

    // Same people in the same seats on every visit
    let seed = 2685;
    const random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    const pick = () => {
      let n = random() * WEIGHTS.reduce((a, b) => a + b, 0);
      return WEIGHTS.findIndex((w) => (n -= w) < 0);
    };

    const count = Object.fromEntries(buttons.map((b) => [b.dataset.answer, Number(b.dataset.count)]));
    const total = count.sim + count.quase + count.nao;
    const people = Array.from({ length: total }, () => ({
      answer: "sim", cut: pick(), flip: random() < .5, dx: random() - .5, dy: random() - .5, tall: random() - .5,
      ghost: 0, start: -1, strength: 1, rest: 0
    }));
    /* The few who didn't say yes get seats where nobody's head is in front of theirs */
    function placeAnswers(rows) {
      people.forEach((p) => { p.answer = "sim"; });
      const clear = (p) => Math.min(1, ...people.filter((q) => q.row < p.row && q.row >= p.row - 2).map((q) => Math.abs(q.x - p.x) / q.size));
      const seat = (answer, n, from, to) => {
        for (let i = 0; i < n; i++) {
          const row = Math.round((from + (to - from) * (n > 1 ? i / (n - 1) : 0)) * rows);
          const side = ((i * .382 + .3) % 1) * width;       // spread from left to right as well
          const free = people.filter((p) => p.row === row && p.answer === "sim" && p.x > p.size * .6 && p.x < width - p.size * .6);
          const best = free.sort((p, q) => (clear(q) - Math.abs(q.x - side) / width * .4) - (clear(p) - Math.abs(p.x - side) / width * .4))[0];
          if (best) best.answer = answer;
        }
      };
      seat("nao", count.nao, .5, .5);
      seat("quase", count.quase, .25, .75);
    }

    let sheets = null;      // [scale, colour sheet, faded sheet], largest first
    let selected = null, veil = 0;
    let width = 0, height = 0, ratio = 1, frame = 0;

    /* Rows get smaller towards the back; the number of rows follows from the width */
    function layout() {
      const w = section.clientWidth;
      if (w === width) return;
      width = w;
      const front = Math.min(150, Math.max(62, w / 11.5));
      const shrink = w < 700 ? .955 : .93;
      const rows = [];
      let left = total;
      for (let size = front; left > 0; size *= shrink) {
        const n = Math.max(1, Math.round(w / (size * .9)));
        rows.push({ size, n: Math.min(n, left), fits: n });
        left -= n;
      }
      // the last row would be half empty: spread its people over the others
      const last = rows[rows.length - 1];
      if (rows.length > 1 && last.n < last.fits * .8) {
        rows.pop();
        for (let i = 0; i < last.n; i++) rows[rows.length - 1 - (i % rows.length)].n++;
      }
      let foot = 0, index = 0;
      rows.forEach((row, r) => {
        // both ends of a row reach the edge, and every other row starts half a seat later
        const gap = w / (row.n - .35);
        for (let i = 0; i < row.n; i++) {
          const p = people[index++];
          p.row = r;
          p.size = row.size * (1 + p.tall * .07);
          p.x = gap * (i + (r % 2 ? .5 : .15)) + p.dx * gap * .1;
          p.up = foot + p.dy * row.size * .07;
          p.haze = .42 * Math.pow(r / rows.length, 1.4);
        }
        foot += row.size * .47;
      });
      placeAnswers(rows.length);
      const back = rows[rows.length - 1].size;
      height = Math.ceil(foot - back * .47 + back * 1.2);
      ratio = Math.min(2, window.devicePixelRatio || 1);
      crowd.width = Math.round(w * ratio);
      crowd.height = Math.round(height * ratio);
      crowd.style.height = height + "px";
      draw();
    }

    /* Where a head is at a moment: down = 0..1 of the nod, turn = -1..1 */
    const NOD = 1150, TURN = 1500;
    function pose(p, now) {
      const t = p.start < 0 ? -1 : now - p.start;
      if (p.answer === "nao") {
        if (t < 0 || t > TURN) return { turn: p.rest, moving: t >= 0 && t < TURN };
        const k = t / TURN;
        return { turn: Math.sin(k * Math.PI * 5) * Math.sin(k * Math.PI) ** .6, moving: true };
      }
      const full = p.answer === "quase" ? .38 : 1;
      if (t < 0 || t > NOD) return { down: p.rest * full, moving: false };
      const k = t / NOD;                      // a deep nod and a smaller one after it
      const first = Math.sin(Math.min(1, k / .55) * Math.PI), second = k > .55 ? Math.sin((k - .55) / .45 * Math.PI) * .5 : 0;
      return { down: Math.max(first, second) * full * p.strength, moving: true };
    }

    function draw(now = performance.now()) {
      if (!sheets) return false;
      let busy = false;
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      ctx.clearRect(0, 0, width, height);
      ctx.imageSmoothingQuality = "high";
      const veiled = selected && selected !== "sim" ? 1 : 0;
      veil = calm.matches ? veiled : veil + Math.max(-.09, Math.min(.09, veiled - veil));
      for (let i = people.length - 1; i >= 0; i--) {
        const p = people[i];
        // cape green behind the rows, so no daylight shows between two shoulders
        if (i < people.length - 1 && p.row === people[people.length - 1].row - 1 && people[i + 1].row > p.row) {
          const top = height - p.up - p.size * .1;
          for (const [alpha, colour] of [[1, "#3b5834"], [Math.max(veil * .84, .12), FOG]]) {
            ctx.globalAlpha = alpha; ctx.fillStyle = colour; ctx.fillRect(0, top, width, height - top);
          }
          ctx.globalAlpha = 1;
        }
        const at = pose(p, now);
        const waiting = p.start > now;
        if (at.moving || waiting) busy = true;
        const goal = selected && p.answer !== selected ? 1 : 0;
        if (p.ghost !== goal) {
          p.ghost = calm.matches ? goal : p.ghost + Math.sign(goal - p.ghost) * Math.min(.09, Math.abs(goal - p.ghost));
          busy = busy || p.ghost !== goal;
        }
        const faded = Math.max(p.ghost, selected ? 0 : p.haze);
        const w = p.size, unit = w / CELL, x = p.x - w / 2, y = height - p.up - w * 1.08;
        const need = unit * ratio;
        const sheet = sheets.find((s, n) => n === sheets.length - 1 || sheets[n + 1][0] < need);
        const k = sheet[0];
        const part = (image, col, top, tall, at, flip) => {
          ctx.save();
          if (flip) { ctx.translate(2 * p.x, 0); ctx.scale(-1, 1); }
          ctx.drawImage(image, col * CELL * k, top * k, CELL * k, tall * k, x, y + at * unit, w, tall * unit);
          ctx.restore();
        };
        const paint = (image) => {
          const no = p.answer === "nao";       // always the first haircut, the only one with turned heads
          const n = no ? Math.round(Math.abs(at.turn) * TURNS) : 0;
          part(image, no ? 0 : p.cut, NODS * HEAD + 6.5, CAPE - 6.5, HEAD - 5.5, p.flip && !no);
          if (n) part(image, WEIGHTS.length, (n - 1) * HEAD + 2, HEAD - 2, -2, at.turn < 0);
          else part(image, no ? 0 : p.cut, (no ? 0 : Math.round(at.down * (NODS - 1))) * HEAD + 2, HEAD - 2, -2, p.flip && !no);
        };
        if (faded < 1) paint(sheet[1]);
        if (faded > 0) { ctx.globalAlpha = faded; paint(sheet[2]); ctx.globalAlpha = 1; }
      }
      return busy;
    }

    const run = () => { if (!frame) frame = requestAnimationFrame(tick); };
    function tick(now) { frame = 0; if (draw(now)) run(); }

    function answer(p, delay = 0) {
      const now = performance.now();
      if (p.start >= 0 && now < p.start + (p.answer === "nao" ? TURN : NOD)) return;
      p.start = now + delay;
      p.strength = .7 + Math.random() * .3;
    }

    /* The question goes round: the front rows answer first */
    function ask(who) {
      if (calm.matches) return;
      const group = people.filter((p) => !who || p.answer === who);
      group.forEach((p) => {
        p.start = -1;
        answer(p, group.length < 12 ? 250 + Math.random() * 250 : p.row * 55 + Math.random() * 420);
      });
      run();
    }

    buttons.forEach((button) => button.addEventListener("click", () => {
      selected = selected === button.dataset.answer ? null : button.dataset.answer;
      buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.answer === selected)));
      if (calm.matches) people.forEach((p) => { p.rest = selected === p.answer ? .7 : 0; });
      ask(selected);
      run();
    }));

    /* Whoever the pointer touches answers */
    function touch(event) {
      if (calm.matches) return;
      const box = crowd.getBoundingClientRect();
      const x = event.clientX - box.left, y = event.clientY - box.top;
      const hit = people.find((p) => Math.hypot(x - p.x, y - (height - p.up - p.size * .76)) < p.size * .3);
      if (hit) { answer(hit); run(); }
    }
    crowd.addEventListener("pointermove", (event) => { if (event.pointerType === "mouse") touch(event); });
    crowd.addEventListener("click", touch);

    function load() {
      const image = new Image();
      image.onload = () => {
        const make = (k, tint) => {
          const c = document.createElement("canvas");
          c.width = Math.round(image.naturalWidth * k);
          c.height = Math.round(image.naturalHeight * k);
          const g = c.getContext("2d");
          g.imageSmoothingQuality = "high";
          g.drawImage(image, 0, 0, c.width, c.height);
          if (tint) { g.globalCompositeOperation = "source-atop"; g.globalAlpha = .84; g.fillStyle = FOG; g.fillRect(0, 0, c.width, c.height); }
          return c;
        };
        sheets = [1, .5, .25].map((k) => [k, make(k, false), make(k, true)]);
        draw();
        if ("IntersectionObserver" in window) {
          const io = new IntersectionObserver(([entry]) => { if (entry.isIntersecting) { io.disconnect(); ask(); } }, { rootMargin: "0px 0px -35% 0px" });
          io.observe(crowd);
        }
      };
      image.src = "assets/images/reviews/cabecas.webp";
    }

    crowd.hidden = false;
    layout();
    window.addEventListener("resize", layout);
    if ("IntersectionObserver" in window) {
      const near = new IntersectionObserver(([entry]) => { if (entry.isIntersecting) { near.disconnect(); load(); } }, { rootMargin: "1200px 0px" });
      near.observe(crowd);
    } else load();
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
     The receipt prints the first time it is seen and from the button on the printer. */
  const till = document.querySelector("[data-till]");
  if (till) {
    const wrap = till.querySelector(".receipt-wrap");
    const printBtn = till.querySelector("[data-till-print]");
    const more = till.querySelector(".menu__more");
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
    // [seconds, share of the paper that is out]: uneven bursts, one per printed line
    const LINES = [[0.05,0],[0.16,0.065],[0.205,0.065],[0.265,0.1],[0.31,0.1],[0.395,0.15],[0.421,0.15],[0.506,0.2],[0.532,0.2],[0.642,0.265],[0.66,0.265],[0.72,0.3],[0.746,0.3],[0.831,0.35],[0.849,0.35],[0.909,0.385],[0.954,0.385],[1.064,0.45],[1.09,0.45],[1.175,0.5],[1.201,0.5],[1.261,0.535],[1.279,0.535],[1.339,0.571],[1.384,0.571],[1.469,0.621],[1.495,0.621],[1.605,0.685],[1.631,0.685],[1.741,0.75],[1.767,0.75],[1.827,0.785],[1.845,0.785],[1.93,0.835],[1.975,0.835],[2.085,0.9],[2.111,0.9],[2.196,0.95],[2.214,0.95],[2.299,1.0]];
    const PRINT_TIME = 2.3;
    let run = 0;

    const busy = (seconds, id) => {
      till.classList.add("is-printing");
      setTimeout(() => { if (id === run) till.classList.remove("is-printing"); }, seconds * 1000);
    };

    const print = async () => {
      const id = ++run;
      if (calm.matches || !wrap.animate) return till.classList.remove("is-waiting");
      wrap.getAnimations().forEach((a) => a.cancel());
      if (!till.classList.contains("is-waiting")) {   // tear the old one off first
        await wrap.animate([{ transform: "none", opacity: 1 }, { transform: "translateY(3rem) rotate(1.5deg)", opacity: 0 }], { duration: 260, easing: "ease-in" }).finished.catch(() => {});
        if (id !== run) return;
      }
      busy(PRINT_TIME, id);
      const frames = [[0, 0], ...LINES].map(([t, out]) => ({ offset: Math.min(t / PRINT_TIME, 1), transform: `translateY(${(out - 1) * 100}%)` }));
      wrap.animate([...frames, { offset: 1, transform: "none" }], { duration: PRINT_TIME * 1000 });
      till.classList.remove("is-waiting");
    };

    printBtn.hidden = calm.matches;
    printBtn.addEventListener("click", print);
    more.addEventListener("toggle", () => {
      const id = ++run;
      till.classList.remove("is-printing", "is-waiting");
      if (more.open && !calm.matches) busy(1.2, id);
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
