/**
 * YARA Senior - Jacket Customizer Studio Engine (Vanilla JS)
 * Matches interactive 3-column studio UI with live SVG zones, undo/redo,
 * ribbing patterns, chenille letter patches, addons, and Django API integration.
 */

// ============================================================
// 1. SVG TEMPLATES — 4 views: front, back, right, left
// ============================================================
const JACKET_SVG = {
  front: null,
  back: null,
  right: null,
  left: null,
};

function extractGroup(svgText, id) {
  const regex = new RegExp(`<g\\s+id="${id}"[^>]*>`);
  const match = regex.exec(svgText);
  if (!match) return null;
  const open = match[0];
  const startIdx = match.index;
  const contentStart = startIdx + open.length;
  let depth = 1, pos = contentStart;
  while (pos < svgText.length && depth > 0) {
    const nextOpen = svgText.indexOf('<g', pos);
    const nextClose = svgText.indexOf('</g>', pos);
    if (nextClose < 0) return null;
    if (nextOpen >= 0 && nextOpen < nextClose) { depth++; pos = nextOpen + 2; }
    else { depth--; if (depth === 0) return { open, content: svgText.slice(contentStart, nextClose), startIdx, endIdx: nextClose + 4 }; pos = nextClose + 4; }
  }
  return null;
}

function recolorGroup(content, color) {
  return content.replace(/fill="[^"]*"/g, `fill="${color}"`);
}

function colorSVG(svgText, colors) {
  const viewBoxMatch = svgText.match(/viewBox="([^"]+)"/);
  const viewBox = viewBoxMatch ? viewBoxMatch[1] : '0 0 570.3653 621.2879';
  const svgStart = svgText.indexOf('>', svgText.indexOf('<svg')) + 1;
  const svgEnd = svgText.lastIndexOf('</svg>');
  let inner = svgText.slice(svgStart, svgEnd);

  for (const layer of ['body', 'sleeves', 'ribbing', 'rib_lines']) {
    const group = extractGroup(inner, layer);
    if (group) {
      const hex = colors[layer] || '#1a1a1a';
      const recolored = recolorGroup(group.content, hex);
      inner = inner.slice(0, group.startIdx) + group.open + recolored + '</g>' + inner.slice(group.endIdx);
    }
  }
  return { viewBox, inner };
}

// ============================================================
// 2. ZONES COORDINATES (inside SVG viewBox 570.37 x 621.29)
// ============================================================
const FRONT_ZONES = {
  leftChest:  { x: 325, y: 132, w: 96, h: 96 },
  rightChest: { x: 148, y: 132, w: 96, h: 96 },
};

const BACK_ZONES = {
  main: { x: 150, y: 100, w: 270, h: 300 },
  name: { x: 162, y: 422, w: 246, h: 58 },
};

const SLEEVE_ZONES = {
  right: {
    top:    { x: 73, y: 150 },
    middle: { x: 73, y: 307 },
    bottom: { x: 73, y: 465 },
  },
  left: {
    top:    { x: 73, y: 150 },
    middle: { x: 73, y: 307 },
    bottom: { x: 73, y: 465 },
  },
};
const PATCH_W = 100, PATCH_H = 95;

// ============================================================
// 3. SINGLE VIEW SVG BUILDER (reusable for main canvas & thumbnails)
// ============================================================
function escapeXml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function buildViewSVG(view, state, options = {}) {
  const svgText = JACKET_SVG[view];
  if (!svgText) return '';

  const colorMap = {
    body: state.colors.body,
    sleeves: state.colors.sleeves,
    ribbing: state.colors.collar,
    rib_lines: state.colors.cuffs,
  };

  const { viewBox, inner } = colorSVG(svgText, colorMap);

  let finalViewBox = viewBox;
  if (view === 'right' || view === 'left') {
    const parts = viewBox.split(/\s+/).map(Number);
    if (parts.length === 4) {
      const [, , w, h] = parts;
      const targetW = 570.37;
      finalViewBox = `${-(targetW - w) / 2} 0 ${targetW} ${h}`;
    }
  }

  let overlays = '';
  if (view === 'front') {
    for (const zone of ['leftChest', 'rightChest']) {
      const el = state.front[zone];
      const rect = FRONT_ZONES[zone];
      if (el?.url) {
        overlays += `<image href="${el.url}" x="${rect.x}" y="${rect.y}" width="${rect.w}" height="${rect.h}" preserveAspectRatio="xMidYMid meet"/>`;
      } else if (el?.note && !options.isThumb) {
        overlays += `<text x="${rect.x + rect.w/2}" y="${rect.y + rect.h/2}" fill="#be95c3" font-size="14" font-family="Tajawal" text-anchor="middle" dominant-baseline="middle">تعليمة</text>`;
      }
    }
  } else if (view === 'back') {
    const main = state.back.main;
    const nm = state.back.name;
    if (main?.url) {
      overlays += `<image href="${main.url}" x="${BACK_ZONES.main.x}" y="${BACK_ZONES.main.y}" width="${BACK_ZONES.main.w}" height="${BACK_ZONES.main.h}" preserveAspectRatio="xMidYMid meet"/>`;
    }
    if (nm?.text) {
      const fontSize = Math.max(16, nm.size || 46);
      const glitterFilter = state.back.glitter ? ' filter="drop-shadow(0 0 4px rgba(255,215,120,0.85))"' : '';
      overlays += `<text x="${BACK_ZONES.name.x + BACK_ZONES.name.w / 2}" y="${BACK_ZONES.name.y + BACK_ZONES.name.h / 2 + 4}" fill="${nm.color || '#f5d6c6'}" font-size="${fontSize}" font-weight="700" font-family="${nm.font || 'Tajawal'}" text-anchor="middle" dominant-baseline="middle"${glitterFilter}>${escapeXml(nm.text)}</text>`;
    }
  } else if (view === 'right' || view === 'left') {
    const sideZones = SLEEVE_ZONES[view];
    const sideData = state.sleeves[view] || {};
    for (const zone of ['top', 'middle', 'bottom']) {
      const el = sideData[zone];
      const coords = sideZones[zone];
      if (el?.url) {
        overlays += `<image href="${el.url}" x="${coords.x}" y="${coords.y}" width="${PATCH_W}" height="${PATCH_H}" preserveAspectRatio="xMidYMid meet"/>`;
      }
    }
  }

  return `<svg viewBox="${finalViewBox}" class="${options.svgClass || 'w-full h-auto'}" xmlns="http://www.w3.org/2000/svg"><g>${inner}</g>${overlays}</svg>`;
}

