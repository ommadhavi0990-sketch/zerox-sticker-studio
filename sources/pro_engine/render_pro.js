const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const { chromium } = require("playwright");

const HERE = __dirname;
const args = process.argv.slice(2);
const templateId = args[0] || "pro_cyber_glitch";
const configPath = args[1] || "";
const outPath = args[2] || path.join(HERE, `${templateId}.webm`);

const userCfg = configPath && fs.existsSync(configPath)
  ? JSON.parse(fs.readFileSync(configPath, "utf8"))
  : {};

const logoFile = userCfg.logo_file && fs.existsSync(userCfg.logo_file)
  ? userCfg.logo_file
  : path.join(HERE, "assets", "logo.jpg");

const logoMime = logoFile.toLowerCase().endsWith(".png") ? "image/png" : "image/jpeg";
const logoDataUrl = `data:${logoMime};base64,${fs.readFileSync(logoFile).toString("base64")}`;

const fontB64 = (name) =>
  "data:font/woff2;base64," +
  fs.readFileSync(path.join(HERE, "fonts", name)).toString("base64");

function browserEngine() {
  const TAU = Math.PI * 2;
  const cl = (v) => Math.max(0, Math.min(1, v));
  const pr = (t, a, d) => cl((t - a) / d);
  const eo = (v) => 1 - Math.pow(1 - cl(v), 3);
  const back = (v) => {
    const x = cl(v) - 1;
    return 1 + x * x * (2.6 * x + 1.6);
  };
  const rnd = (s) => () => ((s = (s * 16807) % 2147483647) / 2147483647);

  let LOGO_IMG = null;
  window.initEngine = (dataUrl) =>
    new Promise((resolve) => {
      const im = new Image();
      im.onload = () => {
        LOGO_IMG = im;
        resolve();
      };
      im.src = dataUrl;
    });

  const META = {
    pro_cyber_glitch: { h: 380, fps: 30, frames: 87 },
    pro_upi_ripple: { h: 360, fps: 30, frames: 87 },
    pro_fire_shield: { h: 400, fps: 30, frames: 87 },
    pro_holo_card: { h: 340, fps: 30, frames: 87 },
    pro_order_tracker: { h: 350, fps: 30, frames: 87 },
    pro_legit_vouch: { h: 400, fps: 30, frames: 87 },
  };
  window.getMeta = (id) => META[id] || META.pro_cyber_glitch;

  function drawCircleLogo(ctx, cx, cy, r, opts = {}) {
    if (!LOGO_IMG || r < 2) return;
    const sx = opts.sx ?? 1;
    const rot = opts.rot ?? 0;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(rot);
    ctx.scale(sx, 1);

    if (opts.glow) {
      ctx.shadowColor = opts.glow;
      ctx.shadowBlur = opts.glowBlur || 24;
    }
    ctx.beginPath();
    ctx.arc(0, 0, r + (opts.borderWidth || 5), 0, TAU);
    ctx.fillStyle = opts.borderCol || "#00f0ff";
    ctx.fill();

    ctx.shadowBlur = 0;
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, TAU);
    ctx.clip();
    const s = Math.min(LOGO_IMG.width, LOGO_IMG.height);
    ctx.drawImage(
      LOGO_IMG,
      (LOGO_IMG.width - s) / 2,
      (LOGO_IMG.height - s) / 2,
      s,
      s,
      -r,
      -r,
      r * 2,
      r * 2
    );

    if (opts.shine !== undefined) {
      const x = -r * 2 + r * 4 * opts.shine;
      ctx.fillStyle = "rgba(255,255,255,0.35)";
      ctx.beginPath();
      ctx.moveTo(x, -r);
      ctx.lineTo(x + r * 0.45, -r);
      ctx.lineTo(x - r * 0.25, r);
      ctx.lineTo(x - r * 0.7, r);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
  }

  function drawHexPath(ctx, cx, cy, r) {
    ctx.beginPath();
    for (let i = 0; i < 6; i++) {
      const a = (Math.PI / 3) * i - Math.PI / 2;
      const px = cx + r * Math.cos(a);
      const py = cy + r * Math.sin(a);
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.closePath();
  }

  function fitFont(ctx, text, maxPx, maxW, family = "Anton", weight = "") {
    let sz = maxPx;
    while (sz > 14) {
      ctx.font = `${weight} ${sz}px ${family}`;
      if (ctx.measureText(text).width <= maxW) break;
      sz -= 2;
    }
    return sz;
  }

  function draw3DText(ctx, text, cx, cy, maxPx, maxW, gradColors, opts = {}) {
    ctx.save();
    const sz = fitFont(ctx, text, maxPx, maxW, opts.font || "Anton", opts.weight || "");
    ctx.font = `${opts.weight || ""} ${sz}px ${opts.font || "Anton"}`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    if (opts.alpha !== undefined) ctx.globalAlpha *= opts.alpha;

    const depth = opts.depth ?? 6;
    for (let d = depth; d >= 1; d--) {
      ctx.fillStyle = opts.shadowCol || "#090414";
      ctx.fillText(text, cx + d * 0.5, cy + d * 1.1);
    }
    ctx.lineJoin = "round";
    ctx.lineWidth = Math.max(3, sz * 0.08);
    ctx.strokeStyle = opts.outline || "#080312";
    ctx.strokeText(text, cx, cy);

    const g = ctx.createLinearGradient(cx, cy - sz * 0.5, cx, cy + sz * 0.5);
    gradColors.forEach((c, idx) => g.addColorStop(idx / Math.max(1, gradColors.length - 1), c));
    if (opts.glow) {
      ctx.shadowColor = opts.glow;
      ctx.shadowBlur = opts.glowBlur || 20;
    }
    ctx.fillStyle = g;
    ctx.fillText(text, cx, cy);
    ctx.restore();
  }

  function drawPill(ctx, text, cx, cy, maxW, fill, border, textCol = "#ffffff", progress = 1, glow = border) {
    if (progress <= 0.02) return;
    ctx.save();
    const sz = fitFont(ctx, text, 21, maxW - 44, "Montserrat", "800");
    ctx.font = `800 ${sz}px Montserrat`;
    const tw = ctx.measureText(text).width;
    const pw = Math.min(maxW, tw + 48) * back(progress);
    const ph = 42;
    if (pw < 20) {
      ctx.restore();
      return;
    }
    ctx.shadowColor = glow;
    ctx.shadowBlur = 16;
    ctx.fillStyle = fill;
    ctx.strokeStyle = border;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.roundRect(cx - pw / 2, cy - ph / 2, pw, ph, ph / 2);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.stroke();

    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillStyle = textCol;
    const chars = Math.max(1, Math.round(text.length * cl(progress * 1.2)));
    ctx.fillText(text.slice(0, chars), cx, cy + 1);
    ctx.restore();
  }

  function drawSparks(ctx, cx, cy, t, seed, col1, col2, count = 26, spread = 200) {
    const r = rnd(seed);
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    for (let i = 0; i < count; i++) {
      const ph = r();
      const v = (t * 0.65 + ph) % 1;
      const a = r() * TAU + v * 0.8;
      const dist = (28 + r() * spread) * eo(v);
      const px = cx + Math.cos(a) * dist;
      const py = cy + Math.sin(a) * dist * 0.78;
      const sz = (2 + r() * 4.5) * Math.sin(Math.PI * v);
      if (sz < 0.4) continue;
      ctx.fillStyle = i % 2 === 0 ? col1 : col2;
      ctx.globalAlpha = Math.sin(Math.PI * v) * 0.9;
      ctx.beginPath();
      ctx.arc(px, py, sz, 0, TAU);
      ctx.fill();
    }
    ctx.restore();
  }

  // 1. Cyber Reactor & RGB Glitch (512x380)
  function renderCyberGlitch(ctx, t, cfg) {
    const W = 512, H = 380, CX = 256, CY = 148;
    const title = (cfg.title || "ZEROX GFX").toUpperCase();
    const sub = (cfg.subtitle || "DM @ONExZEROXX").toUpperCase();
    const open = back(pr(t, 0, 0.55));
    const floatY = Math.sin((t / 2.9) * TAU) * 5;

    // Outer cyber portal glow disc
    ctx.save();
    const rg = ctx.createRadialGradient(CX, CY + floatY, 20, CX, CY + floatY, 145);
    rg.addColorStop(0, "rgba(0, 240, 255, 0.35)");
    rg.addColorStop(0.55, "rgba(168, 85, 247, 0.22)");
    rg.addColorStop(1, "rgba(0, 0, 0, 0)");
    ctx.fillStyle = rg;
    ctx.beginPath();
    ctx.arc(CX, CY + floatY, 145, 0, TAU);
    ctx.fill();
    ctx.restore();

    // 3 spinning concentric arc reactor rings
    const rings = [
      { r: 118 * open, w: 6, col: "#00f0ff", spd: 1.6, segs: 3, gap: 0.45 },
      { r: 102 * open, w: 4, col: "#ff2a9d", spd: -2.4, segs: 4, gap: 0.35 },
      { r: 87 * open, w: 3, col: "#a855f7", spd: 3.1, segs: 6, gap: 0.25 },
    ];
    for (const rgCfg of rings) {
      if (rgCfg.r < 6) continue;
      ctx.save();
      ctx.strokeStyle = rgCfg.col;
      ctx.lineWidth = rgCfg.w;
      ctx.shadowColor = rgCfg.col;
      ctx.shadowBlur = 18;
      ctx.lineCap = "round";
      for (let k = 0; k < rgCfg.segs; k++) {
        const a0 = t * rgCfg.spd + (k * TAU) / rgCfg.segs;
        const a1 = a0 + (TAU / rgCfg.segs) * (1 - rgCfg.gap);
        ctx.beginPath();
        ctx.arc(CX, CY + floatY, rgCfg.r, a0, a1);
        ctx.stroke();
      }
      ctx.restore();
    }

    drawCircleLogo(ctx, CX, CY + floatY, 68 * open, {
      borderCol: "#00f0ff",
      borderWidth: 4,
      glow: "#00f0ff",
      glowBlur: 24,
      shine: (t * 0.6) % 1.4,
    });

    // Angular HUD Title Plate
    const pTitle = pr(t, 0.3, 0.45);
    if (pTitle > 0) {
      const pw = 456 * eo(pTitle);
      ctx.save();
      ctx.fillStyle = "rgba(10, 8, 24, 0.9)";
      ctx.strokeStyle = "#00f0ff";
      ctx.lineWidth = 3;
      ctx.shadowColor = "#7c3aed";
      ctx.shadowBlur = 22;
      const y0 = 262, y1 = 330, x0 = CX - pw / 2, x1 = CX + pw / 2;
      ctx.beginPath();
      ctx.moveTo(x0 + 18, y0);
      ctx.lineTo(x1, y0);
      ctx.lineTo(x1 - 18, y1);
      ctx.lineTo(x0, y1);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.restore();

      // Periodic RGB Glitch burst
      const glitch = (Math.sin(t * 17) > 0.88) ? (Math.sin(t * 89) * 7) : 0;
      if (glitch !== 0) {
        draw3DText(ctx, title, CX - glitch, 296, 46, 390, ["#00f0ff", "#00f0ff"], { alpha: 0.7, depth: 0 });
        draw3DText(ctx, title, CX + glitch, 296, 46, 390, ["#ff2a9d", "#ff2a9d"], { alpha: 0.7, depth: 0 });
      }
      draw3DText(ctx, title, CX, 296, 46, 390, ["#ffffff", "#e0f7ff", "#93c5fd"], {
        glow: "#00f0ff",
        glowBlur: 18,
        alpha: cl(pTitle * 2),
      });
    }

    drawPill(ctx, sub, CX, 352, 360, "rgba(18, 6, 34, 0.95)", "#ff2a9d", "#ffffff", pr(t, 0.85, 0.45), "#ff2a9d");
    drawSparks(ctx, CX, CY + floatY, t, 11, "#00f0ff", "#ff2a9d", 24, 175);
  }

  // 2. Emerald UPI Vortex & Ripple (512x360)
  function renderUpiRipple(ctx, t, cfg) {
    const W = 512, H = 360, CX = 256, CY = 138;
    const title = (cfg.title || "PAYMENT RECEIVED").toUpperCase();
    const sub = (cfg.subtitle || "INSTANT VERIFIED • THANK YOU").toUpperCase();
    const badgeTxt = (cfg.badge || "₹ PAID").toUpperCase();

    // Expanding emerald shockwaves continuously
    for (let k = 0; k < 3; k++) {
      const v = (t * 0.55 + k * 0.33) % 1;
      const r = 40 + 135 * eo(v);
      ctx.save();
      ctx.strokeStyle = k % 2 === 0 ? "#10b981" : "#fbbf24";
      ctx.lineWidth = (1 - v) * 6 + 1;
      ctx.globalAlpha = (1 - v) * 0.75;
      ctx.shadowColor = "#10b981";
      ctx.shadowBlur = 18;
      ctx.beginPath();
      ctx.arc(CX, CY, r, 0, TAU);
      ctx.stroke();
      ctx.restore();
    }

    // Center rotating flip between Logo and Green Check
    const flipAngle = t < 1.2 ? 0 : (t < 1.85 ? pr(t, 1.2, 0.65) * Math.PI : Math.PI);
    const sx = Math.max(0.08, Math.abs(Math.cos(flipAngle)));
    const showCheck = Math.cos(flipAngle) < 0;
    const sc = back(pr(t, 0, 0.45)) * (1 + 0.03 * Math.sin(t * 7));

    if (!showCheck) {
      drawCircleLogo(ctx, CX, CY, 74 * sc, {
        sx,
        borderCol: "#10b981",
        borderWidth: 5,
        glow: "#10b981",
        glowBlur: 26,
      });
    } else {
      ctx.save();
      ctx.translate(CX, CY);
      ctx.scale(sx, 1);
      ctx.shadowColor = "#10b981";
      ctx.shadowBlur = 28;
      const g = ctx.createRadialGradient(0, -20, 8, 0, 0, 80 * sc);
      g.addColorStop(0, "#34d399");
      g.addColorStop(1, "#065f46");
      ctx.fillStyle = g;
      ctx.strokeStyle = "#fde68a";
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.arc(0, 0, 76 * sc, 0, TAU);
      ctx.fill();
      ctx.stroke();

      ctx.shadowBlur = 0;
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 14 * sc;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath();
      ctx.moveTo(-30 * sc, 2 * sc);
      ctx.lineTo(-8 * sc, 26 * sc);
      ctx.lineTo(34 * sc, -24 * sc);
      ctx.stroke();
      ctx.restore();
    }

    // Floating PAID badge
    drawPill(ctx, badgeTxt, CX + 95, CY - 58, 130, "#052e16", "#fbbf24", "#fef08a", pr(t, 0.5, 0.35), "#fbbf24");

    // Bottom floating payment plate
    const pCard = pr(t, 0.25, 0.45);
    if (pCard > 0) {
      ctx.save();
      const cw = 468 * eo(pCard);
      const cg = ctx.createLinearGradient(0, 232, 0, 306);
      cg.addColorStop(0, "#064e3b");
      cg.addColorStop(0.5, "#022c22");
      cg.addColorStop(1, "#065f46");
      ctx.fillStyle = cg;
      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 3.5;
      ctx.shadowColor = "#10b981";
      ctx.shadowBlur = 22;
      ctx.beginPath();
      ctx.roundRect(CX - cw / 2, 234, cw, 68, 20);
      ctx.fill();
      ctx.stroke();
      ctx.restore();

      draw3DText(ctx, title, CX, 268, 42, 420, ["#ffffff", "#d1fae5", "#6ee7b7"], {
        glow: "#10b981",
        glowBlur: 16,
        alpha: cl(pCard * 2),
      });
    }

    drawPill(ctx, sub, CX, 326, 400, "#041f18", "#34d399", "#ffffff", pr(t, 0.9, 0.45), "#10b981");
    drawSparks(ctx, CX, CY, t, 22, "#34d399", "#fbbf24", 26, 180);
  }

  // 3. Inferno Ember Battle Shield (512x400)
  function renderFireShield(ctx, t, cfg) {
    const W = 512, H = 400, CX = 256, CY = 166;
    const title = (cfg.title || "ZEROX STORE").toUpperCase();
    const sub = (cfg.subtitle || "TRUSTED • VERIFIED").toUpperCase();
    const drop = back(pr(t, 0, 0.55));
    const shake = t > 0.45 && t < 0.72 ? Math.sin(t * 95) * (1 - pr(t, 0.45, 0.27)) * 7 : 0;

    // Rising embers background
    const r = rnd(37);
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    for (let i = 0; i < 34; i++) {
      const rx = 50 + r() * 412;
      const spd = 100 + r() * 160;
      const ph = r();
      const v = (t * (spd / 320) + ph) % 1;
      const py = H - 20 - v * 360;
      const sway = Math.sin(v * 9 + i) * 14;
      const sz = (2.2 + r() * 4.2) * (1 - v * 0.6);
      ctx.fillStyle = i % 3 === 0 ? "#fef08a" : i % 2 === 0 ? "#f97316" : "#ef4444";
      ctx.globalAlpha = Math.sin(Math.PI * v) * 0.95;
      ctx.beginPath();
      ctx.arc(rx + sway, py, sz, 0, TAU);
      ctx.fill();
    }
    ctx.restore();

    // Tall Battle Shield body
    ctx.save();
    ctx.translate(shake, (1 - drop) * -80);
    const sw = 152 * Math.max(0.1, drop), sh = 165 * Math.max(0.1, drop);
    ctx.shadowColor = "#f97316";
    ctx.shadowBlur = 32;
    const sg = ctx.createLinearGradient(CX, CY - sh, CX, CY + sh);
    sg.addColorStop(0, "#431407");
    sg.addColorStop(0.5, "#1c0a04");
    sg.addColorStop(1, "#7c2d12");
    ctx.fillStyle = sg;
    ctx.strokeStyle = "#fbbf24";
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(CX, CY - sh);
    ctx.lineTo(CX + sw, CY - sh * 0.58);
    ctx.lineTo(CX + sw * 0.85, CY + sh * 0.38);
    ctx.lineTo(CX, CY + sh);
    ctx.lineTo(CX - sw * 0.85, CY + sh * 0.38);
    ctx.lineTo(CX - sw, CY - sh * 0.58);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Inner hexagonal logo core
    drawHexPath(ctx, CX, CY - 16, 74 * Math.max(0.1, drop));
    ctx.strokeStyle = "#f97316";
    ctx.lineWidth = 4;
    ctx.stroke();
    ctx.restore();

    drawCircleLogo(ctx, CX + shake, CY - 16 + (1 - drop) * -80, 62 * Math.max(0.05, drop), {
      borderCol: "#fbbf24",
      borderWidth: 4,
      glow: "#f97316",
      glowBlur: 24,
      shine: ((t * 0.7) % 1.3),
    });

    // Extruded Fire Title Ribbon
    const pT = pr(t, 0.45, 0.4);
    if (pT > 0) {
      draw3DText(ctx, title, CX + shake, 314, 52, 460, ["#fffbeb", "#fde047", "#f97316"], {
        glow: "#ef4444",
        glowBlur: 22,
        depth: 7,
        alpha: pT,
      });
    }
    drawPill(ctx, sub, CX + shake, 368, 370, "#2a0a04", "#fb923c", "#fef3c7", pr(t, 0.9, 0.4), "#f97316");
  }

  // 4. Floating 3D Holographic Glass Pass (512x340)
  function renderHoloCard(ctx, t, cfg) {
    const W = 512, H = 340, CX = 256, CY = 170;
    const title = (cfg.title || "ZEROX VIP").toUpperCase();
    const sub = (cfg.subtitle || "OFFICIAL PASS • @ONExZEROXX").toUpperCase();
    const badgeTxt = (cfg.badge || "VERIFIED").toUpperCase();
    const enter = back(pr(t, 0, 0.55));
    const tilt = Math.sin((t / 2.9) * TAU) * 0.045;
    const floatY = Math.cos((t / 2.9) * TAU) * 7;

    ctx.save();
    ctx.translate(CX, CY + floatY);
    ctx.rotate(tilt);
    ctx.scale(enter, enter);

    const cw = 448, ch = 236, cut = 26;
    const cardPath = () => {
      ctx.beginPath();
      ctx.moveTo(-cw / 2 + cut, -ch / 2);
      ctx.lineTo(cw / 2 - cut, -ch / 2);
      ctx.lineTo(cw / 2, -ch / 2 + cut);
      ctx.lineTo(cw / 2, ch / 2 - cut);
      ctx.lineTo(cw / 2 - cut, ch / 2);
      ctx.lineTo(-cw / 2 + cut, ch / 2);
      ctx.lineTo(-cw / 2, ch / 2 - cut);
      ctx.lineTo(-cw / 2, -ch / 2 + cut);
      ctx.closePath();
    };

    // Frosted dark glass base
    cardPath();
    const bg = ctx.createLinearGradient(-cw / 2, -ch / 2, cw / 2, ch / 2);
    bg.addColorStop(0, "rgba(18, 16, 38, 0.94)");
    bg.addColorStop(0.5, "rgba(28, 14, 52, 0.94)");
    bg.addColorStop(1, "rgba(10, 22, 40, 0.94)");
    ctx.shadowColor = "#a855f7";
    ctx.shadowBlur = 28;
    ctx.fillStyle = bg;
    ctx.fill();

    // Prismatic rainbow holographic sheen sweep
    ctx.save();
    cardPath();
    ctx.clip();
    const sx = -320 + ((t * 0.65) % 1.3) * 640;
    const hg = ctx.createLinearGradient(sx - 90, -ch / 2, sx + 90, ch / 2);
    hg.addColorStop(0, "rgba(0,0,0,0)");
    hg.addColorStop(0.25, "rgba(0, 240, 255, 0.22)");
    hg.addColorStop(0.5, "rgba(255, 255, 255, 0.34)");
    hg.addColorStop(0.75, "rgba(236, 72, 153, 0.24)");
    hg.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = hg;
    ctx.fillRect(-cw / 2, -ch / 2, cw, ch);
    ctx.restore();

    // Dual-color animated laser border
    cardPath();
    const lg = ctx.createLinearGradient(
      Math.cos(t * 2.5) * 220,
      Math.sin(t * 2.5) * 120,
      -Math.cos(t * 2.5) * 220,
      -Math.sin(t * 2.5) * 120
    );
    lg.addColorStop(0, "#00f0ff");
    lg.addColorStop(0.5, "#ec4899");
    lg.addColorStop(1, "#facc15");
    ctx.strokeStyle = lg;
    ctx.lineWidth = 4.5;
    ctx.stroke();

    // Left glass medallion + Right stacked text
    drawCircleLogo(ctx, -132, 0, 62, {
      borderCol: "#ffffff",
      borderWidth: 3.5,
      glow: "#00f0ff",
      glowBlur: 18,
    });
    drawPill(ctx, badgeTxt, 56, -64, 160, "rgba(0, 240, 255, 0.16)", "#00f0ff", "#e0f2fe", pr(t, 0.4, 0.35), "#00f0ff");
    draw3DText(ctx, title, 56, 4, 44, 245, ["#ffffff", "#e0e7ff", "#f0abfc"], {
      glow: "#ec4899",
      glowBlur: 16,
      alpha: pr(t, 0.3, 0.35),
    });
    drawPill(ctx, sub, 56, 68, 245, "rgba(236, 72, 153, 0.18)", "#ec4899", "#ffffff", pr(t, 0.75, 0.4), "#ec4899");
    ctx.restore();

    drawSparks(ctx, CX, CY + floatY, t, 49, "#00f0ff", "#f472b6", 20, 210);
  }

  // 5. 3-Step Live Order Tracker (512x350)
  function renderOrderTracker(ctx, t, cfg) {
    const W = 512, H = 350, CX = 256;
    const title = (cfg.title || "ORDER DELIVERED").toUpperCase();
    const s1 = (cfg.step1 || "PAID").toUpperCase();
    const s2 = (cfg.step2 || "MAKING").toUpperCase();
    const s3 = (cfg.step3 || "DONE").toUpperCase();
    const sub = (cfg.subtitle || "THANK YOU • ZEROX").toUpperCase();

    const podOpen = back(pr(t, 0, 0.45));
    // Main Cyber Pod Card
    ctx.save();
    ctx.fillStyle = "rgba(13, 12, 30, 0.95)";
    ctx.strokeStyle = t > 1.85 ? "#22c55e" : "#8b5cf6";
    ctx.lineWidth = 4;
    ctx.shadowColor = t > 1.85 ? "#22c55e" : "#7c3aed";
    ctx.shadowBlur = 24;
    const pw = 472 * podOpen;
    ctx.beginPath();
    ctx.roundRect(CX - pw / 2, 118, pw, 206, 26);
    ctx.fill();
    ctx.stroke();
    ctx.restore();

    // Top Floating Medallion Pod
    drawCircleLogo(ctx, CX, 78, 56 * podOpen, {
      borderCol: t > 1.85 ? "#22c55e" : "#a855f7",
      borderWidth: 5,
      glow: t > 1.85 ? "#22c55e" : "#a855f7",
      glowBlur: 24,
    });

    // Progress Track & 3 Milestone Nodes
    const prog = cl(pr(t, 0.45, 1.45));
    const xs = [104, 256, 408];
    const ny = 172;
    ctx.save();
    ctx.lineWidth = 8;
    ctx.lineCap = "round";
    ctx.strokeStyle = "rgba(255,255,255,0.14)";
    ctx.beginPath();
    ctx.moveTo(xs[0], ny);
    ctx.lineTo(xs[2], ny);
    ctx.stroke();

    const activeX = xs[0] + (xs[2] - xs[0]) * prog;
    const lg = ctx.createLinearGradient(xs[0], ny, xs[2], ny);
    lg.addColorStop(0, "#00f0ff");
    lg.addColorStop(0.5, "#a855f7");
    lg.addColorStop(1, "#22c55e");
    ctx.strokeStyle = lg;
    ctx.shadowColor = "#22c55e";
    ctx.shadowBlur = 16;
    ctx.beginPath();
    ctx.moveTo(xs[0], ny);
    ctx.lineTo(activeX, ny);
    ctx.stroke();
    ctx.restore();

    const labels = [s1, s2, s3];
    const thresholds = [0.05, 0.5, 0.98];
    for (let i = 0; i < 3; i++) {
      const lit = prog >= thresholds[i];
      ctx.save();
      ctx.fillStyle = lit ? (i === 2 ? "#16a34a" : "#7c3aed") : "#1e1b38";
      ctx.strokeStyle = lit ? "#ffffff" : "#64748b";
      ctx.lineWidth = 3;
      if (lit) { ctx.shadowColor = i === 2 ? "#22c55e" : "#a855f7"; ctx.shadowBlur = 16; }
      ctx.beginPath();
      ctx.arc(xs[i], ny, 18, 0, TAU);
      ctx.fill();
      ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.fillStyle = "#ffffff";
      ctx.font = "800 13px Montserrat";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(lit ? "✓" : String(i + 1), xs[i], ny + 1);
      ctx.fillStyle = lit ? "#f8fafc" : "#94a3b8";
      ctx.font = "800 12px Montserrat";
      ctx.fillText(labels[i], xs[i], ny + 32);
      ctx.restore();
    }

    draw3DText(ctx, title, CX, 248, 38, 420, t > 1.85 ? ["#ffffff", "#bbf7d0", "#4ade80"] : ["#ffffff", "#e9d5ff"], {
      glow: t > 1.85 ? "#22c55e" : "#a855f7",
      glowBlur: 16,
      alpha: pr(t, 0.6, 0.4),
    });
    drawPill(ctx, sub, CX, 296, 360, "#090818", t > 1.85 ? "#22c55e" : "#a855f7", "#ffffff", pr(t, 1.3, 0.4));
    if (t > 1.85) drawSparks(ctx, CX, 172, t - 1.85, 61, "#4ade80", "#fbbf24", 28, 200);
  }

  // 6. 100% Legit Plasma Wing Emblem (512x400)
  function renderLegitVouch(ctx, t, cfg) {
    const W = 512, H = 400, CX = 256, CY = 166;
    const title = (cfg.title || "100% LEGIT").toUpperCase();
    const sub = (cfg.subtitle || "VOUCHED • @ONExZEROXX").toUpperCase();
    const wingOpen = eo(pr(t, 0.1, 0.55));
    const pulse = 1 + 0.04 * Math.sin(t * 6);

    // Symmetrical Plasma Wings (left & right)
    for (const dir of [-1, 1]) {
      ctx.save();
      ctx.translate(CX, CY);
      ctx.scale(dir * wingOpen, wingOpen);
      const wg = ctx.createLinearGradient(40, -70, 230, 40);
      wg.addColorStop(0, "#fbbf24");
      wg.addColorStop(0.55, "#06b6d4");
      wg.addColorStop(1, "#3b82f6");
      ctx.fillStyle = "rgba(12, 18, 38, 0.9)";
      ctx.strokeStyle = wg;
      ctx.lineWidth = 4.5;
      ctx.shadowColor = "#06b6d4";
      ctx.shadowBlur = 22 * pulse;

      // 3 sweeping wing feathers
      const feathers = [
        [[60, -25], [225, -82], [185, -35], [75, 0]],
        [[65, -4], [210, -28], [170, 14], [75, 22]],
        [[65, 18], [175, 22], [135, 58], [68, 46]],
      ];
      for (const pts of feathers) {
        ctx.beginPath();
        pts.forEach((p, idx) => (idx === 0 ? ctx.moveTo(p[0], p[1]) : ctx.lineTo(p[0], p[1])));
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }
      ctx.restore();
    }

    // 3D Crown on Top
    const crownDrop = back(pr(t, 0.25, 0.45));
    if (crownDrop > 0) {
      ctx.save();
      const cyCrown = 54 - (1 - crownDrop) * 45;
      ctx.fillStyle = "#fbbf24";
      ctx.strokeStyle = "#fef08a";
      ctx.lineWidth = 3;
      ctx.shadowColor = "#f59e0b";
      ctx.shadowBlur = 20;
      ctx.beginPath();
      ctx.moveTo(CX - 48, cyCrown + 24);
      ctx.lineTo(CX - 56, cyCrown - 12);
      ctx.lineTo(CX - 22, cyCrown + 8);
      ctx.lineTo(CX, cyCrown - 26);
      ctx.lineTo(CX + 22, cyCrown + 8);
      ctx.lineTo(CX + 56, cyCrown - 12);
      ctx.lineTo(CX + 48, cyCrown + 24);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

    drawCircleLogo(ctx, CX, CY, 74 * back(pr(t, 0, 0.45)), {
      borderCol: "#fbbf24",
      borderWidth: 5,
      glow: "#00f0ff",
      glowBlur: 26,
      shine: (t * 0.65) % 1.4,
    });

    draw3DText(ctx, title, CX, 296, 54, 460, ["#ffffff", "#fef08a", "#00f0ff"], {
      glow: "#06b6d4",
      glowBlur: 22,
      depth: 7,
      alpha: pr(t, 0.45, 0.4),
    });
    drawPill(ctx, sub, CX, 356, 390, "#0b132b", "#fbbf24", "#ffffff", pr(t, 0.9, 0.45), "#fbbf24");
    drawSparks(ctx, CX, CY, t, 77, "#fbbf24", "#00f0ff", 24, 195);
  }

  const RENDERERS = {
    pro_cyber_glitch: renderCyberGlitch,
    pro_upi_ripple: renderUpiRipple,
    pro_fire_shield: renderFireShield,
    pro_holo_card: renderHoloCard,
    pro_order_tracker: renderOrderTracker,
    pro_legit_vouch: renderLegitVouch,
  };

  window.renderFrame = (id, t, cfg) => {
    const meta = window.getMeta(id);
    const W = 512, H = meta.h;
    const c = document.createElement("canvas");
    c.width = W * 2;
    c.height = H * 2;
    const ctx = c.getContext("2d");
    ctx.scale(2, 2);
    (RENDERERS[id] || renderCyberGlitch)(ctx, t, cfg || {});

    const out = document.createElement("canvas");
    out.width = W;
    out.height = H;
    const ox = out.getContext("2d");
    ox.imageSmoothingEnabled = true;
    ox.imageSmoothingQuality = "high";
    ox.drawImage(c, 0, 0, W, H);
    return out.toDataURL("image/png").split(",")[1];
  };
}

(async () => {
  const tmpDir = fs.mkdtempSync(path.join(require("os").tmpdir(), "pro-frames-"));
  const chromePath = [process.env.CHROME_BIN, "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"]
    .find((p) => p && fs.existsSync(p));
  const browser = await chromium.launch(chromePath ? { executablePath: chromePath, args: ["--no-sandbox"] } : {});
  try {
    const page = await browser.newPage();
    page.on("pageerror", (e) => console.error("PageError:", e.message));
    await page.setContent(`
      <style>
        @font-face { font-family: Anton; src: url(${fontB64("anton-latin-400-normal.woff2")}); }
        @font-face { font-family: Montserrat; font-weight: 800; src: url(${fontB64("montserrat-latin-800-normal.woff2")}); }
      </style>
    `);
    await page.evaluate(`(${browserEngine.toString()})()`);
    await page.evaluate((url) => window.initEngine(url), logoDataUrl);

    const meta = await page.evaluate((id) => window.getMeta(id), templateId);
    for (let k = 0; k < meta.frames; k++) {
      const b64 = await page.evaluate(
        ([id, t, cfg]) => window.renderFrame(id, t, cfg),
        [templateId, k / meta.fps, userCfg]
      );
      fs.writeFileSync(
        path.join(tmpDir, `${String(k).padStart(3, "0")}.png`),
        Buffer.from(b64, "base64")
      );
    }

    fs.mkdirSync(path.dirname(path.resolve(outPath)), { recursive: true });
    const dur = meta.frames / meta.fps;
    let br = Math.min(680, Math.floor((235 * 8) / dur));
    for (let attempt = 0; attempt < 8; attempt++) {
      const args = [
        "-v", "error", "-y",
        "-framerate", String(meta.fps),
        "-i", path.join(tmpDir, "%03d.png"),
        "-c:v", "libvpx-vp9",
        "-pix_fmt", "yuva420p",
        "-b:v", `${br}k`,
        "-maxrate", `${Math.floor(br * 1.25)}k`,
        "-bufsize", `${br * 2}k`,
        "-auto-alt-ref", "0",
        "-deadline", "good",
        "-cpu-used", "4",
        "-row-mt", "1",
        "-threads", "4",
        "-an",
        outPath,
      ];
      execFileSync("ffmpeg", args);
      if (fs.statSync(outPath).size <= 255 * 1024) break;
      br = Math.floor(br * 0.80);
    }
    console.log("Rendered pro template:", templateId, meta.h, fs.statSync(outPath).size, "bytes");
  } finally {
    await browser.close();
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
})();
