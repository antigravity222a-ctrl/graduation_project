/**
 * jacket-customizer.js
 * Full Vanilla JS customizer engine for the graduation jacket configurator.
 *
 * Depends on:
 *   - jacket-svgs.js    (JACKET_SVG_BACK, JACKET_SVG_FRONT, JACKET_SVG_RIGHT, JACKET_SVG_LEFT)
 *   - csrf.js           (getCsrfToken)
 *
 * Load order in template:
 *   <script src="{% static 'js/jacket-svgs.js' %}"></script>
 *   <script src="{% static 'js/csrf.js' %}"></script>
 *   <script src="{% static 'js/jacket-customizer.js' %}"></script>
 */

/* =========================================================
   STATE
   ========================================================= */

/** @type {Object} Global customizer state – single source of truth */
let customizerState = {
  orderType: 'individual',                    // 'individual' | 'group'
  materials: { body: 'cotton', sleeves: 'cotton' },
  colors: {
    body:    '#1a1a2e',                        // main jacket body
    sleeves: '#c8a97e',                        // sleeve panels
    collar:  '#c8a97e',                        // ribbing / collar
    cuffs:   '#c8a97e',                        // rib_lines / cuffs
  },
  ribbingId: null,                            // selected ribbing pattern id
  front: { leftChest: null, rightChest: null },
  sleeves: {
    right: { top: null, middle: null, bottom: null },
    left:  { top: null, middle: null, bottom: null },
  },
  back: {
    main: null,
    name: { text: '', font: 'Tajawal', color: '#f5d6c6', size: 48 },
    glitter: false,
  },
  finishing: {
    size: 'L',
    innerPrintEnabled: false,
    innerPrint: null,
    ideaFiles: [],
    notes: '',
  },
};

let currentStep  = 1;
const TOTAL_STEPS = 5;

/* =========================================================
   DEBOUNCE HELPER
   ========================================================= */

/**
 * Returns a debounced version of `fn` that fires after `wait` ms of quiet.
 * @param {Function} fn
 * @param {number}   wait  milliseconds
 * @returns {Function}
 */
function debounce(fn, wait) {
  let timer = null;
  return function (...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), wait);
  };
}

const debouncedCalculatePrice = debounce(calculatePrice, 500);

/* =========================================================
   SVG RENDERING
   ========================================================= */

/**
 * applyColors – recolour named SVG groups in-place via regex.
 *
 * Strategy:
 *   For each named <g id="..."> group, we find the XML substring
 *   that belongs to that group (from its opening tag to its matching
 *   </g>) and replace every fill="#xxxxxx" inside it with the
 *   appropriate colour from `colors`.  The #constant group is left
 *   untouched.  We then reassemble the full SVG string.
 *
 * @param {string} svgStr - Raw SVG template string.
 * @param {Object} colors - { body, sleeves, collar, cuffs }
 * @returns {string}       Recoloured SVG string.
 */
function applyColors(svgStr, colors) {
  /**
   * Find the substring of `str` occupied by the top-level <g id="gid">
   * element (from opening tag through its matching </g>).
   * Returns { start, end } indices or null if not found.
   */
  function findGroup(str, gid) {
    // Match the opening tag (may have extra attributes)
    const openRe = new RegExp(`<g\\s+id=["']${gid}["'][^>]*>`, 'i');
    const openMatch = openRe.exec(str);
    if (!openMatch) return null;

    const start = openMatch.index;
    let pos     = start + openMatch[0].length;
    let depth   = 1;

    while (depth > 0 && pos < str.length) {
      const nextOpen  = str.indexOf('<g', pos);
      const nextClose = str.indexOf('</g>', pos);

      if (nextClose === -1) break; // malformed SVG

      if (nextOpen !== -1 && nextOpen < nextClose) {
        depth++;
        pos = nextOpen + 2;
      } else {
        depth--;
        pos = nextClose + 4;
      }
    }

    return { start, end: pos };
  }

  /**
   * Replace all fill="#xxx" / fill="#xxxxxx" occurrences within a
   * substring, leaving stroke and other attributes untouched.
   * @param {string} chunk
   * @param {string} color  New hex colour, e.g. "#1a1a2e"
   * @returns {string}
   */
  function recolorChunk(chunk, color) {
    return chunk.replace(/fill="#[0-9a-fA-F]{3,6}"/g, `fill="${color}"`);
  }

  // Map of SVG group id → colour value from state
  const groupColorMap = {
    body:      colors.body,
    sleeves:   colors.sleeves,
    ribbing:   colors.collar,
    rib_lines: colors.cuffs,
    // 'constant' is intentionally absent – not recoloured
  };

  let result = svgStr;

  for (const [gid, color] of Object.entries(groupColorMap)) {
    const range = findGroup(result, gid);
    if (!range) continue;

    const before = result.slice(0, range.start);
    const chunk  = result.slice(range.start, range.end);
    const after  = result.slice(range.end);

    result = before + recolorChunk(chunk, color) + after;
  }

  return result;
}