// ============================================================
// 4. PRICING ENGINE (client-side mirror of server engine)
// ============================================================
function calculatePriceClient(state, pricingMatrix) {
  const qty = Math.max(1, state.quantity || 1);
  let baseUnit = pricingMatrix.base_per_jacket || 190;
  if (qty >= 30) baseUnit = pricingMatrix.tier_30_60 || 165;
  else if (qty >= 15) baseUnit = pricingMatrix.tier_15_29 || 170;
  else if (qty >= 7) baseUnit = pricingMatrix.tier_7_14 || 180;

  let addons = [];
  let addonsTotal = 0;

  if (state.materials?.body === 'leather') {
    const cost = Number(pricingMatrix.leather_body ?? 0);
    if (cost > 0) {
      addons.push({ name: 'خامة الجسم جلد فاخر', price: cost });
      addonsTotal += cost;
    }
  }
  if (state.finishing?.innerPrintEnabled && (state.finishing?.innerPrintAsset || state.finishing?.innerPrint)) {
    const cost = pricingMatrix.inner_print || 30;
    addons.push({ name: 'الطباعة الداخلية', price: cost });
    addonsTotal += cost;
  }
  if (state.back?.glitter) {
    const cost = pricingMatrix.glitter_extra || 30;
    addons.push({ name: 'تطريز القليتر', price: cost });
    addonsTotal += cost;
  }

  let patchCount = 0;
  for (const side of ['right', 'left']) {
    const sd = state.sleeves?.[side] || {};
    for (const z of ['top', 'middle', 'bottom']) if (sd[z]) patchCount++;
  }
  if (state.front?.leftChest) patchCount++;
  if (state.front?.rightChest) patchCount++;

  const freeLimit = pricingMatrix.library_free_count ?? 3;
  const extra = Math.max(0, patchCount - freeLimit);
  if (extra > 0) {
    const cost = extra * (pricingMatrix.library_patch_price || 10);
    addons.push({ name: `${extra} باتشات إضافية`, price: cost });
    addonsTotal += cost;
  }

  const finalUnit = baseUnit + addonsTotal;
  return {
    base_unit_price: baseUnit,
    addons_total: addonsTotal,
    final_single_price: finalUnit,
    total_price: finalUnit * qty,
    addons,
    patch_count: patchCount,
  };
}

// ============================================================
// 5. MAIN STUDIO STATE & HISTORY
// ============================================================
let PRICING_MATRIX = {};
let ACTIVE_VIEW = 'front';
let SHOW_GUIDES = true;
let CURRENT_STEP = 1;
let ACTIVE_ZONE_TARGET = null; // e.g. { view: 'front', zone: 'leftChest' }

let STATE = {
  orderType: 'individual',
  draftName: 'تصميم جديد',
  quantity: 1,
  materials: { body: 'cotton', sleeves: 'cotton' },
  colors: { body: '#1a1a1a', sleeves: '#f5f5f5', collar: '#1a1a1a', cuffs: '#1a1a1a' },
  colorNames: { body: 'أسود', sleeves: 'أبيض', ribbing: 'أسود' },
  ribbingId: null,
  front: { leftChest: null, rightChest: null },
  sleeves: { right: { top: null, middle: null, bottom: null }, left: { top: null, middle: null, bottom: null } },
  back: { main: null, name: { text: '', font: 'Tajawal', color: '#f5d6c6', size: 46 }, glitter: false },
  finishing: { size: null, innerPrintEnabled: false, innerPrint: '', innerPrintAsset: null, ideaFiles: [], notes: '' },
};

const HISTORY = {
  stack: [],
  index: -1,
};

function pushHistory() {
  const snapshot = JSON.stringify(STATE);
  if (HISTORY.index >= 0 && HISTORY.stack[HISTORY.index] === snapshot) return;
  HISTORY.stack = HISTORY.stack.slice(0, HISTORY.index + 1);
  HISTORY.stack.push(snapshot);
  if (HISTORY.stack.length > 30) HISTORY.stack.shift();
  HISTORY.index = HISTORY.stack.length - 1;
  updateUndoRedoButtons();
}

function undoState() {
  if (HISTORY.index <= 0) return;
  HISTORY.index--;
  STATE = JSON.parse(HISTORY.stack[HISTORY.index]);
  syncUIFromState();
  refreshPreview(false);
}

function redoState() {
  if (HISTORY.index >= HISTORY.stack.length - 1) return;
  HISTORY.index++;
  STATE = JSON.parse(HISTORY.stack[HISTORY.index]);
  syncUIFromState();
  refreshPreview(false);
}

function updateUndoRedoButtons() {
  const undoBtn = document.getElementById('btn-undo');
  const redoBtn = document.getElementById('btn-redo');
  if (undoBtn) {
    undoBtn.disabled = HISTORY.index <= 0;
    undoBtn.classList.toggle('opacity-35', HISTORY.index <= 0);
  }
  if (redoBtn) {
    redoBtn.disabled = HISTORY.index >= HISTORY.stack.length - 1;
    redoBtn.classList.toggle('opacity-35', HISTORY.index >= HISTORY.stack.length - 1);
  }
}

// ============================================================
// 6. INTERACTIVE DROPZONE OVERLAYS ON MAIN STAGE
// ============================================================
const ZONE_OVERLAYS = {
  front: [
    { id: 'rightChest', label: 'الصدر الأيمن', style: 'left: 26.5%; top: 21%; width: 17%; height: 15.5%;' },
    { id: 'leftChest',  label: 'الصدر الأيسر', style: 'left: 56.5%; top: 21%; width: 17%; height: 15.5%;' },
  ],
  back: [
    { id: 'backMain', label: 'تصميم الظهر', style: 'left: 28%; top: 16%; width: 44%; height: 47%;' },
    { id: 'backName', label: 'الاسم على الظهر', style: 'left: 30%; top: 67%; width: 40%; height: 10.5%;' },
  ],
  right: [
    { id: 'right_top',    label: 'أعلى الكم الأيمن', style: 'left: 39%; top: 23.5%; width: 21%; height: 15.5%;' },
    { id: 'right_middle', label: 'وسط الكم الأيمن', style: 'left: 39%; top: 48.5%; width: 21%; height: 15.5%;' },
    { id: 'right_bottom', label: 'أسفل الكم الأيمن', style: 'left: 39%; top: 73.5%; width: 21%; height: 15.5%;' },
  ],
  left: [
    { id: 'left_top',    label: 'أعلى الكم الأيسر', style: 'left: 39%; top: 23.5%; width: 21%; height: 15.5%;' },
    { id: 'left_middle', label: 'وسط الكم الأيسر', style: 'left: 39%; top: 48.5%; width: 21%; height: 15.5%;' },
    { id: 'left_bottom', label: 'أسفل الكم الأيسر', style: 'left: 39%; top: 73.5%; width: 21%; height: 15.5%;' },
  ],
};

