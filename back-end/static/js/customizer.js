/**
 * ASEEL Senior - Jacket Customizer Engine (Vanilla JS)
 * Reverse-engineered SVG coloring + live preview rendering
 */

// ============================================================
// 1. SVG TEMPLATES — 4 views: front (a), back (n), right (r), left (i)
// ============================================================
const JACKET_SVG = {
  front: null,   // set dynamically from Django template
  back: null,
  right: null,
  left: null,
};

/**
 * Extract a named <g id="..."> group from SVG text and return its content.
 */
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

/**
 * Replace all fill attributes inside SVG group content with a given color.
 */
function recolorGroup(content, color) {
  return content.replace(/fill="[^"]*"/g, `fill="${color}"`);
}

/**
 * Color the 4 layers of an SVG view based on selected colors.
 * @param {string} svgText - raw SVG markup
 * @param {Object} colors  - {body, sleeves, ribbing, rib_lines}
 * @returns {{viewBox: string, inner: string}} 
 */
function colorSVG(svgText, colors) {
  const viewBoxMatch = svgText.match(/viewBox="([^"]+)"/);
  const viewBox = viewBoxMatch ? viewBoxMatch[1] : '0 0 570 621';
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
// 2. FRONT ZONES — coordinates for chest patches
// ============================================================
const FRONT_ZONES = {
  leftChest:  { x: 320, y: 130, w: 100, h: 100 },
  rightChest: { x: 150, y: 130, w: 100, h: 100 },
};

// ============================================================
// 3. BACK ZONES — coordinates for main embroidery and name
// ============================================================
const BACK_ZONES = {
  main: { x: 150, y: 100, w: 280, h: 320 },
  name: { x: 165, y: 430, w: 245, h: 60 },
};