/* =========================================================
   VIEW RENDERING
   ========================================================= */

/** Map view names to their SVG template globals */
const SVG_TEMPLATES = {
  front: () => typeof JACKET_SVG_FRONT !== 'undefined' ? JACKET_SVG_FRONT : '',
  back:  () => typeof JACKET_SVG_BACK  !== 'undefined' ? JACKET_SVG_BACK  : '',
  right: () => typeof JACKET_SVG_RIGHT !== 'undefined' ? JACKET_SVG_RIGHT : '',
  left:  () => typeof JACKET_SVG_LEFT  !== 'undefined' ? JACKET_SVG_LEFT  : '',
};

/**
 * renderView – return a coloured SVG string for the requested view.
 * @param {'front'|'back'|'right'|'left'} view
 * @returns {string}
 */
function renderView(view) {
  const templateFn = SVG_TEMPLATES[view];
  if (!templateFn) {
    console.warn(`[customizer] Unknown view: "${view}"`);
    return '';
  }
  const svgTemplate = templateFn();
  return applyColors(svgTemplate, customizerState.colors);
}

/**
 * updatePreviews – inject coloured SVGs into all 4 preview containers.
 * Containers are identified by id: #preview-front, #preview-back,
 * #preview-right, #preview-left.
 */
function updatePreviews() {
  const views = ['front', 'back', 'right', 'left'];
  views.forEach(view => {
    const el = document.getElementById(`preview-${view}`);
    if (el) {
      el.innerHTML = renderView(view);
    }
  });
}

/* =========================================================
   STEP NAVIGATION
   ========================================================= */

/**
 * goToStep – switch to a given step panel.
 * Step panels are expected to have ids: #step-panel-1 … #step-panel-5
 * and the step nav buttons: .step-btn[data-step]
 * @param {number} step  1-based step index
 */
function goToStep(step) {
  if (step < 1 || step > TOTAL_STEPS) return;

  // Hide all panels
  for (let i = 1; i <= TOTAL_STEPS; i++) {
    const panel = document.getElementById(`step-panel-${i}`);
    if (panel) panel.classList.add('hidden');
  }

  // Show target panel
  const target = document.getElementById(`step-panel-${step}`);
  if (target) target.classList.remove('hidden');

  currentStep = step;

  // Update nav button active state
  document.querySelectorAll('.step-btn[data-step]').forEach(btn => {
    const btnStep = parseInt(btn.dataset.step, 10);
    btn.classList.toggle('active', btnStep === step);
    btn.classList.toggle('completed', btnStep < step);
  });

  // Scroll to top of customizer
  const customizerEl = document.getElementById('jacket-customizer');
  if (customizerEl) customizerEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/** Go to the next step (if not already at last). */
function nextStep() {
  if (currentStep < TOTAL_STEPS) goToStep(currentStep + 1);
}

/** Go to the previous step (if not already at first). */
function prevStep() {
  if (currentStep > 1) goToStep(currentStep - 1);
}

/* =========================================================
   API HELPERS
   ========================================================= */

/**
 * postJSON – thin wrapper around fetch for JSON POST requests.
 * @param {string} url
 * @param {Object} body
 * @returns {Promise<Object>}
 */
async function postJSON(url, body) {
  const resp = await fetch(url, {
    method:  'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken':  getCsrfToken(),
    },
    body: JSON.stringify(body),
  });

  if (!resp.ok) {
    const text = await resp.text();
    throw new Error(`HTTP ${resp.status}: ${text}`);
  }

  return resp.json();
}

/* =========================================================
   PRICE CALCULATION
   ========================================================= */

/**
 * calculatePrice – fetch live pricing from the backend API and
 * update the #price-display and #price-breakdown elements.
 * Automatically called (debounced) whenever state changes.
 */