function getZoneValue(zoneKey) {
  if (zoneKey === 'leftChest') return STATE.front.leftChest;
  if (zoneKey === 'rightChest') return STATE.front.rightChest;
  if (zoneKey === 'backMain') return STATE.back.main;
  if (zoneKey === 'backName') return STATE.back.name?.text ? { text: STATE.back.name.text } : null;
  if (zoneKey.startsWith('right_')) return STATE.sleeves.right[zoneKey.replace('right_', '')];
  if (zoneKey.startsWith('left_')) return STATE.sleeves.left[zoneKey.replace('left_', '')];
  if (zoneKey === 'innerPrint') return STATE.finishing.innerPrintAsset || (STATE.finishing.innerPrint ? { note: STATE.finishing.innerPrint } : null);
  return null;
}

function setZoneValue(zoneKey, val) {
  if (zoneKey === 'leftChest') STATE.front.leftChest = val;
  else if (zoneKey === 'rightChest') STATE.front.rightChest = val;
  else if (zoneKey === 'backMain') STATE.back.main = val;
  else if (zoneKey.startsWith('right_')) STATE.sleeves.right[zoneKey.replace('right_', '')] = val;
  else if (zoneKey.startsWith('left_')) STATE.sleeves.left[zoneKey.replace('left_', '')] = val;
  else if (zoneKey === 'innerPrint') {
    STATE.finishing.innerPrintAsset = val;
    if (val?.note) STATE.finishing.innerPrint = val.note;
    else if (!val) STATE.finishing.innerPrint = '';
    refreshInnerPrintBox();
  }
}

function renderActiveStage() {
  const stage = document.getElementById('main-jacket-stage');
  if (!stage) return;

  const svgMarkup = buildViewSVG(ACTIVE_VIEW, STATE, { svgClass: 'w-full h-full max-h-[470px] object-contain select-none' });
  const zones = ZONE_OVERLAYS[ACTIVE_VIEW] || [];

  let hotspotsHtml = '';
  if (SHOW_GUIDES) {
    hotspotsHtml = zones.map(z => {
      const val = getZoneValue(z.id);
      const hasContent = Boolean(val);
      return `
        <button type="button"
                onclick="openZonePopover('${z.id}', '${z.label}')"
                title="${z.label}"
                style="${z.style}"
                class="studio-hotspot ${hasContent ? 'has-content' : ''}">
          <span class="hotspot-plus">${hasContent ? '✎' : '+'}</span>
        </button>`;
    }).join('');
  }

  stage.innerHTML = `
    <div class="relative mx-auto w-full max-w-[440px] aspect-[570/621]">
      ${svgMarkup}
      ${hotspotsHtml}
    </div>`;
}

function renderThumbnails() {
  for (const v of ['front', 'back', 'right', 'left']) {
    const el = document.getElementById(`thumb-svg-${v}`);
    if (el) el.innerHTML = buildViewSVG(v, STATE, { isThumb: true, svgClass: 'w-full h-full object-contain' });
    const btn = document.getElementById(`thumb-btn-${v}`);
    if (btn) {
      btn.classList.toggle('is-active', v === ACTIVE_VIEW);
    }
  }
  const summaryThumb = document.getElementById('summary-jacket-thumb');
  if (summaryThumb) {
    summaryThumb.innerHTML = buildViewSVG('front', STATE, { isThumb: true, svgClass: 'w-full h-full object-contain' });
  }
}

function switchView(view) {
  ACTIVE_VIEW = view;
  renderActiveStage();
  renderThumbnails();
}

// ============================================================
// 7. ORDER SUMMARY & PRICE REFRESH
// ============================================================
function refreshSummaryAndPrice() {
  const calc = calculatePriceClient(STATE, PRICING_MATRIX);

  const totalEl = document.getElementById('price-display');
  if (totalEl) totalEl.textContent = calc.total_price.toFixed(0) + ' ر.س';

  const unitEl = document.getElementById('summary-unit-price');
  if (unitEl) unitEl.textContent = calc.base_unit_price.toFixed(0) + ' ر.س';

  const sizeSummary = document.getElementById('summary-size');
  const cardSizeHint = document.getElementById('summary-card-size-hint');
  if (sizeSummary) {
    if (STATE.finishing.size) {
      sizeSummary.textContent = STATE.finishing.size;
      sizeSummary.className = 'font-bold text-[#2A113D]';
      if (cardSizeHint) cardSizeHint.textContent = `المقاس: ${STATE.finishing.size}`;
    } else {
      sizeSummary.textContent = 'لم يُحدّد';
      sizeSummary.className = 'font-bold text-rose-600';
      if (cardSizeHint) cardSizeHint.textContent = 'اختاري المقاس';
    }
  }

  const bodyMatLabel = STATE.materials.body === 'leather' ? 'جلد' : 'قطن';
  const sleevesMatLabel = STATE.materials.sleeves === 'leather' ? 'جلد' : 'قطن';
  const bodyEl = document.getElementById('summary-body');
  if (bodyEl) bodyEl.textContent = `${bodyMatLabel} - ${STATE.colorNames.body || 'أسود'}`;

  const sleevesEl = document.getElementById('summary-sleeves');
  if (sleevesEl) sleevesEl.textContent = `${sleevesMatLabel} - ${STATE.colorNames.sleeves || 'أبيض'}`;

  const ribEl = document.getElementById('summary-ribbing');
  if (ribEl) ribEl.textContent = STATE.colorNames.ribbing || 'أسود';

  const backNameEl = document.getElementById('summary-back-name');
  if (backNameEl) backNameEl.textContent = STATE.back.name?.text ? STATE.back.name.text : '—';

  const patchesEl = document.getElementById('summary-patches');
  if (patchesEl) patchesEl.textContent = calc.patch_count > 0 ? `${calc.patch_count} باتش` : 'لا يوجد';

  const breakdown = document.getElementById('price-breakdown');
  if (breakdown) {
    let html = `
      <div class="flex items-center justify-between text-xs text-taupe">
        <span>سعر الجاكيت</span>
        <span class="font-bold text-[#2A113D]">${calc.base_unit_price.toFixed(0)} ر.س</span>
      </div>`;
    for (const a of calc.addons) {
      html += `
        <div class="flex items-center justify-between text-xs text-taupe">
          <span>${a.name}</span>
          <span class="font-bold text-[#5E377B]">+${a.price.toFixed(0)} ر.س</span>
        </div>`;
    }
    if (STATE.quantity > 1) {
      html += `
        <div class="flex items-center justify-between text-xs font-bold text-[#2A113D]">
          <span>الكمية</span>
          <span>× ${STATE.quantity}</span>
        </div>`;
    }
    breakdown.innerHTML = html;
  }
}

