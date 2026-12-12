(() => {
  "use strict";

  // Colors sampled exclusively from assets/ntp_background.png
  const PALETTE = {
    astralVoid: "#0e0d1a",
    cloakCrimson: "#9e2a2d",
    eldritchGold: "#e2b252",
    parchmentGold: "#f6e8c6",
    agamottoEmerald: "#5ad7af",
    darkDimViolet: "#673081",
    mirrorCrystal: "#9aa3a7",
  };

  // ---------------------------------------------------------------------------
  // 1. Live Clock
  // ---------------------------------------------------------------------------
  const clockTimeEl = document.getElementById("clock-time");
  const clockDateEl = document.getElementById("clock-date");

  function updateClock() {
    const now = new Date();
    const hh = String(now.getHours()).padStart(2, "0");
    const mm = String(now.getMinutes()).padStart(2, "0");
    clockTimeEl.textContent = `${hh}:${mm}`;

    const dateStr = now.toLocaleDateString(undefined, {
      weekday: "short",
      month: "short",
      day: "numeric",
      year: "numeric",
    });
    clockDateEl.textContent = `${dateStr.toUpperCase()}  •  KAMAR-TAJ ARCHIVE`;
  }
  updateClock();
  setInterval(updateClock, 1000);

  // ---------------------------------------------------------------------------
  // 2. Search Engine Switcher
  // ---------------------------------------------------------------------------
  const ENGINES = [
    { name: "GOOGLE", url: "https://www.google.com/search?q=" },
    { name: "YOUTUBE", url: "https://www.youtube.com/results?search_query=" },
    { name: "GITHUB", url: "https://github.com/search?q=" },
    { name: "WIKI", url: "https://en.wikipedia.org/w/index.php?search=" },
  ];
  let engineIdx = Number(localStorage.getItem("sanctum_engine_idx") || 0) % ENGINES.length;
  const engineBtn = document.getElementById("engine-btn");
  const engineLabel = document.getElementById("engine-label");
  const searchForm = document.getElementById("search-form");
  const searchInput = document.getElementById("search-input");

  function syncEngine() {
    engineLabel.textContent = ENGINES[engineIdx].name;
  }
  syncEngine();

  engineBtn.addEventListener("click", () => {
    engineIdx = (engineIdx + 1) % ENGINES.length;
    localStorage.setItem("sanctum_engine_idx", String(engineIdx));
    syncEngine();
    searchInput.focus();
  });

  searchForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const q = searchInput.value.trim();
    if (!q) return;
    if (/^(https?:\/\/)/i.test(q) || (/^[\w-]+(\.[\w-]+)+/.test(q) && !q.includes(" "))) {
      window.location.href = /^https?:\/\//i.test(q) ? q : `https://${q}`;
    } else {
      window.location.href = ENGINES[engineIdx].url + encodeURIComponent(q);
    }
  });

  // ---------------------------------------------------------------------------
  // 3. Editable Portal Shortcuts (localStorage)
  // ---------------------------------------------------------------------------
  const DEFAULT_SHORTCUTS = [
    { name: "YouTube", url: "https://www.youtube.com" },
    { name: "GitHub", url: "https://github.com" },
    { name: "Gmail", url: "https://mail.google.com" },
    { name: "Marvel", url: "https://www.marvel.com" },
    { name: "Reddit", url: "https://www.reddit.com" },
  ];

  function loadShortcuts() {
    try {
      const raw = localStorage.getItem("sanctum_shortcuts");
      if (raw) return JSON.parse(raw);
    } catch (_) {
      // Fallback to defaults
    }
    return DEFAULT_SHORTCUTS.slice();
  }

  let shortcuts = loadShortcuts();
  const shortcutsGrid = document.getElementById("shortcuts-grid");
  const modal = document.getElementById("shortcut-modal");
  const shortcutForm = document.getElementById("shortcut-form");
  const scName = document.getElementById("sc-name");
  const scUrl = document.getElementById("sc-url");

  function saveShortcuts() {
    localStorage.setItem("sanctum_shortcuts", JSON.stringify(shortcuts));
  }

  function renderShortcuts() {
    shortcutsGrid.replaceChildren();

    shortcuts.forEach((sc, idx) => {
      const tile = document.createElement("a");
      tile.className = "shortcut-tile";
      tile.href = sc.url;

      const removeBtn = document.createElement("button");
      removeBtn.type = "button";
      removeBtn.className = "shortcut-remove";
      removeBtn.textContent = "×";
      removeBtn.title = "Close portal";
      removeBtn.addEventListener("click", (ev) => {
        ev.preventDefault();
        ev.stopPropagation();
        shortcuts.splice(idx, 1);
        saveShortcuts();
        renderShortcuts();
      });

      const iconBox = document.createElement("div");
      iconBox.className = "shortcut-icon";
      const letter = document.createElement("span");
      letter.textContent = (sc.name || "?").trim().charAt(0).toUpperCase();
      iconBox.appendChild(letter);

      const label = document.createElement("span");
      label.className = "shortcut-label";
      label.textContent = sc.name;

      tile.appendChild(removeBtn);
      tile.appendChild(iconBox);
      tile.appendChild(label);
      shortcutsGrid.appendChild(tile);
    });

    if (shortcuts.length < 10) {
      const addTile = document.createElement("button");
      addTile.type = "button";
      addTile.className = "shortcut-tile shortcut-add";
      addTile.addEventListener("click", () => {
        scName.value = "";
        scUrl.value = "";
        modal.classList.remove("hidden");
        scName.focus();
      });

      const iconBox = document.createElement("div");
      iconBox.className = "shortcut-icon";
      iconBox.textContent = "+";

      const label = document.createElement("span");
      label.className = "shortcut-label";
      label.textContent = "Add Portal";

      addTile.appendChild(iconBox);
      addTile.appendChild(label);
      shortcutsGrid.appendChild(addTile);
    }
  }
  renderShortcuts();

  document.getElementById("modal-close").addEventListener("click", () => modal.classList.add("hidden"));
  document.getElementById("modal-cancel").addEventListener("click", () => modal.classList.add("hidden"));
  modal.addEventListener("click", (e) => {
    if (e.target === modal) modal.classList.add("hidden");
  });

  shortcutForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const name = scName.value.trim();
    let url = scUrl.value.trim();
    if (!name || !url) return;
    if (!/^https?:\/\//i.test(url)) url = `https://${url}`;
    shortcuts.push({ name, url });
    saveShortcuts();
    renderShortcuts();
    modal.classList.add("hidden");
  });

  // ---------------------------------------------------------------------------
  // 4. Custom Video / Animated GIF Backdrop (IndexedDB Persistence)
  // ---------------------------------------------------------------------------
  const DB_NAME = "SanctumMediaDB";
  const STORE_NAME = "backdrop";
  const MEDIA_KEY = "custom_bg";

  const staticImg = document.getElementById("bg-static-img");
  const bgVideo = document.getElementById("bg-video");
  const bgGif = document.getElementById("bg-gif");
  const mediaUpload = document.getElementById("media-upload");
  const resetBgBtn = document.getElementById("reset-bg-btn");

  let activeObjectUrl = null;

  function openMediaDB() {
    return new Promise((resolve, reject) => {
      const req = indexedDB.open(DB_NAME, 1);
      req.onupgradeneeded = () => {
        if (!req.result.objectStoreNames.contains(STORE_NAME)) {
          req.result.createObjectStore(STORE_NAME);
        }
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
  }

  async function saveCustomMedia(file) {
    const db = await openMediaDB();
    return new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, "readwrite");
      tx.objectStore(STORE_NAME).put({ blob: file, type: file.type }, MEDIA_KEY);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  }

  async function loadCustomMedia() {
    const db = await openMediaDB();
    return new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, "readonly");
      const req = tx.objectStore(STORE_NAME).get(MEDIA_KEY);
      req.onsuccess = () => resolve(req.result || null);
      req.onerror = () => reject(req.error);
    });
  }

  async function clearCustomMedia() {
    const db = await openMediaDB();
    return new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, "readwrite");
      tx.objectStore(STORE_NAME).delete(MEDIA_KEY);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  }

  function applyMediaRecord(record) {
    if (activeObjectUrl) {
      URL.revokeObjectURL(activeObjectUrl);
      activeObjectUrl = null;
    }

    if (!record || !record.blob) {
      bgVideo.pause();
      bgVideo.removeAttribute("src");
      bgVideo.classList.add("hidden");
      bgGif.classList.add("hidden");
      staticImg.classList.remove("hidden");
      resetBgBtn.classList.add("hidden");
      return;
    }

    activeObjectUrl = URL.createObjectURL(record.blob);
    staticImg.classList.add("hidden");
    resetBgBtn.classList.remove("hidden");

    if (record.type === "image/gif") {
      bgVideo.pause();
      bgVideo.classList.add("hidden");
      bgGif.src = activeObjectUrl;
      bgGif.classList.remove("hidden");
    } else {
      bgGif.classList.add("hidden");
      bgVideo.src = activeObjectUrl;
      bgVideo.classList.remove("hidden");
      bgVideo.play().catch(() => {});
    }
  }

  loadCustomMedia().then(applyMediaRecord).catch(() => {});

  mediaUpload.addEventListener("change", async (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    await saveCustomMedia(file);
    applyMediaRecord({ blob: file, type: file.type });
    mediaUpload.value = "";
  });

  resetBgBtn.addEventListener("click", async () => {
    await clearCustomMedia();
    applyMediaRecord(null);
  });

  // ---------------------------------------------------------------------------
  // 5. Dock Controls (Mystic FX & Astral Zen Mode)
  // ---------------------------------------------------------------------------
  const toggleFxBtn = document.getElementById("toggle-fx-btn");
  const zenBtn = document.getElementById("zen-btn");
  let fxEnabled = localStorage.getItem("sanctum_fx_enabled") !== "false";

  function syncFxButton() {
    toggleFxBtn.textContent = fxEnabled ? "MYSTIC FX: ON" : "MYSTIC FX: OFF";
    toggleFxBtn.classList.toggle("active", fxEnabled);
    document.getElementById("mystic-canvas").classList.toggle("hidden", !fxEnabled);
  }
  syncFxButton();

  toggleFxBtn.addEventListener("click", () => {
    fxEnabled = !fxEnabled;
    localStorage.setItem("sanctum_fx_enabled", String(fxEnabled));
    syncFxButton();
  });

  zenBtn.addEventListener("click", () => {
    const isZen = document.body.classList.toggle("zen-mode");
    zenBtn.classList.toggle("active", isZen);
  });

  // ---------------------------------------------------------------------------
  // 6. 60fps Animated Sorcerer Supreme Canvas Engine (Background Palette Only)
  // ---------------------------------------------------------------------------
  const canvas = document.getElementById("mystic-canvas");
  const ctx = canvas.getContext("2d");
  let width = 0;
  let height = 0;
  let dpr = 1;

  let mouseX = 0;
  let mouseY = 0;
  let smoothX = 0;
  let smoothY = 0;

  window.addEventListener("mousemove", (e) => {
    mouseX = (e.clientX / Math.max(1, window.innerWidth) - 0.5) * 2;
    mouseY = (e.clientY / Math.max(1, window.innerHeight) - 0.5) * 2;
  });

  function resizeCanvas() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  window.addEventListener("resize", resizeCanvas);
  resizeCanvas();

  // Mystic embers strictly from background palette
  const EMBERS = Array.from({ length: 44 }, (_, i) => ({
    x: Math.random(),
    y: Math.random(),
    vx: (Math.random() - 0.5) * 0.00016,
    vy: -0.00014 - Math.random() * 0.00032,
    r: 1 + Math.random() * 2.1,
    phase: Math.random() * Math.PI * 2,
    color:
      i % 4 === 0
        ? PALETTE.eldritchGold
        : i % 4 === 1
          ? PALETTE.agamottoEmerald
          : i % 4 === 2
            ? PALETTE.darkDimViolet
            : PALETTE.cloakCrimson,
  }));

  function drawEldritchMandala(cx, cy, radius, t, dir, alpha) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.globalAlpha = alpha;
    ctx.strokeStyle = PALETTE.eldritchGold;
    ctx.shadowColor = PALETTE.eldritchGold;
    ctx.shadowBlur = 12;

    // Outer rune ring
    ctx.save();
    ctx.rotate(t * 0.20 * dir);
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.arc(0, 0, radius, 0, Math.PI * 2);
    ctx.stroke();

    ctx.setLineDash([7, 9]);
    ctx.beginPath();
    ctx.arc(0, 0, radius * 0.89, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);

    // Rotating mystic square 1
    const sq1 = radius * 0.63;
    ctx.strokeRect(-sq1, -sq1, sq1 * 2, sq1 * 2);
    ctx.restore();

    // Counter-rotating mystic square 2
    ctx.save();
    ctx.rotate(-t * 0.26 * dir + Math.PI / 4);
    ctx.lineWidth = 1.2;
    const sq2 = radius * 0.59;
    ctx.strokeRect(-sq2, -sq2, sq2 * 2, sq2 * 2);
    ctx.restore();

    ctx.restore();
  }

  function drawAgamottoGlyph(cx, cy, radius, t) {
    const pulse = 0.5 + 0.5 * Math.sin(t * 1.9);
    ctx.save();
    ctx.translate(cx, cy);

    // Emerald mystic glow
    const grad = ctx.createRadialGradient(0, 0, 2, 0, 0, radius * 1.5);
    grad.addColorStop(0, `rgba(90, 215, 175, ${0.22 + pulse * 0.14})`);
    grad.addColorStop(1, "rgba(90, 215, 175, 0)");
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(0, 0, radius * 1.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = PALETTE.agamottoEmerald;
    ctx.shadowColor = PALETTE.agamottoEmerald;
    ctx.shadowBlur = 10;
    ctx.globalAlpha = 0.45 + pulse * 0.22;

    ctx.save();
    ctx.rotate(t * 0.38);
    ctx.lineWidth = 1.5;
    for (let i = 0; i < 4; i++) {
      const a = (i * Math.PI) / 2;
      ctx.beginPath();
      ctx.arc(0, 0, radius, a, a + 1.05);
      ctx.stroke();
    }
    ctx.restore();

    ctx.restore();
  }

  function drawSanctumAura(cx, cy, radius, t) {
    const pulse = 0.5 + 0.5 * Math.sin(t * 1.1);
    ctx.save();
    ctx.translate(cx, cy);
    ctx.strokeStyle = `rgba(226, 178, 82, ${0.06 + pulse * 0.06})`;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.arc(0, 0, radius, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  function drawTopMysticBorder(t) {
    // Flowing Eldritch Gold & Agamotto Emerald energy shimmer along top edge
    const beamX = ((t * 0.18) % 1.4 - 0.2) * width;
    const grad = ctx.createLinearGradient(beamX - 180, 0, beamX + 180, 0);
    grad.addColorStop(0, "rgba(226, 178, 82, 0)");
    grad.addColorStop(0.4, "rgba(226, 178, 82, 0.55)");
    grad.addColorStop(0.65, "rgba(90, 215, 175, 0.45)");
    grad.addColorStop(1, "rgba(90, 215, 175, 0)");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, width, 2.5);
  }

  function renderFrame(ms) {
    const t = ms * 0.001;

    smoothX += (mouseX - smoothX) * 0.06;
    smoothY += (mouseY - smoothY) * 0.06;
    const shiftX = (-smoothX * 10).toFixed(2);
    const shiftY = (-smoothY * 8).toFixed(2);
    const transformStr = `translate3d(${shiftX}px, ${shiftY}px, 0)`;
    staticImg.style.transform = transformStr;
    bgVideo.style.transform = transformStr;
    bgGif.style.transform = transformStr;

    if (fxEnabled) {
      ctx.clearRect(0, 0, width, height);

      drawTopMysticBorder(t);

      // Left & Right Eldritch Mandalas aligned with background mandalas
      const mRad = Math.min(width, height) * 0.16;
      drawEldritchMandala(width * 0.03 + smoothX * -8, height * 0.50 + smoothY * -6, mRad, t, 1, 0.42);
      drawEldritchMandala(width * 0.97 + smoothX * -8, height * 0.50 + smoothY * -6, mRad, t, -1, 0.42);

      // Upper-Left & Lower-Right Eye of Agamotto glyphs
      const eyeRad = Math.min(width, height) * 0.068;
      drawAgamottoGlyph(width * 0.105 + smoothX * -6, height * 0.32 + smoothY * -5, eyeRad, t);
      drawAgamottoGlyph(width * 0.895 + smoothX * -6, height * 0.69 + smoothY * -5, eyeRad, -t);

      // Subtle Sanctum Window aura at center
      drawSanctumAura(width * 0.5 + smoothX * -4, height * 0.5 + smoothY * -4, Math.min(width, height) * 0.25, t);

      // Drifting mystic embers
      EMBERS.forEach((p) => {
        p.x = (p.x + p.vx + 1) % 1;
        p.y = (p.y + p.vy + 1) % 1;
        const twinkle = 0.28 + 0.55 * (0.5 + 0.5 * Math.sin(t * 2.2 + p.phase));
        ctx.save();
        ctx.globalAlpha = twinkle;
        ctx.fillStyle = p.color;
        ctx.shadowColor = p.color;
        ctx.shadowBlur = 7;
        ctx.beginPath();
        ctx.arc(p.x * width, p.y * height, p.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      });
    }

    requestAnimationFrame(renderFrame);
  }

  requestAnimationFrame(renderFrame);
})();