async function calculatePrice() {
  const qtyInput = document.getElementById('qty-input');
  const quantity = parseInt(qtyInput ? qtyInput.value : '1', 10) || 1;

  try {
    const data = await postJSON('/customizer/api/pricing/calculate/', {
      config:   customizerState,
      quantity: quantity,
    });

    const displayEl    = document.getElementById('price-display');
    const breakdownEl  = document.getElementById('price-breakdown');

    if (displayEl && data.total != null) {
      displayEl.textContent = `${Number(data.total).toLocaleString('ar-SA')} ر.س`;
    }

    if (breakdownEl && data.breakdown) {
      breakdownEl.innerHTML = data.breakdown
        .map(line => `<div class="flex justify-between text-sm py-1">
          <span>${line.label}</span>
          <span>${Number(line.amount).toLocaleString('ar-SA')} ر.س</span>
        </div>`)
        .join('');
    }
  } catch (err) {
    console.warn('[customizer] Price calculation failed:', err.message);
  }
}

/* =========================================================
   SAVE DRAFT
   ========================================================= */

/**
 * saveDraft – persist the current configuration as a named draft via API.
 */
async function saveDraft() {
  const name = prompt('اسم التصميم؟', 'مسودتي');
  if (!name) return;

  try {
    await postJSON('/customizer/api/drafts/', {
      name:   name,
      config: customizerState,
    });
    showToast('تم حفظ التصميم بنجاح ✓', 'success');
  } catch (err) {
    console.error('[customizer] Save draft failed:', err);
    showToast('فشل حفظ التصميم', 'error');
  }
}

/* =========================================================
   ADD TO CART
   ========================================================= */

/**
 * addToCart – submit the current configuration to the cart endpoint,
 * then redirect to the cart page on success.
 */
async function addToCart() {
  const qtyInput = document.getElementById('qty-input');
  const quantity = parseInt(qtyInput ? qtyInput.value : '1', 10) || 1;

  try {
    await postJSON('/orders/cart/add-custom-jacket/', {
      config:   customizerState,
      quantity: quantity,
    });
    window.location.href = '/orders/cart/';
  } catch (err) {
    console.error('[customizer] Add to cart failed:', err);
    showToast('حدث خطأ أثناء الإضافة للسلة', 'error');
  }
}

/* =========================================================
   FILE UPLOAD HELPER
   ========================================================= */

/**
 * uploadFile – upload a File object to the backend storage endpoint.
 * @param {File}   file  Browser File object
 * @param {string} type  Upload type hint, e.g. 'front_design', 'idea'
 * @returns {Promise<{url: string}>}
 */
async function uploadFile(file, type) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('type', type);

  const resp = await fetch('/customizer/api/upload/', {
    method:  'POST',
    headers: { 'X-CSRFToken': getCsrfToken() },
    body:    formData,
  });

  if (!resp.ok) throw new Error(`Upload failed: HTTP ${resp.status}`);
  return resp.json(); // expects { url: '...' }
}

/* =========================================================
   TOAST NOTIFICATIONS
   ========================================================= */

/**
 * showToast – display a brief status message.
 * Uses the #toast-container already present in base.html.
 * @param {string} message
 * @param {'success'|'error'|'info'} type
 */
function showToast(message, type = 'info') {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const bgClass = type === 'success'
    ? 'bg-green-600'
    : type === 'error'
      ? 'bg-red-600'
      : 'bg-[#5a1530]';

  const toast = document.createElement('div');
  toast.className = `px-4 py-3 rounded-lg shadow-lg text-sm font-medium text-white ${bgClass}`;
  toast.textContent = message;

  container.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}

/* =========================================================
   STATE MUTATION HELPER
   ========================================================= */

/**
 * mutateState – update a nested key in customizerState, re-render
 * previews, and trigger a debounced price recalculation.
 * @param {Function} updater  Function that mutates customizerState directly.
 */
function mutateState(updater) {
  updater(customizerState);
  updatePreviews();
  debouncedCalculatePrice();
}

/* =========================================================
   EVENT LISTENERS – COLOUR SWATCHES
   ========================================================= */

/**
 * Attach click handlers to all .color-swatch elements.
 * Expected markup:
 *   <button class="color-swatch" data-part="body" data-color="#1a1a2e"></button>
 */