function refreshPreview(saveHistory = true) {
  if (saveHistory) pushHistory();
  renderActiveStage();
  renderThumbnails();
  refreshSummaryAndPrice();
}

// ============================================================
// 8. READY COLOR COMBOS
// ============================================================
const COLOR_COMBOS = [
  { id: 'all-black',      name: 'أسود كامل',     body: '#1a1a1a', bodyName: 'أسود', sleeves: '#1a1a1a', sleevesName: 'أسود', collar: '#1a1a1a', cuffs: '#1a1a1a', ribName: 'أسود كامل' },
  { id: 'black-grey',     name: 'أسود ورمادي',   body: '#1a1a1a', bodyName: 'أسود', sleeves: '#6b7280', sleevesName: 'رمادي', collar: '#1a1a1a', cuffs: '#f5f5f5', ribName: 'أسود بخط أبيض' },
  { id: 'black-navy',     name: 'أسود وكحلي',    body: '#1a1a1a', bodyName: 'أسود', sleeves: '#10223e', sleevesName: 'كحلي', collar: '#10223e', cuffs: '#f5f5f5', ribName: 'كحلي بخط أبيض' },
  { id: 'black-olive',    name: 'أسود وزيتي',    body: '#1a1a1a', bodyName: 'أسود', sleeves: '#1b3b2b', sleevesName: 'زيتي', collar: '#1b3b2b', cuffs: '#f5f5f5', ribName: 'زيتي بخط أبيض' },
  { id: 'black-burgundy', name: 'أسود وبرغندي',  body: '#1a1a1a', bodyName: 'أسود', sleeves: '#5a1530', sleevesName: 'برغندي', collar: '#5a1530', cuffs: '#f5f5f5', ribName: 'برغندي بخط أبيض' },
  { id: 'black-beige',    name: 'أسود وبيج',     body: '#1a1a1a', bodyName: 'أسود', sleeves: '#d6c5ae', sleevesName: 'بيج', collar: '#1a1a1a', cuffs: '#f5f5f5', ribName: 'أسود بخط كريمي' },
];

function renderColorCombos() {
  const container = document.getElementById('color-combos-grid');
  if (!container) return;
  container.innerHTML = COLOR_COMBOS.map(combo => {
    const tempState = {
      colors: { body: combo.body, sleeves: combo.sleeves, collar: combo.collar, cuffs: combo.cuffs },
      front: {}, back: { name: {} }, sleeves: { right: {}, left: {} },
    };
    const svg = buildViewSVG('front', tempState, { isThumb: true, svgClass: 'w-12 h-12 mx-auto object-contain' });
    return `
      <button type="button" onclick="applyColorCombo('${combo.id}')" data-combo-id="${combo.id}"
              class="combo-card group">
        <div class="mb-1 flex items-center justify-center">${svg}</div>
        <span class="block text-[11px] font-bold text-[#2A113D] truncate">${combo.name}</span>
      </button>`;
  }).join('');
}

function applyColorCombo(comboId) {
  const combo = COLOR_COMBOS.find(c => c.id === comboId);
  if (!combo) return;
  STATE.colors.body = combo.body;
  STATE.colors.sleeves = combo.sleeves;
  STATE.colors.collar = combo.collar;
  STATE.colors.cuffs = combo.cuffs;
  STATE.colorNames.body = combo.bodyName;
  STATE.colorNames.sleeves = combo.sleevesName;
  STATE.colorNames.ribbing = combo.ribName;

  document.querySelectorAll('.combo-card').forEach(c => c.classList.toggle('is-active', c.dataset.comboId === comboId));
  syncSwatchesUI();
  refreshPreview();
}

function syncSwatchesUI() {
  document.querySelectorAll('[data-color-btn]').forEach(btn => {
    const t = btn.dataset.colorTarget;
    btn.classList.toggle('is-selected', STATE.colors[t]?.toLowerCase() === btn.dataset.hex?.toLowerCase());
  });
}

function syncUIFromState() {
  syncSwatchesUI();
  document.querySelectorAll('[data-material-btn]').forEach(btn => {
    const t = btn.dataset.materialTarget;
    const m = btn.dataset.material;
    btn.classList.toggle('is-active', STATE.materials[t] === m);
  });
  document.querySelectorAll('[data-size-btn]').forEach(btn => {
    btn.classList.toggle('is-active', STATE.finishing.size === btn.dataset.size);
  });
  const glitterEl = document.getElementById('glitter-toggle');
  if (glitterEl) glitterEl.checked = Boolean(STATE.back.glitter);
  const innerEl = document.getElementById('inner-print-toggle');
  if (innerEl) {
    innerEl.checked = Boolean(STATE.finishing.innerPrintEnabled);
    document.getElementById('inner-print-panel')?.classList.toggle('hidden', !innerEl.checked);
  }
  refreshInnerPrintBox();
}