// ============================================================
// 4. SLEEVE ZONES — 3 zones per sleeve
// ============================================================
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
// 5. VIEW RENDERER — builds <svg> HTML for a single view
// ============================================================
function renderView(view, state) {
  const svgText = JACKET_SVG[view];
  if (!svgText) return '';

  const colorMap = {
    body: state.colors.body,
    sleeves: state.colors.sleeves,
    ribbing: state.colors.collar,
    rib_lines: state.colors.cuffs,
  };

  const { viewBox, inner } = colorSVG(svgText, colorMap);

  // Build the adjusted viewBox for sleeve views (mirror offset)
  let finalViewBox = viewBox;
  if (view === 'right' || view === 'left') {
    const parts = viewBox.split(/\s+/).map(Number);
    if (parts.length === 4) {
      const [, , w, h] = parts;
      const targetW = 570.37;
      finalViewBox = `${-(targetW - w) / 2} 0 ${targetW} ${h}`;
    }
  }

  // Build overlay elements (images + name text)
  let overlays = '';
  if (view === 'front') {
    for (const zone of ['leftChest', 'rightChest']) {
      const el = state.front[zone];
      const rect = FRONT_ZONES[zone];
      if (el?.url) {
        overlays += `<image href="${el.url}" x="${rect.x}" y="${rect.y}" width="${rect.w}" height="${rect.h}" preserveAspectRatio="xMidYMid meet"/>`;
      }
    }
  } else if (view === 'back') {
    const main = state.back.main;
    const nm = state.back.name;
    if (main?.url) {
      overlays += `<image href="${main.url}" x="${BACK_ZONES.main.x}" y="${BACK_ZONES.main.y}" width="${BACK_ZONES.main.w}" height="${BACK_ZONES.main.h}" preserveAspectRatio="xMidYMid meet"/>`;
    }
    if (nm?.text) {
      const fontSize = Math.max(14, nm.size || 48);
      overlays += `<text x="${BACK_ZONES.name.x + BACK_ZONES.name.w / 2}" y="${BACK_ZONES.name.y + BACK_ZONES.name.h / 2 + 6}" fill="${nm.color || '#f5d6c6'}" font-size="${fontSize}" font-family="${nm.font || 'Tajawal'}" text-anchor="middle" dominant-baseline="middle">${nm.text}</text>`;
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

  const labels = { front: 'الأمام', back: 'الخلف', right: 'الكم الأيمن', left: 'الكم الأيسر' };
  return `
    <div class="rounded-xl border border-line/60 bg-muted/20 p-2 flex flex-col gap-1">
      <svg viewBox="${finalViewBox}" class="w-full h-auto" xmlns="http://www.w3.org/2000/svg">
        <g>${inner}</g>
        ${overlays}
      </svg>
      <p class="text-center text-xs text-taupe">${labels[view]}</p>
    </div>`;
}

// ============================================================
// 6. PREVIEW RENDERER — renders all 4 views
// ============================================================
function renderAllViews(state, container) {
  const views = ['front', 'back', 'right', 'left'];
  container.innerHTML = views.map(v => renderView(v, state)).join('');
}

// ============================================================
// 7. PRICING ENGINE (client-side mirror of server engine)
// ============================================================
function calculatePriceClient(state, pricingMatrix) {
  const qty = Math.max(1, state.quantity || 1);
  let baseUnit = pricingMatrix.base_per_jacket;
  if (qty >= 30) baseUnit = pricingMatrix.tier_30_60;
  else if (qty >= 15) baseUnit = pricingMatrix.tier_15_29;
  else if (qty >= 7) baseUnit = pricingMatrix.tier_7_14;

  let addons = [];
  let addonsTotal = 0;

  if (state.materials?.body === 'leather') {
    addons.push({ name: 'خامة الجسم من الجلد الفاخر', price: pricingMatrix.leather_body });
    addonsTotal += pricingMatrix.leather_body;
  }
  if (state.finishing?.innerPrintEnabled) {
    addons.push({ name: 'طباعة بطانة داخلية', price: pricingMatrix.inner_print });
    addonsTotal += pricingMatrix.inner_print;
  }
  if (state.back?.glitter) {
    addons.push({ name: 'خيوط تطريز لامعة (Glitter)', price: pricingMatrix.glitter_extra });
    addonsTotal += pricingMatrix.glitter_extra;
  }

  let patchCount = 0;
  for (const side of ['right', 'left']) {
    const sd = state.sleeves?.[side] || {};
    for (const z of ['top', 'middle', 'bottom']) if (sd[z]) patchCount++;
  }
  if (state.front?.leftChest) patchCount++;
  if (state.front?.rightChest) patchCount++;

  const freeLimit = pricingMatrix.library_free_count || 3;
  const extra = Math.max(0, patchCount - freeLimit);
  if (extra > 0) {
    const cost = extra * (pricingMatrix.library_patch_price || 10);
    addons.push({ name: `${extra} باتشات إضافية (+${freeLimit} مجاناً)`, price: cost });
    addonsTotal += cost;
  }

  const finalUnit = baseUnit + addonsTotal;
  return {
    base_unit_price: baseUnit,
    addons_total: addonsTotal,
    final_single_price: finalUnit,
    total_price: finalUnit * qty,
    addons,
  };
}

// ============================================================
// 8. MAIN APP STATE
// ============================================================
let PRICING_MATRIX = {};
let STATE = {
  orderType: 'individual',
  quantity: 1,
  materials: { body: 'cotton', sleeves: 'leather' },
  colors: { body: '#1a1a1a', sleeves: '#f5f5f5', collar: '#1a1a1a', cuffs: '#1a1a1a' },
  ribbingId: null,
  front: { leftChest: null, rightChest: null },
  sleeves: { right: { top: null, middle: null, bottom: null }, left: { top: null, middle: null, bottom: null } },
  back: { main: null, name: { text: '', font: 'Tajawal', color: '#f5d6c6', size: 48 }, glitter: false },
  finishing: { size: 'M', innerPrintEnabled: false, innerPrint: '', ideaFiles: [], notes: '' },
};

// Update price display
function refreshPriceDisplay() {
  const calc = calculatePriceClient(STATE, PRICING_MATRIX);
  const el = document.getElementById('price-display');
  if (el) {
    el.textContent = calc.total_price.toFixed(0) + ' ر.س';
  }
  const breakdown = document.getElementById('price-breakdown');
  if (breakdown) {
    let html = `<div class="text-sm text-taupe">سعر القطعة الأساسي: ${calc.base_unit_price.toFixed(0)} ر.س</div>`;
    for (const a of calc.addons) {
      html += `<div class="text-sm text-taupe">+ ${a.name}: ${a.price.toFixed(0)} ر.س</div>`;
    }
    if (STATE.quantity > 1) {
      html += `<div class="text-sm font-semibold text-plum">× ${STATE.quantity} جاكيت = ${calc.total_price.toFixed(0)} ر.س</div>`;
    }
    breakdown.innerHTML = html;
  }
}

// Refresh preview
function refreshPreview() {
  const container = document.getElementById('jacket-preview-container');
  if (container) renderAllViews(STATE, container);
  refreshPriceDisplay();
}

// ============================================================
// 9. DRAG AND DROP UPLOAD HELPER
// ============================================================
async function uploadFile(file, uploadType) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('type', uploadType);
  const data = await djangoFetch('/customizer/api/upload/', {
    method: 'POST',
    body: formData,
  });
  return data;
}

// ============================================================
// 10. SAVE DRAFT TO SERVER
// ============================================================
async function saveDraft(name) {
  const draftId = document.getElementById('draft-id')?.value || null;
  const data = await djangoFetch('/customizer/api/drafts/', {
    method: 'POST',
    body: JSON.stringify({ name: name || STATE.draftName || 'تصميم جاكيتي', config: STATE, draft_id: draftId }),
  });
  if (data.success) {
    const draftEl = document.getElementById('draft-id');
    if (draftEl) draftEl.value = data.draft_id;
    showToast(data.message || 'تم حفظ المسودة!');
  }
  return data;
}

// ============================================================
// 11. ADD TO CART
// ============================================================
async function addToCart() {
  const size = STATE.finishing.size || 'M';
  const data = await djangoFetch('/orders/cart/add-custom-jacket/', {
    method: 'POST',
    body: JSON.stringify({ config: STATE, size, quantity: STATE.quantity || 1 }),
  });
  if (data.success) {
    showToast('تمت إضافة الجاكيت إلى السلة!');
    const countEl = document.getElementById('cart-count-badge');
    if (countEl) countEl.textContent = data.cart_count;
    setTimeout(() => { window.location.href = '/orders/cart/'; }, 1500);
  }
}

// ============================================================
// 12. STEP NAVIGATION
// ============================================================
let CURRENT_STEP = 1;
const TOTAL_STEPS = 5;

function goToStep(step) {
  if (step < 1 || step > TOTAL_STEPS) return;
  document.querySelectorAll('[data-step-panel]').forEach(panel => {
    const panelStep = parseInt(panel.dataset.stepPanel);
    panel.classList.toggle('hidden', panelStep !== step);
  });
  document.querySelectorAll('[data-step-btn]').forEach(btn => {
    const btnStep = parseInt(btn.dataset.stepBtn);
    btn.classList.toggle('active-step', btnStep === step);
  });
  CURRENT_STEP = step;
  refreshPreview();
}

// ============================================================
// 13. BOOT — connect everything
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  // Load SVG templates from inline elements
  const svgEls = document.querySelectorAll('[data-svg-view]');
  svgEls.forEach(el => {
    const view = el.dataset.svgView;
    JACKET_SVG[view] = el.innerHTML;
  });

  // Load pricing matrix from inline JSON
  const pricingEl = document.getElementById('pricing-data');
  if (pricingEl) {
    try { PRICING_MATRIX = JSON.parse(pricingEl.textContent); } catch (e) {}
  }

  // Initial render
  goToStep(1);
  refreshPreview();

  // ---- Color swatches ----
  document.querySelectorAll('[data-color-btn]').forEach(btn => {
    btn.addEventListener('click', function () {
      const target = this.dataset.colorTarget;  // 'body', 'sleeves', 'collar', 'cuffs'
      const hex = this.dataset.hex;
      STATE.colors[target] = hex;
      refreshPreview();
      // Update active state on siblings
      document.querySelectorAll(`[data-color-btn][data-color-target="${target}"]`).forEach(b => b.classList.remove('ring-2', 'ring-wine'));
      this.classList.add('ring-2', 'ring-wine');
    });
  });

  // ---- Material toggle ----
  document.querySelectorAll('[data-material-btn]').forEach(btn => {
    btn.addEventListener('click', function () {
      const target = this.dataset.materialTarget;  // 'body' or 'sleeves'
      const mat = this.dataset.material;
      STATE.materials[target] = mat;
      document.querySelectorAll(`[data-material-btn][data-material-target="${target}"]`).forEach(b => b.classList.remove('bg-plum', 'text-paper'));
      this.classList.add('bg-plum', 'text-paper');
      refreshPriceDisplay();
    });
  });

  // ---- Ribbing swatches ----
  document.querySelectorAll('[data-ribbing-btn]').forEach(btn => {
    btn.addEventListener('click', function () {
      STATE.ribbingId = this.dataset.ribbingId;
      STATE.colors.collar = this.dataset.collar;
      STATE.colors.cuffs = this.dataset.cuffs;
      document.querySelectorAll('[data-ribbing-btn]').forEach(b => b.classList.remove('ring-2', 'ring-wine'));
      this.classList.add('ring-2', 'ring-wine');
      refreshPreview();
    });
  });

  // ---- Name on back ----
  const nameInput = document.getElementById('back-name-text');
  if (nameInput) {
    nameInput.addEventListener('input', function () {
      STATE.back.name.text = this.value.slice(0, 30);
      refreshPreview();
    });
  }
  const fontSelect = document.getElementById('back-name-font');
  if (fontSelect) {
    fontSelect.addEventListener('change', function () {
      STATE.back.name.font = this.value;
      refreshPreview();
    });
  }
  const nameColorPicker = document.getElementById('back-name-color');
  if (nameColorPicker) {
    nameColorPicker.addEventListener('input', function () {
      STATE.back.name.color = this.value;
      refreshPreview();
    });
  }
  const nameSizeSlider = document.getElementById('back-name-size');
  if (nameSizeSlider) {
    nameSizeSlider.addEventListener('input', function () {
      STATE.back.name.size = parseInt(this.value);
      refreshPreview();
    });
  }

  // ---- Glitter toggle ----
  const glitterToggle = document.getElementById('glitter-toggle');
  if (glitterToggle) {
    glitterToggle.addEventListener('change', function () {
      STATE.back.glitter = this.checked;
      refreshPriceDisplay();
    });
  }

  // ---- Size selector ----
  document.querySelectorAll('[data-size-btn]').forEach(btn => {
    btn.addEventListener('click', function () {
      STATE.finishing.size = this.dataset.size;
      document.querySelectorAll('[data-size-btn]').forEach(b => b.classList.remove('bg-plum', 'text-paper'));
      this.classList.add('bg-plum', 'text-paper');
    });
  });

  // ---- Inner print toggle ----
  const innerPrintToggle = document.getElementById('inner-print-toggle');
  const innerPrintInput = document.getElementById('inner-print-text');
  if (innerPrintToggle) {
    innerPrintToggle.addEventListener('change', function () {
      STATE.finishing.innerPrintEnabled = this.checked;
      if (innerPrintInput) innerPrintInput.closest('[data-inner-print-panel]')?.classList.toggle('hidden', !this.checked);
      refreshPriceDisplay();
    });
  }
  if (innerPrintInput) {
    innerPrintInput.addEventListener('input', function () {
      STATE.finishing.innerPrint = this.value;
    });
  }

  // ---- Quantity ----
  const qtyInput = document.getElementById('order-quantity');
  if (qtyInput) {
    qtyInput.addEventListener('input', function () {
      STATE.quantity = Math.max(1, parseInt(this.value) || 1);
      refreshPriceDisplay();
    });
  }

  // ---- Patch library click ----
  document.querySelectorAll('[data-patch-btn]').forEach(btn => {
    btn.addEventListener('click', function () {
      const zone = this.dataset.zone;        // 'leftChest', 'rightChest'
      const sleeveView = this.dataset.view;  // 'right' or 'left' (for sleeve zones)
      const sleeveZone = this.dataset.sleeveZone;  // 'top', 'middle', 'bottom'
      const url = this.dataset.imageUrl;
      const id = this.dataset.patchId;

      if (zone && (zone === 'leftChest' || zone === 'rightChest')) {
        STATE.front[zone] = url ? { url, id } : null;
      } else if (sleeveView && sleeveZone) {
        STATE.sleeves[sleeveView] = STATE.sleeves[sleeveView] || {};
        STATE.sleeves[sleeveView][sleeveZone] = url ? { url, id } : null;
      }
      refreshPreview();
    });
  });

  // ---- Back logo upload ----
  document.querySelectorAll('[data-upload-zone]').forEach(dropzone => {
    const uploadType = dropzone.dataset.uploadZone;
    const fileInput = dropzone.querySelector('input[type="file"]');

    dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('border-wine'); });
    dropzone.addEventListener('dragleave', () => dropzone.classList.remove('border-wine'));
    dropzone.addEventListener('drop', async e => {
      e.preventDefault();
      dropzone.classList.remove('border-wine');
      const file = e.dataTransfer.files[0];
      if (file) await handleUpload(file, uploadType, dropzone);
    });
    if (fileInput) {
      fileInput.addEventListener('change', async e => {
        const file = e.target.files[0];
        if (file) await handleUpload(file, uploadType, dropzone);
      });
    }
  });

  async function handleUpload(file, uploadType, dropzone) {
    try {
      const data = await uploadFile(file, uploadType);
      if (data.success) {
        const preview = dropzone.querySelector('[data-upload-preview]');
        if (preview) {
          preview.innerHTML = `<img src="${data.url}" class="max-h-32 mx-auto rounded-lg object-contain"/>`;
        }
        if (uploadType === 'back_logo') STATE.back.main = { url: data.url };
        else if (uploadType === 'chest_logo_left') STATE.front.leftChest = { url: data.url };
        else if (uploadType === 'chest_logo_right') STATE.front.rightChest = { url: data.url };
        else if (uploadType === 'sleeve_patch') {
          // Map to current active sleeve zone
          // Simple: just store the URL and let user assign manually
        }
        refreshPreview();
        showToast('تم رفع الملف بنجاح!');
      }
    } catch (err) {
      showToast('فشل رفع الملف: ' + err.message, 'error');
    }
  }

  // ---- Step navigation buttons ----
  document.querySelectorAll('[data-step-nav]').forEach(btn => {
    btn.addEventListener('click', function () {
      const target = parseInt(this.dataset.stepNav);
      goToStep(target);
    });
  });
  document.querySelectorAll('[data-step-btn]').forEach(btn => {
    btn.addEventListener('click', function () {
      goToStep(parseInt(this.dataset.stepBtn));
    });
  });

  // ---- Save draft ----
  const saveDraftBtn = document.getElementById('save-draft-btn');
  if (saveDraftBtn) {
    saveDraftBtn.addEventListener('click', async function () {
      const name = document.getElementById('draft-name')?.value || STATE.draftName;
      await saveDraft(name);
    });
  }

  // ---- Add to cart ----
  const addToCartBtn = document.getElementById('add-to-cart-btn');
  if (addToCartBtn) {
    addToCartBtn.addEventListener('click', addToCart);
  }
});