function initColorSwatches() {
  document.querySelectorAll('.color-swatch[data-part][data-color]').forEach(swatch => {
    swatch.addEventListener('click', () => {
      const part  = swatch.dataset.part;   // 'body' | 'sleeves' | 'collar' | 'cuffs'
      const color = swatch.dataset.color;

      if (!(part in customizerState.colors)) {
        console.warn(`[customizer] Unknown colour part: "${part}"`);
        return;
      }

      // Visual feedback – mark active swatch in group
      const groupSwatches = document.querySelectorAll(`.color-swatch[data-part="${part}"]`);
      groupSwatches.forEach(s => s.classList.remove('ring-2', 'ring-offset-2', 'ring-[#5a1530]'));
      swatch.classList.add('ring-2', 'ring-offset-2', 'ring-[#5a1530]');

      mutateState(state => {
        state.colors[part] = color;
      });
    });
  });
}

/* =========================================================
   EVENT LISTENERS – MATERIAL BUTTONS
   ========================================================= */

/**
 * Attach click handlers to .material-btn elements.
 * Expected markup:
 *   <button class="material-btn" data-part="body" data-material="leather"></button>
 */
function initMaterialButtons() {
  document.querySelectorAll('.material-btn[data-part][data-material]').forEach(btn => {
    btn.addEventListener('click', () => {
      const part     = btn.dataset.part;      // 'body' | 'sleeves'
      const material = btn.dataset.material;  // 'cotton' | 'leather' | …

      // Visual feedback
      document.querySelectorAll(`.material-btn[data-part="${part}"]`)
        .forEach(b => b.classList.remove('active', 'ring-2', 'ring-[#5a1530]'));
      btn.classList.add('active', 'ring-2', 'ring-[#5a1530]');

      mutateState(state => {
        state.materials[part] = material;
      });
    });
  });
}

/* =========================================================
   EVENT LISTENERS – RIBBING PATTERNS
   ========================================================= */

/**
 * Attach click handlers to .ribbing-option elements.
 * Expected markup:
 *   <button class="ribbing-option" data-ribbing-id="12"></button>
 */
function initRibbingOptions() {
  document.querySelectorAll('.ribbing-option[data-ribbing-id]').forEach(opt => {
    opt.addEventListener('click', () => {
      const ribbingId = opt.dataset.ribbingId;

      document.querySelectorAll('.ribbing-option')
        .forEach(o => o.classList.remove('active', 'ring-2', 'ring-[#5a1530]'));
      opt.classList.add('active', 'ring-2', 'ring-[#5a1530]');

      mutateState(state => {
        state.ribbingId = ribbingId;
      });
    });
  });
}

/* =========================================================
   EVENT LISTENERS – ORDER TYPE
   ========================================================= */

/**
 * Radio-style buttons for switching between individual / group order.
 * Expected markup:
 *   <button class="order-type-btn" data-order-type="individual"></button>
 *   <button class="order-type-btn" data-order-type="group"></button>
 */
function initOrderTypeButtons() {
  document.querySelectorAll('.order-type-btn[data-order-type]').forEach(btn => {
    btn.addEventListener('click', () => {
      const orderType = btn.dataset.orderType;
      document.querySelectorAll('.order-type-btn')
        .forEach(b => b.classList.remove('active'));
      btn.classList.add('active');

      mutateState(state => { state.orderType = orderType; });
    });
  });
}

/* =========================================================
   EVENT LISTENERS – BACK DESIGN CONTROLS
   ========================================================= */

/**
 * Wire up the name-on-back controls: text input, font selector,
 * glitter toggle, and colour / size inputs.
 */
function initBackControls() {
  // Name text
  const nameInput = document.getElementById('back-name-input');
  if (nameInput) {
    nameInput.addEventListener('input', () => {
      mutateState(state => { state.back.name.text = nameInput.value; });
    });
  }

  // Font selector
  const fontSelect = document.getElementById('back-font-select');
  if (fontSelect) {
    fontSelect.addEventListener('change', () => {
      mutateState(state => { state.back.name.font = fontSelect.value; });
    });
  }

  // Glitter toggle
  const glitterToggle = document.getElementById('back-glitter-toggle');
  if (glitterToggle) {
    glitterToggle.addEventListener('change', () => {
      mutateState(state => { state.back.glitter = glitterToggle.checked; });
    });
  }

  // Name colour picker
  const nameColorInput = document.getElementById('back-name-color');
  if (nameColorInput) {
    nameColorInput.addEventListener('input', () => {
      mutateState(state => { state.back.name.color = nameColorInput.value; });
    });
  }

  // Name font size
  const nameSizeInput = document.getElementById('back-name-size');
  if (nameSizeInput) {
    nameSizeInput.addEventListener('input', () => {
      const size = parseInt(nameSizeInput.value, 10);
      if (!isNaN(size)) {
        mutateState(state => { state.back.name.size = size; });
      }
    });
  }
}