// ============================================================
// 9. ZONE POPOVER / MODAL (Patches, Letters, Upload, Back Name)
// ============================================================
const BUILTIN_PATCHES = [
  { id: 'builtin-grad-cap', name: 'قبعة تخرج', svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><polygon points="50,18 92,38 50,58 8,38" fill="#2A113D" stroke="#f3d8a7" stroke-width="3"/><path d="M25,47 v18 c0,10 50,10 50,0 v-18" fill="#5E377B" stroke="#f3d8a7" stroke-width="2.5"/><line x1="86" y1="40" x2="86" y2="72" stroke="#f3d8a7" stroke-width="3"/><circle cx="86" cy="74" r="4" fill="#f3d8a7"/></svg>` },
  { id: 'builtin-senior-26', name: 'SENIOR 26', svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 100"><rect x="6" y="16" width="108" height="68" rx="14" fill="#2A113D" stroke="#f3d8a7" stroke-width="4"/><text x="60" y="45" fill="#ffffff" font-size="16" font-weight="800" font-family="Arial" text-anchor="middle">SENIOR</text><text x="60" y="72" fill="#f3d8a7" font-size="26" font-weight="900" font-family="Arial" text-anchor="middle">2026</text></svg>` },
  { id: 'builtin-star', name: 'نجمة ذهبية', svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><polygon points="50,8 62,36 92,38 69,58 76,88 50,72 24,88 31,58 8,38 38,36" fill="#f3d8a7" stroke="#2A113D" stroke-width="4"/></svg>` },
  { id: 'builtin-crown', name: 'تاج ملكي', svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path d="M12,72 L18,30 L38,48 L50,22 L62,48 L82,30 L88,72 Z" fill="#f3d8a7" stroke="#2A113D" stroke-width="4"/><rect x="12" y="74" width="76" height="10" rx="4" fill="#5E377B"/></svg>` },
  { id: 'builtin-heart', name: 'قلب ليلكي', svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path d="M50,86 C20,66 10,48 10,32 C10,18 22,10 34,10 C42,10 47,15 50,21 C53,15 58,10 66,10 C78,10 90,18 90,32 C90,48 80,66 50,86 Z" fill="#BE95C3" stroke="#2A113D" stroke-width="4"/></svg>` },
  { id: 'builtin-ribbon', name: 'فيونكة', svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path d="M50,50 L15,25 C8,38 8,62 15,75 Z M50,50 L85,25 C92,38 92,62 85,75 Z" fill="#f4b6d1" stroke="#2A113D" stroke-width="3.5"/><circle cx="50" cy="50" r="9" fill="#2A113D"/></svg>` },
];

function svgToDataUrl(svgString) {
  return 'data:image/svg+xml;utf8,' + encodeURIComponent(svgString);
}