/* =========================================================
   EVENT LISTENERS – SIZE SELECTOR
   ========================================================= */

function initSizeSelector() {
  document.querySelectorAll('.size-btn[data-size]').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.size-btn')
        .forEach(b => b.classList.remove('active', 'ring-2'));
      btn.classList.add('active', 'ring-2');

      mutateState(state => { state.finishing.size = btn.dataset.size; });
    });
  });
}

/* =========================================================
   EVENT LISTENERS – INNER PRINT
   ========================================================= */

function initInnerPrint() {
  const toggle = document.getElementById('inner-print-toggle');
  if (toggle) {
    toggle.addEventListener('change', () => {
      const enabled = toggle.checked;
      mutateState(state => { state.finishing.innerPrintEnabled = enabled; });

      const panel = document.getElementById('inner-print-panel');
      if (panel) panel.classList.toggle('hidden', !enabled);
    });
  }
}

/* =========================================================
   EVENT LISTENERS – FILE UPLOADS (idea files)
   ========================================================= */

function initFileUploads() {
  const ideaUpload = document.getElementById('idea-files-input');
  if (ideaUpload) {
    ideaUpload.addEventListener('change', async () => {
      for (const file of Array.from(ideaUpload.files)) {
        try {
          const result = await uploadFile(file, 'idea');
          customizerState.finishing.ideaFiles.push(result.url);
          debouncedCalculatePrice();
        } catch (err) {
          console.error('[customizer] Idea file upload error:', err);
          showToast('فشل رفع الملف', 'error');
        }
      }
    });
  }
}

/* =========================================================
   EVENT LISTENERS – NOTES
   ========================================================= */

function initNotesField() {
  const notesField = document.getElementById('notes-field');
  if (notesField) {
    notesField.addEventListener('input', () => {
      customizerState.finishing.notes = notesField.value;
      // Notes don't trigger a price recalculation (no cost impact)
    });
  }
}

/* =========================================================
   EVENT LISTENERS – NAV BUTTONS (next / prev / step jump)
   ========================================================= */

function initNavButtons() {
  document.querySelectorAll('[data-action="next-step"]').forEach(btn =>
    btn.addEventListener('click', nextStep)
  );
  document.querySelectorAll('[data-action="prev-step"]').forEach(btn =>
    btn.addEventListener('click', prevStep)
  );
  document.querySelectorAll('.step-btn[data-step]').forEach(btn => {
    btn.addEventListener('click', () => {
      const step = parseInt(btn.dataset.step, 10);
      goToStep(step);
    });
  });

  // CTA buttons
  const saveBtn = document.getElementById('save-draft-btn');
  if (saveBtn) saveBtn.addEventListener('click', saveDraft);

  const cartBtn = document.getElementById('add-to-cart-btn');
  if (cartBtn) cartBtn.addEventListener('click', addToCart);

  // Quantity input
  const qtyInput = document.getElementById('qty-input');
  if (qtyInput) {
    qtyInput.addEventListener('change', debouncedCalculatePrice);
  }
}

/* =========================================================
   INIT
   ========================================================= */

/**
 * init – entry point, called on DOMContentLoaded.
 * Renders initial previews and wires up all event listeners.
 */
function init() {
  // 1. Render initial previews with default colours
  updatePreviews();

  // 2. Attach all event handlers
  initColorSwatches();
  initMaterialButtons();
  initRibbingOptions();
  initOrderTypeButtons();
  initBackControls();
  initSizeSelector();
  initInnerPrint();
  initFileUploads();
  initNotesField();
  initNavButtons();

  // 3. Show step 1 as the active step
  goToStep(1);

  // 4. Initial price calculation
  calculatePrice();

  console.info('[customizer] Jacket customizer initialised ✓');
}

document.addEventListener('DOMContentLoaded', init);

/* =========================================================
   PUBLIC API (accessible from inline scripts / Django templates)
   ========================================================= */
window.customizerAPI = {
  getState:        () => JSON.parse(JSON.stringify(customizerState)),
  mutateState,
  renderView,
  updatePreviews,
  goToStep,
  nextStep,
  prevStep,
  calculatePrice,
  saveDraft,
  addToCart,
  uploadFile,
};