function createChenilleLetterDataUrl(letter, bg = '#2A113D', fg = '#ffffff') {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect x="8" y="8" width="84" height="84" rx="18" fill="${bg}" stroke="#f3d8a7" stroke-width="5"/><text x="50" y="67" fill="${fg}" font-size="56" font-weight="900" font-family="Georgia, serif" text-anchor="middle">${escapeXml(letter)}</text></svg>`;
  return svgToDataUrl(svg);
}

function openZonePopover(zoneKey, label, initialTab = 'upload') {
  ACTIVE_ZONE_TARGET = zoneKey;
  const dialog = document.getElementById('zone-editor-dialog');
  const titleEl = document.getElementById('zone-dialog-title');
  const bodyEl = document.getElementById('zone-dialog-body');
  if (!dialog || !bodyEl) return;

  titleEl.textContent = label || 'تخصيص الموضع';

  if (zoneKey === 'backName') {
    const nm = STATE.back.name || { text: '', font: 'Tajawal', color: '#f5d6c6', size: 46 };
    const fontOptions = (window.YARA_FONTS || [
      { name: 'Tajawal', family: 'Tajawal', is_arabic: true },
      { name: 'Cairo', family: 'Cairo', is_arabic: true },
      { name: 'Playfair Display', family: 'Playfair Display', is_arabic: false },
    ]).map(f => `<option value="${f.family}" ${nm.font === f.family ? 'selected' : ''}>${f.name}</option>`).join('');

    bodyEl.innerHTML = `
      <div class="space-y-4">
        <div>
          <label class="block text-xs font-bold text-[#2A113D] mb-1.5">الاسم أو العبارة على الظهر</label>
          <input type="text" id="modal-back-name-input" maxlength="30" value="${escapeXml(nm.text || '')}" placeholder="مثال: YARA 2026 أو اسمكِ"
                 class="w-full rounded-xl border border-line px-3.5 py-2.5 text-sm outline-none focus:border-[#5E377B]">
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-[#2A113D] mb-1.5">الخط</label>
            <select id="modal-back-font-select" class="w-full rounded-xl border border-line px-3 py-2 text-xs outline-none focus:border-[#5E377B]">
              ${fontOptions}
            </select>
          </div>
          <div>
            <label class="block text-xs font-bold text-[#2A113D] mb-1.5">لون الخيط</label>
            <div class="flex items-center gap-2">
              <input type="color" id="modal-back-color-input" value="${nm.color || '#f5d6c6'}" class="h-9 w-12 rounded-lg border border-line cursor-pointer">
              <button type="button" onclick="document.getElementById('modal-back-color-input').value='#ffffff'" class="h-6 w-6 rounded-full border border-gray-300 bg-white" title="أبيض"></button>
              <button type="button" onclick="document.getElementById('modal-back-color-input').value='#f3d8a7'" class="h-6 w-6 rounded-full border border-gray-300 bg-[#f3d8a7]" title="ذهبي"></button>
              <button type="button" onclick="document.getElementById('modal-back-color-input').value='#BE95C3'" class="h-6 w-6 rounded-full border border-gray-300 bg-[#BE95C3]" title="ليلكي"></button>
            </div>
          </div>
        </div>
        <div>
          <label class="block text-xs font-bold text-[#2A113D] mb-1">حجم الخط</label>
          <input type="range" id="modal-back-size-input" min="28" max="64" value="${nm.size || 46}" class="w-full accent-[#5E377B]">
        </div>
        <div class="flex items-center justify-between gap-2 pt-2">
          <button type="button" onclick="clearBackName()" class="rounded-xl border border-rose-200 px-4 py-2 text-xs font-bold text-rose-600 hover:bg-rose-50">حذف الاسم</button>
          <button type="button" onclick="applyBackNameFromModal()" class="studio-primary-btn" style="width:auto;padding:0.6rem 1.35rem;">اعتماد على الجاكيت</button>
        </div>
      </div>`;
  } else {
    const existing = getZoneValue(zoneKey);
    const dbPatches = window.YARA_PATCHES || [];
    const showLettersTab = (zoneKey === 'leftChest' || zoneKey === 'rightChest' || zoneKey.startsWith('right_') || zoneKey.startsWith('left_'));

    const allPatchesHtml = [
      ...dbPatches.map(p => `
        <button type="button" onclick="selectZonePatch('${p.image_url}', '${p.id}', '${escapeXml(p.name)}')"
                class="flex flex-col items-center gap-1 rounded-xl border border-line bg-[#fdf9ff] p-2 hover:border-[#5E377B] transition">
          <img src="${p.image_url}" alt="${escapeXml(p.name)}" class="h-12 w-12 object-contain">
          <span class="text-[10px] font-bold text-[#2A113D] truncate w-full text-center">${escapeXml(p.name)}</span>
        </button>`),
      ...BUILTIN_PATCHES.map(bp => {
        const url = svgToDataUrl(bp.svg);
        return `
          <button type="button" onclick="selectZonePatch('${url}', '${bp.id}', '${bp.name}')"
                  class="flex flex-col items-center gap-1 rounded-xl border border-line bg-[#fdf9ff] p-2 hover:border-[#5E377B] transition">
            <img src="${url}" alt="${bp.name}" class="h-12 w-12 object-contain">
            <span class="text-[10px] font-bold text-[#2A113D] truncate w-full text-center">${bp.name}</span>
          </button>`;
      })
    ].join('');

    const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('');
    const lettersHtml = letters.map(ch => `
      <button type="button" onclick="selectZoneLetter('${ch}')"
              class="h-10 rounded-lg border border-line bg-[#fdf9ff] text-sm font-black text-[#2A113D] hover:bg-[#5E377B] hover:text-white transition">
        ${ch}
      </button>`).join('');

    bodyEl.innerHTML = `
      <div class="space-y-4">
        <div class="ztab-bar ${showLettersTab ? 'has-letters' : ''}">
          <button type="button" data-ztab="upload" onclick="switchZoneTab('upload')" class="ztab-btn">رفع صورة</button>
          <button type="button" data-ztab="library" onclick="switchZoneTab('library')" class="ztab-btn">المكتبة</button>
          ${showLettersTab ? `<button type="button" data-ztab="letters" onclick="switchZoneTab('letters')" class="ztab-btn">الحروف</button>` : ''}
          <button type="button" data-ztab="note" onclick="switchZoneTab('note')" class="ztab-btn">تعليمة</button>
        </div>

        <div id="zpanel-upload" class="zpanel space-y-3">
          <label for="zone-file-input" class="flex flex-col items-center justify-center rounded-2xl border-2 border-dashed border-[#BE95C3] bg-[#fdf9ff] p-6 text-center cursor-pointer hover:border-[#5E377B]">
            <input type="file" id="zone-file-input" accept="image/*" class="hidden">
            <svg class="h-8 w-8 text-[#5E377B] mb-2" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"/></svg>
            <span class="text-xs font-bold text-[#2A113D]">اضغطي لرفع شعار أو صورة مخصصة</span>
            <span class="text-[11px] text-taupe mt-1">PNG / JPG / SVG</span>
          </label>
        </div>

        <div id="zpanel-library" class="zpanel hidden">
          <div class="studio-3col-grid max-h-60 overflow-y-auto p-1">
            ${allPatchesHtml}
          </div>
        </div>

        ${showLettersTab ? `
          <div id="zpanel-letters" class="zpanel hidden space-y-3">
            <div class="grid grid-cols-7 gap-1.5 max-h-56 overflow-y-auto p-1">
              ${lettersHtml}
            </div>
          </div>` : ''}

        <div id="zpanel-note" class="zpanel hidden space-y-3">
          <textarea id="zone-note-input" rows="3" placeholder="اكتبي تعليمة للمصمم لهذا الموضع (مثال: شعار الجامعة بالذهبي)..."
                    class="w-full rounded-xl border border-line p-3 text-xs outline-none focus:border-[#5E377B]">${escapeXml(existing?.note || '')}</textarea>
          <button type="button" onclick="saveZoneNote()" class="studio-primary-btn">حفظ التعليمة</button>
        </div>

        ${existing ? `
          <div class="pt-2 border-t border-line flex justify-between items-center">
            <span class="text-[11px] text-taupe">يوجد عنصر مضاف في هذا الموضع</span>
            <button type="button" onclick="removeCurrentZone()" class="rounded-lg border border-rose-200 px-3 py-1.5 text-xs font-bold text-rose-600 hover:bg-rose-50">حذف من الموضع</button>
          </div>` : ''}
      </div>`;

    const fileInput = document.getElementById('zone-file-input');
    if (fileInput) {
      fileInput.addEventListener('change', async function (e) {
        const file = e.target.files[0];
        if (!file) return;
        const uploadType = zoneKey.includes('Chest') ? 'chest_logo' : (zoneKey === 'backMain' ? 'back_logo' : 'sleeve_patch');
        try {
          const data = await uploadFile(file, uploadType);
          if (data.success) {
            setZoneValue(zoneKey, { url: data.url, name: data.name });
            refreshPreview();
            closeZoneDialog();
            showToast('تم رفع الشعار وإضافته للجاكيت!');
          }
        } catch (err) {
          showToast('فشل رفع الملف: ' + err.message, 'error');
        }
      });
    }
    switchZoneTab(initialTab);
  }

  if (typeof dialog.showModal === 'function') dialog.showModal();
  else dialog.setAttribute('open', '');
}

function closeZoneDialog() {
  const dialog = document.getElementById('zone-editor-dialog');
  if (dialog && typeof dialog.close === 'function') dialog.close();
}

function switchZoneTab(tab) {
  document.querySelectorAll('.zpanel').forEach(p => p.classList.add('hidden'));
  document.getElementById(`zpanel-${tab}`)?.classList.remove('hidden');
  document.querySelectorAll('.ztab-btn').forEach(b => {
    b.classList.toggle('is-active', b.dataset.ztab === tab);
  });
}

function selectZonePatch(url, id, name) {
  if (!ACTIVE_ZONE_TARGET) return;
  setZoneValue(ACTIVE_ZONE_TARGET, { url, id, name });
  refreshPreview();
  closeZoneDialog();
  showToast('تمت إضافة الباتش بنجاح!');
}

function selectZoneLetter(ch) {
  if (!ACTIVE_ZONE_TARGET) return;
  const url = createChenilleLetterDataUrl(ch, STATE.colors.collar || '#2A113D', '#ffffff');
  setZoneValue(ACTIVE_ZONE_TARGET, { url, id: `letter-${ch}`, name: `حرف ${ch}` });
  refreshPreview();
  closeZoneDialog();
  showToast(`تمت إضافة حرف ${ch}!`);
}

function saveZoneNote() {
  if (!ACTIVE_ZONE_TARGET) return;
  const note = document.getElementById('zone-note-input')?.value.trim();
  if (!note) return;
  setZoneValue(ACTIVE_ZONE_TARGET, { note });
  refreshPreview();
  closeZoneDialog();
  showToast('تم حفظ التعليمة للمصمم!');
}

function removeCurrentZone() {
  if (!ACTIVE_ZONE_TARGET) return;
  setZoneValue(ACTIVE_ZONE_TARGET, null);
  refreshPreview();
  closeZoneDialog();
  showToast('تم حذف الباتش من الموضع');
}

function applyBackNameFromModal() {
  const txt = document.getElementById('modal-back-name-input')?.value.slice(0, 30) || '';
  const font = document.getElementById('modal-back-font-select')?.value || 'Tajawal';
  const color = document.getElementById('modal-back-color-input')?.value || '#f5d6c6';
  const size = parseInt(document.getElementById('modal-back-size-input')?.value || '46', 10);
  STATE.back.name = { text: txt, font, color, size };
  refreshPreview();
  closeZoneDialog();
}

function clearBackName() {
  STATE.back.name.text = '';
  refreshPreview();
  closeZoneDialog();
}

function refreshInnerPrintBox() {
  const box = document.getElementById('inner-print-preview-box');
  if (!box) return;
  const asset = STATE.finishing.innerPrintAsset;
  if (asset?.url) {
    box.innerHTML = `<img src="${asset.url}" class="max-h-20 mx-auto object-contain rounded-lg"><span class="block text-[10px] text-[#5E377B] mt-1 font-bold">${escapeXml(asset.name || 'تم الاختيار')}</span>`;
  } else if (STATE.finishing.innerPrint) {
    box.innerHTML = `<span class="text-xs font-bold text-[#2A113D]">${escapeXml(STATE.finishing.innerPrint)}</span>`;
  } else {
    box.innerHTML = `<span class="text-xs text-taupe">لم يتم الاختيار بعد</span>`;
  }
}

// ============================================================
// 10. SERVER ACTIONS (Upload, Draft, Add to Cart)
// ============================================================
async function uploadFile(file, uploadType) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('type', uploadType);
  return await djangoFetch('/customizer/api/upload/', {
    method: 'POST',
    body: formData,
  });
}

async function saveDraft(name) {
  const draftId = document.getElementById('draft-id')?.value || null;
  const draftTitle = name || document.getElementById('draft-name')?.value || STATE.draftName || 'تصميم جديد';
  STATE.draftName = draftTitle;
  const statusEl = document.getElementById('autosave-status');
  if (statusEl) statusEl.textContent = 'جاري الحفظ...';

  try {
    const data = await djangoFetch('/customizer/api/drafts/', {
      method: 'POST',
      body: JSON.stringify({ name: draftTitle, config: STATE, draft_id: draftId }),
    });
    if (data.success) {
      const draftEl = document.getElementById('draft-id');
      if (draftEl) draftEl.value = data.draft_id;
      if (statusEl) statusEl.textContent = 'تم الحفظ في مسوداتكِ';
      showToast(data.message || 'تم حفظ المسودة!');
    }
    return data;
  } catch (e) {
    if (statusEl) statusEl.textContent = 'جاري الحفظ تلقائياً...';
    showToast('سجّلي الدخول لحفظ المسودة في حسابكِ', 'error');
  }
}

async function addToCart() {
  if (!STATE.finishing.size) {
    goToStep(1);
    document.getElementById('size-selector-group')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    showToast('فضلاً اختاري مقاس الجاكيت أولاً', 'error');
    return;
  }
  const size = STATE.finishing.size;
  const data = await djangoFetch('/orders/cart/add-custom-jacket/', {
    method: 'POST',
    body: JSON.stringify({ config: STATE, size, quantity: STATE.quantity || 1 }),
  });
  if (data.success) {
    showToast('تمت إضافة الجاكيت إلى السلة!');
    const countEl = document.getElementById('cart-count-badge');
    if (countEl) countEl.textContent = data.cart_count;
    setTimeout(() => { window.location.href = '/orders/cart/'; }, 1200);
  }
}

// ============================================================
// 11. 2-STEP NAVIGATION
// ============================================================
function goToStep(step) {
  CURRENT_STEP = step === 2 ? 2 : 1;
  document.querySelectorAll('[data-step-panel]').forEach(panel => {
    panel.classList.toggle('hidden', parseInt(panel.dataset.stepPanel, 10) !== CURRENT_STEP);
  });
  document.querySelectorAll('[data-step-btn]').forEach(btn => {
    const isActive = parseInt(btn.dataset.stepBtn, 10) === CURRENT_STEP;
    btn.classList.toggle('is-active', isActive);
  });
}

// ============================================================
// 12. BOOT
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('[data-svg-view]').forEach(el => {
    JACKET_SVG[el.dataset.svgView] = el.innerHTML;
  });

  const pricingEl = document.getElementById('pricing-data');
  if (pricingEl) {
    try { PRICING_MATRIX = JSON.parse(pricingEl.textContent); } catch (e) {}
  }

  const initialDraftEl = document.getElementById('initial-draft-data');
  if (initialDraftEl) {
    try {
      const draftObj = JSON.parse(initialDraftEl.textContent);
      if (draftObj && draftObj.config) {
        STATE = Object.assign({}, STATE, draftObj.config);
        const draftIdInput = document.getElementById('draft-id');
        const draftNameInput = document.getElementById('draft-name');
        if (draftIdInput) draftIdInput.value = draftObj.id || '';
        if (draftNameInput) draftNameInput.value = draftObj.name || 'تصميم جديد';
      }
    } catch (e) {}
  }

  renderColorCombos();
  pushHistory();
  goToStep(1);
  syncUIFromState();
  refreshPreview(false);

  // View thumbnails
  for (const v of ['front', 'back', 'right', 'left']) {
    document.getElementById(`thumb-btn-${v}`)?.addEventListener('click', () => switchView(v));
  }

  // Undo / Redo / Grid / Fullscreen
  document.getElementById('btn-undo')?.addEventListener('click', undoState);
  document.getElementById('btn-redo')?.addEventListener('click', redoState);
  document.getElementById('btn-toggle-grid')?.addEventListener('click', function () {
    SHOW_GUIDES = !SHOW_GUIDES;
    this.classList.toggle('is-active', SHOW_GUIDES);
    renderActiveStage();
  });
  document.getElementById('btn-fullscreen')?.addEventListener('click', function () {
    const wrap = document.getElementById('canvas-stage-wrapper');
    if (!wrap) return;
    if (!document.fullscreenElement) wrap.requestFullscreen?.().catch(() => {});
    else document.exitFullscreen?.();
  });

  // Color swatches
  document.querySelectorAll('[data-color-btn]').forEach(btn => {
    btn.addEventListener('click', function () {
      const target = this.dataset.colorTarget;
      const hex = this.dataset.hex;
      const cname = this.dataset.colorName || this.title || '';
      STATE.colors[target] = hex;
      STATE.colorNames[target] = cname;
      document.querySelectorAll('.combo-card').forEach(c => c.classList.remove('is-active'));
      syncSwatchesUI();
      refreshPreview();
    });
  });

  // Material toggles
  document.querySelectorAll('[data-material-btn]').forEach(btn => {
    btn.addEventListener('click', function () {
      const target = this.dataset.materialTarget;
      const mat = this.dataset.material;
      STATE.materials[target] = mat;
      document.querySelectorAll(`[data-material-btn][data-material-target="${target}"]`).forEach(b => b.classList.remove('is-active'));
      this.classList.add('is-active');
      refreshPreview();
    });
  });

  // Ribbing swatches
  document.querySelectorAll('[data-ribbing-btn]').forEach(btn => {
    btn.addEventListener('click', function () {
      STATE.ribbingId = this.dataset.ribbingId;
      STATE.colors.collar = this.dataset.collar;
      STATE.colors.cuffs = this.dataset.cuffs;
      STATE.colorNames.ribbing = this.dataset.ribName || 'مقلم';
      document.querySelectorAll('[data-ribbing-btn]').forEach(b => b.classList.remove('is-active'));
      this.classList.add('is-active');
      refreshPreview();
    });
  });

  // Size pills
  document.querySelectorAll('[data-size-btn]').forEach(btn => {
    btn.addEventListener('click', function () {
      STATE.finishing.size = this.dataset.size;
      document.querySelectorAll('[data-size-btn]').forEach(b => b.classList.remove('is-active'));
      this.classList.add('is-active');
      refreshSummaryAndPrice();
    });
  });

  // Step 2: Glitter toggle
  document.getElementById('glitter-toggle')?.addEventListener('change', function () {
    STATE.back.glitter = this.checked;
    refreshPreview();
  });

  // Step 2: Inner Print toggle
  document.getElementById('inner-print-toggle')?.addEventListener('change', function () {
    STATE.finishing.innerPrintEnabled = this.checked;
    document.getElementById('inner-print-panel')?.classList.toggle('hidden', !this.checked);
    refreshSummaryAndPrice();
  });

  // Step 2: Idea accordion & upload
  document.getElementById('idea-accordion-btn')?.addEventListener('click', function () {
    const panel = document.getElementById('idea-accordion-panel');
    const chevron = document.getElementById('idea-chevron');
    panel?.classList.toggle('hidden');
    chevron?.classList.toggle('rotate-180');
  });

  document.getElementById('idea-file-input')?.addEventListener('change', async function (e) {
    const file = e.target.files[0];
    if (!file) return;
    try {
      const data = await uploadFile(file, 'idea');
      if (data.success) {
        STATE.finishing.ideaFiles = STATE.finishing.ideaFiles || [];
        STATE.finishing.ideaFiles.push({ id: data.id, url: data.url, name: data.name });
        const preview = document.getElementById('idea-upload-preview');
        if (preview) {
          preview.innerHTML += `<div class="flex items-center gap-2 rounded-lg border border-line bg-white p-1.5 text-[11px]"><img src="${data.url}" class="h-8 w-8 rounded object-cover"><span class="truncate">${escapeXml(data.name)}</span></div>`;
        }
        showToast('تم رفع ملف الفكرة بنجاح!');
      }
    } catch (err) {
      showToast('فشل رفع الملف: ' + err.message, 'error');
    }
  });

  // Step buttons & nav
  document.querySelectorAll('[data-step-nav]').forEach(btn => {
    btn.addEventListener('click', () => goToStep(parseInt(btn.dataset.stepNav, 10)));
  });
  document.querySelectorAll('[data-step-btn]').forEach(btn => {
    btn.addEventListener('click', () => goToStep(parseInt(btn.dataset.stepBtn, 10)));
  });

  // Quantity
  document.getElementById('order-quantity')?.addEventListener('input', function () {
    STATE.quantity = Math.max(1, parseInt(this.value, 10) || 1);
    refreshSummaryAndPrice();
  });

  // Save draft, My drafts & Add to cart
  document.getElementById('save-draft-btn')?.addEventListener('click', () => saveDraft());
  document.getElementById('my-drafts-btn')?.addEventListener('click', async () => {
    const dialog = document.getElementById('my-drafts-dialog');
    const listEl = document.getElementById('my-drafts-list');
    if (!dialog || !listEl) return;
    listEl.innerHTML = '<div class="text-xs text-taupe text-center py-4">جاري تحميل المسودات...</div>';
    if (typeof dialog.showModal === 'function') dialog.showModal();
    try {
      const data = await djangoFetch('/customizer/api/drafts/', { method: 'GET' });
      const drafts = data.drafts || [];
      if (!drafts.length) {
        listEl.innerHTML = '<div class="text-xs text-taupe text-center py-4">لا توجد مسودات محفوظة في حسابكِ بعد.</div>';
        return;
      }
      listEl.innerHTML = '';
      drafts.forEach(d => {
        const row = document.createElement('div');
        row.className = 'flex items-center justify-between gap-2 rounded-xl border border-[#eadcf0] p-3';
        const info = document.createElement('div');
        const nameEl = document.createElement('div');
        nameEl.className = 'text-xs font-bold text-[#2A113D]';
        nameEl.textContent = d.name;
        const dateEl = document.createElement('div');
        dateEl.className = 'text-[10px] text-taupe';
        dateEl.textContent = d.updated_at;
        info.appendChild(nameEl);
        info.appendChild(dateEl);

        const actions = document.createElement('div');
        actions.className = 'flex items-center gap-1.5';
        const loadLink = document.createElement('a');
        loadLink.href = `?draft_id=${d.id}`;
        loadLink.className = 'rounded-lg bg-[#23112d] text-white px-2.5 py-1 text-[11px] font-bold';
        loadLink.textContent = 'تحميل';
        const delBtn = document.createElement('button');
        delBtn.type = 'button';
        delBtn.className = 'rounded-lg border border-rose-200 text-rose-600 px-2 py-1 text-[11px] font-bold cursor-pointer';
        delBtn.textContent = 'حذف';
        delBtn.addEventListener('click', async () => {
          await djangoFetch(`/customizer/api/drafts/${d.id}/`, { method: 'DELETE' });
          row.remove();
          showToast('تم حذف المسودة');
        });
        actions.appendChild(loadLink);
        actions.appendChild(delBtn);
        row.appendChild(info);
        row.appendChild(actions);
        listEl.appendChild(row);
      });
    } catch (err) {
      listEl.innerHTML = '<div class="text-xs text-rose-600 text-center py-4">يرجى تسجيل الدخول لعرض مسوداتكِ.</div>';
    }
  });
  document.getElementById('add-to-cart-btn')?.addEventListener('click', addToCart);
});
