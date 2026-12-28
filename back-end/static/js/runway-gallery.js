
(() => {
  'use strict';
  const RUNWAY_IMG_BASE = window.RUNWAY_STATIC_BASE || '/static/images/runway/';

  const BASE = 'https://reel-ref-try-the-look.vercel.app/assets/';
  const SECTION_ID = 'template--28035983671601__the_runway_wdM8BG';

  const CATALOG = {
    source: 'https://nike-makknzjs.myshopify.com/pages/runway',
    looks: [
      {
        name: "The City Edit",
        description: "A charcoal knit and easy denim.",
        image: (RUNWAY_IMG_BASE + 'look-01.webp'),
        products: ["tatum-5-orbit-copy", "tshirt", "sweatshirt"]
      },
      {
        name: "Gallery Opening",
        description: "A clean white tee and relaxed denim.",
        image: (RUNWAY_IMG_BASE + 'look-02.webp'),
        products: ["tatum-5-orbit", "hoodie-black", "tshirt"]
      },
      {
        name: "Gallery Opening",
        description: "Olive knitwear. A grounded palette.",
        image: (RUNWAY_IMG_BASE + 'look-03.webp'),
        products: ["sweatshirt-plus", "tatum-5-orbit", "tshirt"]
      },
      {
        name: "Studio Day",
        description: "Black, white and laid-back denim.",
        image: (RUNWAY_IMG_BASE + 'look-04.webp'),
        products: ["hoodie-black", "tatum-5-orbit-copy", "tshirt"]
      },
      {
        name: "Studio Day",
        description: "Burgundy layers. A tailored perspective.",
        image: (RUNWAY_IMG_BASE + 'look-05.webp'),
        products: ["sweatshirt", "tatum-5-orbit", "tshirt"]
      },
      {
        name: "Studio Day",
        description: "A grey crew and your favourite denim.",
        image: (RUNWAY_IMG_BASE + 'look-06.webp'),
        products: ["hoodie", "air-jordan-12-retro-copy", "tshirt"]
      },
      {
        name: "Campus Varsity",
        description: "Varsity silhouette with crisp cargo.",
        image: (RUNWAY_IMG_BASE + 'look-07.webp'),
        products: ["tatum-5-orbit", "sweatshirt-plus", "tshirt"]
      },
      {
        name: "Senior Edit",
        description: "Black and navy varsity styling.",
        image: (RUNWAY_IMG_BASE + 'look-08.webp'),
        products: ["hoodie-black", "air-jordan-12-retro-copy", "sweatshirt"]
      },
      {
        name: "Greenway",
        description: "Deep green varsity with white cargo.",
        image: (RUNWAY_IMG_BASE + 'look-09.webp'),
        products: ["sweatshirt-plus", "hoodie", "tatum-5-orbit-copy"]
      },
      {
        name: "Midnight Varsity",
        description: "Sleek black and navy streetwear.",
        image: (RUNWAY_IMG_BASE + 'look-10.webp'),
        products: ["air-jordan-12-retro-copy", "hoodie-black", "tshirt"]
      },
      {
        name: "Rehab Edit",
        description: "Black and burgundy varsity with black cargo.",
        image: (RUNWAY_IMG_BASE + 'look-11.webp'),
        products: ["tatum-5-orbit-copy", "hoodie-black", "tshirt"]
      },
      {
        name: "Stargirl Edit",
        description: "Black and grey leather-sleeve varsity.",
        image: (RUNWAY_IMG_BASE + 'look-12.webp'),
        products: ["tatum-5-orbit", "hoodie-black", "sweatshirt"]
      },
      {
        name: "Fatima Edit",
        description: "All-black varsity with camera and owl patches.",
        image: (RUNWAY_IMG_BASE + 'look-13.webp'),
        products: ["hoodie", "tshirt", "air-jordan-12-retro-copy"]
      },
      {
        name: "Khadija Edit",
        description: "Black and grey varsity with pink bow and deer.",
        image: (RUNWAY_IMG_BASE + 'look-14.webp'),
        products: ["sweatshirt-plus", "hoodie", "tatum-5-orbit"]
      },
      {
        name: "YA Varsity",
        description: "Black and grey varsity with YA 09 patches.",
        image: (RUNWAY_IMG_BASE + 'look-15.webp'),
        products: ["sweatshirt", "tatum-5-orbit-copy", "tshirt"]
      },
      {
        name: "Studio Varsity",
        description: "Black varsity with black cargo and sneakers.",
        image: (RUNWAY_IMG_BASE + 'look-16.webp'),
        products: ["hoodie-black", "air-jordan-12-retro-copy", "sweatshirt-plus"]
      }
    ],
    items: [
      {
        id: 'tatum-5-orbit-copy',
        name: 'Air Jordan 12 Retro',
        type: 'From the original lookbook',
        vendor: 'Nikey | Password: 1',
        price: 149.0,
        image: (RUNWAY_IMG_BASE + 'item-tatum-5-orbit-copy.webp'),
        w: 400, h: 438, mw: 160, mh: 175,
        legend: 'Shoe size',
        sizes: ['40', '41', '42', '43', '44', '45', '46'],
        variants: [
          { id: 57015167025457, a: true, o: ['40'] },
          { id: 57015167058225, a: true, o: ['41'] },
          { id: 57015167090993, a: true, o: ['42'] },
          { id: 57015167123761, a: true, o: ['43'] },
          { id: 57015167156529, a: true, o: ['44'] },
          { id: 57015167189297, a: true, o: ['45'] },
          { id: 57015167222065, a: true, o: ['46'] }
        ],
        url: 'https://nike-makknzjs.myshopify.com/products/tatum-5-orbit-copy'
      },
      {
        id: 'tshirt',
        name: 'Tshirt',
        type: 'From the original lookbook',
        vendor: 'Nike',
        price: 199.0,
        image: (RUNWAY_IMG_BASE + 'item-tshirt.webp'),
        w: 400, h: 413, mw: 160, mh: 165,
        legend: 'Size',
        sizes: ['S', 'L', 'M', 'XL'],
        variants: [
          { id: 56835911582001, a: true, o: ['S'] },
          { id: 56835911614769, a: true, o: ['L'] },
          { id: 56835911647537, a: true, o: ['M'] },
          { id: 56835911680305, a: true, o: ['XL'] }
        ],
        url: 'https://nike-makknzjs.myshopify.com/products/tshirt'
      },
      {
        id: 'sweatshirt',
        name: 'Sweatshirt',
        type: 'From the original lookbook',
        vendor: 'Nike',
        price: 199.0,
        image: (RUNWAY_IMG_BASE + 'item-sweatshirt.webp'),
        w: 400, h: 416, mw: 160, mh: 166,
        legend: 'Size',
        sizes: ['S', 'L', 'M', 'XL'],
        variants: [
          { id: 56835806396721, a: true, o: ['S'] },
          { id: 56835806429489, a: true, o: ['L'] },
          { id: 56835806462257, a: true, o: ['M'] },
          { id: 56835806495025, a: true, o: ['XL'] }
        ],
        url: 'https://nike-makknzjs.myshopify.com/products/sweatshirt'
      },
      {
        id: 'tatum-5-orbit',
        name: 'Tatum 5 Orbit',
        type: 'From the original lookbook',
        vendor: 'Nikey | Password: 1',
        price: 149.0,
        image: (RUNWAY_IMG_BASE + 'item-tatum-5-orbit.webp'),
        w: 400, h: 467, mw: 160, mh: 187,
        legend: 'Shoe size',
        sizes: ['40', '41', '42', '43', '44', '45', '46'],
        variants: [
          { id: 57015166730545, a: true, o: ['40'] },
          { id: 57015166763313, a: true, o: ['41'] },
          { id: 57015166796081, a: true, o: ['42'] },
          { id: 57015166828849, a: true, o: ['43'] },
          { id: 57015166861617, a: true, o: ['44'] },
          { id: 57015166894385, a: true, o: ['45'] },
          { id: 57015166927153, a: true, o: ['46'] }
        ],
        url: 'https://nike-makknzjs.myshopify.com/products/tatum-5-orbit'
      },
      {
        id: 'hoodie-black',
        name: 'Hoodie Black',
        type: 'From the original lookbook',
        vendor: 'Nike',
        price: 199.0,
        image: (RUNWAY_IMG_BASE + 'item-hoodie-black.webp'),
        w: 400, h: 600, mw: 160, mh: 240,
        legend: 'Size',
        sizes: ['S', 'L', 'M', 'XL'],
        variants: [
          { id: 56836251681073, a: true, o: ['S'] },
          { id: 56836251713841, a: true, o: ['L'] },
          { id: 56836251746609, a: true, o: ['M'] },
          { id: 56836251779377, a: true, o: ['XL'] }
        ],
        url: 'https://nike-makknzjs.myshopify.com/products/hoodie-black'
      },
      {
        id: 'sweatshirt-plus',
        name: 'Sweatshirt Plus',
        type: 'From the original lookbook',
        vendor: 'Nike',
        price: 199.0,
        image: (RUNWAY_IMG_BASE + 'item-sweatshirt-plus.webp'),
        w: 400, h: 600, mw: 160, mh: 240,
        legend: 'Size',
        sizes: ['S', 'L', 'M', 'XL'],
        variants: [
          { id: 56836143743281, a: true, o: ['S'] },
          { id: 56836143776049, a: true, o: ['L'] },
          { id: 56836143808817, a: true, o: ['M'] },
          { id: 56836143841585, a: true, o: ['XL'] }
        ],
        url: 'https://nike-makknzjs.myshopify.com/products/sweatshirt-plus'
      },
      {
        id: 'hoodie',
        name: 'Hoodie',
        type: 'From the original lookbook',
        vendor: 'Nike',
        price: 199.0,
        image: (RUNWAY_IMG_BASE + 'item-hoodie.webp'),
        w: 400, h: 600, mw: 160, mh: 240,
        legend: 'Size',
        sizes: ['S', 'L', 'M', 'XL'],
        variants: [
          { id: 56836002185521, a: true, o: ['S'] },
          { id: 56836002218289, a: true, o: ['L'] },
          { id: 56836002251057, a: true, o: ['M'] },
          { id: 56836002283825, a: true, o: ['XL'] }
        ],
        url: 'https://nike-makknzjs.myshopify.com/products/hoodie'
      },
      {
        id: 'air-jordan-12-retro-copy',
        name: 'Luka 5',
        type: 'From the original lookbook',
        vendor: 'Nikey | Password: 1',
        price: 149.0,
        image: (RUNWAY_IMG_BASE + 'item-air-jordan-12-retro-copy.webp'),
        w: 400, h: 600, mw: 160, mh: 240,
        legend: 'Shoe size',
        sizes: ['40', '41', '42', '43', '44', '45', '46'],
        variants: [
          { id: 57015176364337, a: true, o: ['40'] },
          { id: 57015176397105, a: true, o: ['41'] },
          { id: 57015176429873, a: true, o: ['42'] },
          { id: 57015176462641, a: true, o: ['43'] },
          { id: 57015176495409, a: true, o: ['44'] },
          { id: 57015176528177, a: true, o: ['45'] },
          { id: 57015176560945, a: true, o: ['46'] }
        ],
        url: 'https://nike-makknzjs.myshopify.com/products/air-jordan-12-retro-copy'
      }
    ]
  };

  const LOOKS_META = [
    {
      key: 'bndthK',
      name: "The City Edit",
      m640: (RUNWAY_IMG_BASE + 'look-01.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-01.webp'),
      pieces: [
        { id: 'tatum-5-orbit-copy', x: 50, y: 28, tag: '' },
        { id: 'tshirt', x: 48, y: 58, tag: '' },
        { id: 'sweatshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'XckgG6',
      name: "Gallery Opening",
      m640: (RUNWAY_IMG_BASE + 'look-02.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-02.webp'),
      pieces: [
        { id: 'tatum-5-orbit', x: 50, y: 28, tag: '' },
        { id: 'hoodie-black', x: 48, y: 58, tag: 'New' },
        { id: 'tshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'rLfAhC',
      name: "Gallery Opening",
      m640: (RUNWAY_IMG_BASE + 'look-03.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-03.webp'),
      pieces: [
        { id: 'sweatshirt-plus', x: 50, y: 28, tag: '' },
        { id: 'tatum-5-orbit', x: 48, y: 58, tag: 'New' },
        { id: 'tshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'FKg67q',
      name: "Studio Day",
      m640: (RUNWAY_IMG_BASE + 'look-04.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-04.webp'),
      pieces: [
        { id: 'hoodie-black', x: 50, y: 28, tag: '' },
        { id: 'tatum-5-orbit-copy', x: 48, y: 58, tag: '' },
        { id: 'tshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: '8KREEE',
      name: "Studio Day",
      m640: (RUNWAY_IMG_BASE + 'look-05.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-05.webp'),
      pieces: [
        { id: 'sweatshirt', x: 50, y: 28, tag: '' },
        { id: 'tatum-5-orbit', x: 48, y: 58, tag: '' },
        { id: 'tshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'N3bfm9',
      name: "Studio Day",
      m640: (RUNWAY_IMG_BASE + 'look-06.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-06.webp'),
      pieces: [
        { id: 'hoodie', x: 50, y: 28, tag: '' },
        { id: 'air-jordan-12-retro-copy', x: 48, y: 58, tag: '' },
        { id: 'tshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'L7pQ2m',
      name: "Campus Varsity",
      m640: (RUNWAY_IMG_BASE + 'look-07.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-07.webp'),
      pieces: [
        { id: 'tatum-5-orbit', x: 50, y: 28, tag: 'New' },
        { id: 'sweatshirt-plus', x: 48, y: 58, tag: '' },
        { id: 'tshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'L8vK4n',
      name: "Senior Edit",
      m640: (RUNWAY_IMG_BASE + 'look-08.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-08.webp'),
      pieces: [
        { id: 'hoodie-black', x: 50, y: 28, tag: '' },
        { id: 'air-jordan-12-retro-copy', x: 48, y: 58, tag: '' },
        { id: 'sweatshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'L9xR5w',
      name: "Greenway",
      m640: (RUNWAY_IMG_BASE + 'look-09.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-09.webp'),
      pieces: [
        { id: 'sweatshirt-plus', x: 50, y: 28, tag: '' },
        { id: 'hoodie', x: 48, y: 58, tag: '' },
        { id: 'tatum-5-orbit-copy', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'L10zT8',
      name: "Midnight Varsity",
      m640: (RUNWAY_IMG_BASE + 'look-10.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-10.webp'),
      pieces: [
        { id: 'air-jordan-12-retro-copy', x: 50, y: 28, tag: 'New' },
        { id: 'hoodie-black', x: 48, y: 58, tag: '' },
        { id: 'tshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'L11aB1',
      name: "Rehab Edit",
      m640: (RUNWAY_IMG_BASE + 'look-11.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-11.webp'),
      pieces: [
        { id: 'tatum-5-orbit-copy', x: 50, y: 28, tag: 'New' },
        { id: 'hoodie-black', x: 48, y: 58, tag: '' },
        { id: 'tshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'L12cD2',
      name: "Stargirl Edit",
      m640: (RUNWAY_IMG_BASE + 'look-12.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-12.webp'),
      pieces: [
        { id: 'tatum-5-orbit', x: 50, y: 28, tag: '' },
        { id: 'hoodie-black', x: 48, y: 58, tag: 'New' },
        { id: 'sweatshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'L13eF3',
      name: "Fatima Edit",
      m640: (RUNWAY_IMG_BASE + 'look-13.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-13.webp'),
      pieces: [
        { id: 'hoodie', x: 50, y: 28, tag: '' },
        { id: 'tshirt', x: 48, y: 58, tag: '' },
        { id: 'air-jordan-12-retro-copy', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'L14gH4',
      name: "Khadija Edit",
      m640: (RUNWAY_IMG_BASE + 'look-14.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-14.webp'),
      pieces: [
        { id: 'sweatshirt-plus', x: 50, y: 28, tag: 'New' },
        { id: 'hoodie', x: 48, y: 58, tag: '' },
        { id: 'tatum-5-orbit', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'L15iJ5',
      name: "YA Varsity",
      m640: (RUNWAY_IMG_BASE + 'look-15.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-15.webp'),
      pieces: [
        { id: 'sweatshirt', x: 50, y: 28, tag: '' },
        { id: 'tatum-5-orbit-copy', x: 48, y: 58, tag: '' },
        { id: 'tshirt', x: 45, y: 88, tag: '' }
      ]
    },
    {
      key: 'L16kL6',
      name: "Studio Varsity",
      m640: (RUNWAY_IMG_BASE + 'look-16.webp'),
      m1080: (RUNWAY_IMG_BASE + 'look-16.webp'),
      pieces: [
        { id: 'hoodie-black', x: 50, y: 28, tag: '' },
        { id: 'air-jordan-12-retro-copy', x: 48, y: 58, tag: '' },
        { id: 'sweatshirt-plus', x: 45, y: 88, tag: '' }
      ]
    }
  ];

  const ITEM_MAP = new Map(CATALOG.items.map(it => [it.id, it]));
  const fmtMoney = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });

  function esc(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  /* ---- Bag Store ---- */
  const BAG_KEY = 'runway-styling-bag-v3';
  let catalogCache = null;
  let variantIndex = null;
  let toastTimer = 0;

  function validateCatalog() {
    if (catalogCache) return catalogCache;
    if (!CATALOG || !Array.isArray(CATALOG.items)) {
      throw new Error('The product list could not load.');
    }
    const vMap = new Map();
    for (const item of CATALOG.items) {
      if (typeof item.id !== 'string' || typeof item.name !== 'string' || !Number.isFinite(item.price) || item.price < 0 || !Array.isArray(item.variants)) {
        throw new Error('The product list is unavailable.');
      }
      for (const v of item.variants) {
        if (!Number.isSafeInteger(v.id) || typeof v.a !== 'boolean' || !Array.isArray(v.o) || !v.o.every(s => typeof s === 'string')) {
          throw new Error('The product list is unavailable.');
        }
        vMap.set(v.id, { item, variant: v });
      }
    }
    catalogCache = CATALOG;
    variantIndex = vMap;
    return catalogCache;
  }

  function loadBag() {
    try {
      const raw = localStorage.getItem(BAG_KEY);
      if (!raw) return [];
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) return [];
      const out = [];
      for (const entry of parsed) {
        if (entry && Number.isSafeInteger(entry.id) && Number.isSafeInteger(entry.quantity) && entry.quantity >= 1 && entry.quantity <= 20) {
          out.push({ id: entry.id, quantity: entry.quantity });
          if (out.length >= 50) break;
        }
      }
      return out;
    } catch {
      return [];
    }
  }

  function saveBag(entries) {
    try {
      localStorage.setItem(BAG_KEY, JSON.stringify(entries.slice(0, 50)));
    } catch {}
  }

  function showToast(msg) {
    const el = document.getElementById('bag-status');
    if (!el) return;
    clearTimeout(toastTimer);
    el.textContent = msg;
    el.classList.add('is-on');
    toastTimer = setTimeout(() => {
      el.classList.remove('is-on');
    }, 2500);
  }

  function updateBagCounts(entries) {
    const total = entries.reduce((sum, e) => sum + e.quantity, 0);
    document.querySelectorAll('[data-cart-count]').forEach(el => {
      el.textContent = String(total);
    });
  }

  function renderBag() {
    validateCatalog();
    const entries = loadBag();
    updateBagCounts(entries);

    const listEl = document.getElementById('bag-items');
    const totalEl = document.getElementById('bag-total');
    const exportBtn = document.getElementById('export-bag');
    if (!listEl || !totalEl || !exportBtn) return;

    listEl.innerHTML = '';
    if (entries.length === 0) {
      const empty = document.createElement('p');
      empty.className = 'bag-note';
      empty.textContent = 'Your styling bag is empty. Choose a size beside a piece to save it.';
      listEl.appendChild(empty);
      totalEl.textContent = '';
      exportBtn.disabled = true;
      return;
    }

    let subtotal = 0;
    for (const entry of entries) {
      const found = variantIndex.get(entry.id);
      if (!found) continue;
      const { item, variant } = found;
      const parsedUrl = new URL(item.url);
      if (parsedUrl.hostname !== 'nike-makknzjs.myshopify.com') {
        throw new Error('Invalid product host.');
      }

      subtotal += item.price * entry.quantity;

      const row = document.createElement('div');
      row.className = 'bag-row';

      const img = document.createElement('img');
      img.src = item.image;
      img.alt = item.name;
      img.width = 60;
      img.height = 80;

      const info = document.createElement('div');
      const h3 = document.createElement('h3');
      h3.textContent = item.name;
      const meta = document.createElement('p');
      meta.textContent = `Size ${variant.o[0]} \u00B7 Quantity ${entry.quantity} \u00B7 ${fmtMoney.format(item.price)}`;
      const link = document.createElement('a');
      link.href = parsedUrl.href;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = 'View original piece \u2197';

      info.append(h3, meta, link);

      const rm = document.createElement('button');
      rm.type = 'button';
      rm.className = 'bag-remove';
      rm.setAttribute('aria-label', `Remove ${item.name}`);
      rm.innerHTML = '&times;';
      rm.addEventListener('click', () => {
        const next = loadBag().filter(e => e.id !== entry.id);
        saveBag(next);
        renderBag();
      });

      row.append(img, info, rm);
      listEl.appendChild(row);
    }

    totalEl.textContent = `Reference subtotal ${fmtMoney.format(subtotal)}`;
    exportBtn.disabled = false;
  }

  function addToBag(items) {
    validateCatalog();
    const current = loadBag();
    for (const req of items) {
      const id = Number(req.id);
      const qty = Number(req.quantity || 1);
      const found = variantIndex.get(id);
      if (!found || !found.variant.a) {
        throw new Error('Please choose an available size.');
      }
      const existing = current.find(e => e.id === id);
      if (existing) {
        existing.quantity = Math.min(20, existing.quantity + qty);
      } else if (current.length < 50) {
        current.push({ id, quantity: Math.min(20, Math.max(1, qty)) });
      }
    }
    saveBag(current);
    renderBag();
    showToast(items.length === 1 ? 'Piece saved to your styling bag' : 'Look saved to your styling bag');
  }

  function initBagUI() {
    const dialog = document.getElementById('bag-dialog');
    const openBtn = document.getElementById('open-bag');
    const closeBtn = document.getElementById('close-bag');
    const exportBtn = document.getElementById('export-bag');

    renderBag();

    openBtn?.addEventListener('click', () => {
      renderBag();
      dialog?.showModal();
    });

    closeBtn?.addEventListener('click', () => {
      dialog?.close();
    });

    dialog?.addEventListener('click', (e) => {
      const r = dialog.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) {
        dialog.close();
      }
    });

    exportBtn?.addEventListener('click', () => {
      validateCatalog();
      const entries = loadBag();
      if (!entries.length) return;
      const parts = [
        'RUNWAY \u2014 STYLING SHORTLIST',
        'Reference prices; no order or payment has been placed.',
        ''
      ];
      for (const entry of entries) {
        const found = variantIndex.get(entry.id);
        if (!found) continue;
        parts.push(`${found.item.name} \u00B7 Size ${found.variant.o[0]} \u00B7 Quantity ${entry.quantity}\n${found.item.url}`);
      }
      const blob = new Blob([parts.join('\n\n')], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'runway-outfit-shortlist.txt';
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
  }

  /* ---- Markup Builder for <runway-section> ---- */
  function buildSectionHTML() {
    const bodiesHTML = LOOKS_META.map((look, i) => `
      <div class="rw__model" data-rw-model data-index="${i}" aria-hidden="true">
        <span class="rw__shadow"></span>
        <div class="rw__figure" style="--rw-ar:0.6632">
          <div class="rw__art">
            <img
              src="${look.m640}"
              srcset="${look.m640} 640w, ${look.m1080} 1080w"
              sizes="(min-width: 1800px) 540px, (min-width: 750px) 420px, 320px"
              loading="eager"
              decoding="async"
              width="1100"
              height="1956"
              draggable="false"
              data-model-image
              alt="${esc(look.name)}"
            >
            <button type="button" class="rw__hit" data-rw-go="${i}" aria-label="Look ${i + 1}: ${esc(look.name)}" tabindex="-1"></button>
          </div>
        </div>
      </div>
    `).join('');

    const heroesHTML = LOOKS_META.map((look, i) => {
      const pinsHTML = look.pieces.map((p, idx) => {
        const item = ITEM_MAP.get(p.id);
        const n = idx + 1;
        return `<button type="button" class="rw__pin" data-rw-pin="${n}" data-tip="${esc(item.name)}" style="left:${p.x}%;top:${p.y}%;--pi:${n}" aria-label="${n}: ${esc(item.name)}" tabindex="-1"><span class="rw__pin-dot">${n}</span></button>`;
      }).join('');

      return `
        <div class="rw__hero${i === 0 ? ' is-on' : ''}" data-rw-hero data-index="${i}" data-name="${esc(look.name)}" data-label="Look ${i + 1}: ${esc(look.name)}" data-probe="${look.m640}" aria-hidden="${i === 0 ? 'false' : 'true'}">
          <div class="rw__morph">
            <span class="rw__shadow"></span>
            <div class="rw__figure" style="--rw-ar:0.6632">
              <div class="rw__art">
                <img
                  src="${look.m640}"
                  srcset="${look.m640} 640w, ${look.m1080} 1080w"
                  sizes="(min-width: 1800px) 540px, (min-width: 750px) 420px, 320px"
                  loading="eager"
                  decoding="async"
                  width="1100"
                  height="1956"
                  draggable="false"
                  data-model-image
                  alt="${esc(look.name)}"
                >
                <button type="button" class="rw__zoom" data-rw-zoom aria-label="View look: ${esc(look.name)}" tabindex="${i === 0 ? '0' : '-1'}"></button>
                
              </div>
            </div>
          </div>
        </div>
      `;
    }).join('');

    const ticksHTML = LOOKS_META.map((look, i) => `
      <button type="button" class="rw__tick" data-rw-tick="${i}" aria-current="${i === 0 ? 'true' : 'false'}" aria-label="Look ${i + 1}: ${esc(look.name)}">
        <span class="rw__tick-bar"></span>
        <span class="rw__tick-label">${String(i + 1).padStart(2, '0')}<span class="rw__tick-name">&nbsp;&nbsp;${esc(look.name)}</span></span>
      </button>
    `).join('');

    const panelsHTML = LOOKS_META.map((look, i) => {
      const itemsHTML = look.pieces.map((p, idx) => {
        const n = idx + 1;
        const item = ITEM_MAP.get(p.id);
        const pickerId = `Picker-${SECTION_ID}-look_${look.key}-${n}`;
        const radioName = `Opt-${SECTION_ID}-look_${look.key}-${n}-1`;
        const pillsHTML = item.sizes.map((sz, si) => `
          <label class="rw__pill">
            <input type="radio" name="${radioName}" value="${esc(sz)}" data-rw-option="0"${si === 0 ? ' checked' : ''}>
            <span class="rw__pill-label">${esc(sz)}</span>
          </label>
        `).join('');

        return `
          <li class="rw__item" data-rw-card="${n}" style="--i:${n}" data-title="${esc(item.name)}" data-selected="${item.variants[0].id}">
            ${p.tag ? `<span class="rw__tag"><span class="rw__tag-text">${esc(p.tag)}</span></span>` : ''}
            <a class="rw__media" href="${item.url}" target="_blank" rel="noopener noreferrer" tabindex="-1" aria-hidden="true">
              <img src="${item.image}" width="${item.w}" height="${item.h}" loading="lazy" decoding="async" alt="">
              <span class="rw__num">${n}</span>
            </a>
            <div class="rw__info">
              <span class="rw__type">${esc(item.vendor)}</span>
              <a class="rw__name" href="${item.url}" target="_blank" rel="noopener noreferrer">${esc(item.name)}</a>
              <span class="rw__price"><span>${fmtMoney.format(item.price)}</span></span>
            </div>
            <button type="button" class="rw__add" data-rw-add aria-expanded="false" aria-controls="${pickerId}" aria-label="Add to bag: ${esc(item.name)}" data-added-label="Added to bag: ${esc(item.name)}">
              <svg class="rw__add-plus" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><path d="M12 4v16M4 12h16"/></svg>
              <svg class="rw__add-check" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4.5 12.5l5 5L19.5 7"/></svg>
              <svg class="rw__add-spin" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M12 3a9 9 0 1 1-9 9"/></svg>
            </button>
            <div class="rw__picker" id="${pickerId}" data-rw-picker hidden>
              <div class="rw__picker-head">
                <img class="rw__picker-thumb" src="${item.image}" width="${item.mw}" height="${item.mh}" loading="lazy" decoding="async" alt="">
                <div class="rw__picker-meta">
                  <span class="rw__picker-title">${esc(item.name)}</span>
                  <span class="rw__picker-price">${fmtMoney.format(item.price)}</span>
                </div>
                <button type="button" class="rw__picker-close" data-rw-pick-close aria-label="Close">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>
                </button>
              </div>
              <fieldset class="rw__opt">
                <legend class="rw__opt-name">${esc(item.legend)}</legend>
                <div class="rw__pills">${pillsHTML}</div>
              </fieldset>
              <button type="button" class="rw__confirm" data-rw-confirm>
                <span data-rw-confirm-label data-add="Add to bag">Add to bag</span>
                <span class="rw__sr"> &mdash; ${esc(item.name)}</span>
              </button>
              <script type="application/json" data-rw-variants>${JSON.stringify(item.variants)}<\/script>
            </div>
          </li>
        `;
      }).join('');

      return `
        <div class="rw__look-panel${i === 0 ? ' is-in' : ''}" data-rw-panel="${i}"${i === 0 ? '' : ' hidden'}>
          <div class="rw__mhead">
            <span class="rw__mhead-title">${esc(look.name)}</span>
            <span class="rw__label">3 pieces</span>
          </div>
          <ul class="rw__items" role="list">${itemsHTML}</ul>
          <div class="rw__bundle has-rule">
            <p class="rw__msg" data-rw-msg role="status" aria-live="polite"></p>
            <div class="rw__bundle-row">
              <div class="rw__bundle-copy">
                <span class="rw__bundle-title">Complete the look</span>
                <span class="rw__bundle-note">Bundle all 3 and save 10%</span>
              </div>
              <div class="rw__bundle-price">
                <s>$547.00</s>
                <strong>$492.30</strong>
              </div>
            </div>
            <button type="button" class="rw__cta" data-rw-all>
              <span class="rw__cta-add">Add full look to bag</span>
              <span class="rw__cta-m">Add full look &mdash; $492.30</span>
              <span class="rw__cta-done">Full look in your bag</span>
              <svg class="rw__cta-arrow" width="22" height="12" viewBox="0 0 26 14" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 7h24M19 1l6 6-6 6"/></svg>
              <svg class="rw__cta-spin" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 3a9 9 0 1 1-9 9"/></svg>
            </button>
          </div>
          <template data-rw-pieces-text>3 pieces</template>
        </div>
      `;
    }).join('');

    return `
      <div class="rw__sticky">
        <div class="rw__grid">
          <div class="rw__left">
            <span class="rw__sr" aria-live="polite" aria-atomic="true" data-rw-live></span>

            <div class="rw__stage" data-rw-stage tabindex="0" role="region" aria-roledescription="carousel" aria-label="Try the Look. — use arrow keys or swipe to change look">
              <div class="rw__actors" data-rw-actors>${bodiesHTML}</div>
              <div class="rw__heroes" data-rw-heroes>${heroesHTML}</div>
              <span class="rw__sweep"></span>
              <span class="rw__cursor" data-rw-cursor>
                <span class="rw__cursor-in">
                  <span class="rw__cursor-label rw__cursor-drag">Drag</span>
                  <span class="rw__cursor-label rw__cursor-view">View</span>
                </span>
              </span>
              <span class="rw__walk"><span class="rw__walk-line"></span></span>
            </div>

            <div class="rw__controls">
              <button type="button" class="rw__icon" data-rw-prev aria-label="Previous look">
                <svg width="26" height="14" viewBox="0 0 26 14" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M25 7H1M7 1L1 7l6 6"/></svg>
              </button>
              <div class="rw__ticks">${ticksHTML}</div>
              <button type="button" class="rw__icon rw__auto" data-rw-auto aria-pressed="false" aria-label="Autoplay">
                <svg class="rw__auto-play" width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z"/></svg>
                <svg class="rw__auto-pause" width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.5 4.5h3.5v15H6.5zM14 4.5h3.5v15H14z"/></svg>
              </button>
              <button type="button" class="rw__icon" data-rw-next aria-label="Next look">
                <svg width="26" height="14" viewBox="0 0 26 14" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 7h24M19 1l6 6-6 6"/></svg>
              </button>
            </div>

            <div class="rw__lb" data-rw-lb data-word="Look" role="region" aria-label="View look" aria-hidden="true">
              <div class="rw__lb-stage" data-rw-lb-stage></div>
              <div class="rw__lb-top">
                <p class="rw__lb-cap">
                  <span class="rw__lb-kicker" data-rw-lb-kicker></span>
                  <span class="rw__lb-name" data-rw-lb-name></span>
                </p>
                <button type="button" class="rw__lb-close" data-rw-zoom-close aria-label="Close">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>
                </button>
              </div>
              
            </div>
          </div>
        </div>
      </div>
    `;
  }

  /* ---- Custom Element <runway-section> ---- */
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const mod = (a, n) => ((a % n) + n) % n;

  class RunwaySection extends HTMLElement {
    connectedCallback() {
      if (this._initDone) return;
      this._initDone = true;

      this.innerHTML = buildSectionHTML();
      this.classList.add('rw--js');

      this.n = LOOKS_META.length; // 6
      this.N = this.n * Math.ceil(8 / this.n); // 12
      this.K = 95;
      this.C = 2 * Math.sqrt(this.K);
      this.reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      this.canHover = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

      this.stage = this.querySelector('[data-rw-stage]');
      this.actorsEl = this.querySelector('[data-rw-actors]');
      this.heroes = Array.from(this.querySelectorAll('[data-rw-hero]'));
      this.ticks = Array.from(this.querySelectorAll('[data-rw-tick]'));
      this.panels = Array.from(this.querySelectorAll('[data-rw-panel]'));
      this.panelEl = this.querySelector('.rw__panel');
      this.piecesEl = this.querySelector('[data-rw-pieces]');
      this.liveEl = this.querySelector('[data-rw-live]');
      this.autoBtn = this.querySelector('[data-rw-auto]');
      this.cursorEl = this.querySelector('[data-rw-cursor]');
      this.lbEl = this.querySelector('[data-rw-lb]');
      this.lbStage = this.querySelector('[data-rw-lb-stage]');
      this.lbKicker = this.querySelector('[data-rw-lb-kicker]');
      this.lbName = this.querySelector('[data-rw-lb-name]');
      this.lbClose = this.querySelector('[data-rw-zoom-close]');

      // Clone bodies up to N (minimum 8 slots on the ring)
      const origBodies = Array.from(this.actorsEl.querySelectorAll('[data-rw-model]'));
      for (let i = origBodies.length; i < this.N; i++) {
        const clone = origBodies[i % this.n].cloneNode(true);
        clone.dataset.rwClone = 'true';
        const img = clone.querySelector('img');
        if (img) img.loading = 'lazy';
        this.actorsEl.appendChild(clone);
      }

      this.bodies = Array.from(this.actorsEl.querySelectorAll('[data-rw-model]')).map((el, a) => ({
        el,
        a,
        look: a % this.n,
        hit: el.querySelector('.rw__hit'),
        w: 300,
        lastBlur: '',
        x: 0,
        g: 0,
        vel: 0,
        trip: false,
        from: 0
      }));

      // State
      this.index = 0;
      this.target = 0;
      const startOff = this.reduced ? 0 : 1.15;
      this.cur = -startOff;
      this.vel = 0;
      this.still = false;
      this.visible = true;
      this.playing = false;
      this.engaged = false;
      this.panelHover = false;
      this.zoomed = false;
      this.dragging = false;
      this.suppressClickUntil = 0;
      this.raf = 0;
      this.lastTime = 0;
      this.autoTimer = 0;
      this.lbTimer = 0;
      this.sheetHost = null;
      this.activeSheetPicker = null;
      this.activeSheetCard = null;
      this.lastWinW = window.innerWidth;
      this.latchedVH = window.innerHeight;
      this.W = 0;
      this.H = 0;
      this.unit = 200;
      this.mode = 'ring';
      this.fs = 1.08;
      this.wheelAcc = 0;
      this.wheelLockUntil = 0;

      // Initialize classic springs with entrance offset
      for (const b of this.bodies) {
        b.x = b.a + startOff;
        b.g = b.x;
      }

      // Decode tracking & feet detection
      this.initImages();
      this.detectFeetAll();

      // Custom cursor
      this.initCursor();

      // Measure & Resize
      this.measure();
      this.setIndex(0, true);
      this.renderAll();

      // Intro reveal
      if (this.reduced) {
        this.classList.add('is-revealed');
      } else {
        this._revealIO = new IntersectionObserver((entries) => {
          if (entries.some(e => e.isIntersecting)) {
            this._revealIO.disconnect();
            requestAnimationFrame(() => requestAnimationFrame(() => {
              this.classList.add('is-revealed');
            }));
          }
        }, { threshold: 0, rootMargin: '0px 0px -22% 0px' });
        this._revealIO.observe(this);
      }

      // Visibility observer for rAF & autoplay
      this._visIO = new IntersectionObserver((entries) => {
        this.visible = entries.some(e => e.isIntersecting);
        if (this.visible) {
          this.kick();
          if (this.playing) this.scheduleAuto();
        }
      }, { threshold: 0 });
      this._visIO.observe(this);

      // ResizeObserver on stage
      this._ro = new ResizeObserver(() => this.measure());
      this._ro.observe(this.stage);

      this._onResize = () => {
        clearTimeout(this._resizeTimer);
        this._resizeTimer = setTimeout(() => this.measure(), 120);
      };
      window.addEventListener('resize', this._onResize);

      this._onVisChange = () => {
        if (!document.hidden && this.visible) {
          this.kick();
          if (this.playing) this.scheduleAuto();
        }
      };
      document.addEventListener('visibilitychange', this._onVisChange);

      // Events
      this.bindEvents();

      // Autoplay
      if (this.dataset.autoplay === 'true' && !this.reduced) {
        this.play(true);
      }

      this.kick();
    }

    disconnectedCallback() {
      cancelAnimationFrame(this.raf);
      cancelAnimationFrame(this._cursorRaf);
      clearTimeout(this.autoTimer);
      clearTimeout(this.lbTimer);
      clearTimeout(this._resizeTimer);
      this._revealIO?.disconnect();
      this._visIO?.disconnect();
      this._ro?.disconnect();
      window.removeEventListener('resize', this._onResize);
      document.removeEventListener('visibilitychange', this._onVisChange);
      document.removeEventListener('keydown', this._onDocKey);
      this.closeSheet(false);
      this.sheetHost?.remove();
    }

    initImages() {
      const imgs = this.querySelectorAll('img[data-model-image]');
      imgs.forEach(img => {
        const mark = () => img.classList.add('is-decoded');
        if (img.complete && img.naturalWidth > 0) {
          if (img.decode) img.decode().then(mark, mark);
          else mark();
        } else {
          img.addEventListener('load', () => {
            if (img.decode) img.decode().then(mark, mark);
            else mark();
          }, { once: true });
        }
      });
    }

    detectFeetAll() {
      this.heroes.forEach((hero, i) => {
        const url = hero.dataset.probe;
        if (!url) return;
        const probe = new Image();
        probe.crossOrigin = 'anonymous';
        probe.onload = () => {
          try {
            const w = 48;
            const h = Math.max(1, Math.round((probe.naturalHeight / probe.naturalWidth) * w));
            const canvas = document.createElement('canvas');
            canvas.width = w;
            canvas.height = h;
            const ctx = canvas.getContext('2d');
            if (!ctx) return;
            ctx.drawImage(probe, 0, 0, w, h);
            const data = ctx.getImageData(0, 0, w, h).data;
            let lastRow = h - 1;
            let found = false;
            for (let y = h - 1; y >= 0; y--) {
              for (let x = 0; x < w; x++) {
                if (data[(y * w + x) * 4 + 3] > 40) {
                  lastRow = y;
                  found = true;
                  break;
                }
              }
              if (found) break;
            }
            const foot = found ? clamp((h - 1 - lastRow) / h, 0, 0.4) : 0;
            const val = foot.toFixed(4);
            hero.style.setProperty('--rw-foot', val);
            for (const b of this.bodies) {
              if (b.look === i) b.el.style.setProperty('--rw-foot', val);
            }
          } catch {
            // Tainted canvas silently keeps offset 0
          }
        };
        probe.src = url;
      });
    }

    measure() {
      const vw = window.innerWidth;
      const vh = window.innerHeight;
      if (vw !== this.lastWinW || Math.abs(vh - this.latchedVH) >= 160) {
        this.lastWinW = vw;
        this.latchedVH = vh;
      }

      const isMobile = vw <= 749;
      const prevMode = this.mode;
      this.mode = isMobile ? 'classic' : 'ring';

      if (!isMobile && this.activeSheetPicker) {
        this.closeSheet(false);
      }

      let frameH;
      if (isMobile) {
        const pct = clamp(Number(this.dataset.mheightVh || 109), 50, 120);
        frameH = Math.round(this.latchedVH * pct / 100);
      } else {
        let headerH = 0;
        document.querySelectorAll('.shopify-section-group-header-group, #shopify-section-header, #shopify-section-announcement-bar').forEach(el => {
          if (!el.contains(this)) {
            const r = el.getBoundingClientRect();
            if (r.height > 0) headerH += r.height;
          }
        });
        frameH = Math.max(380, Math.round(vh - headerH));
      }
      this.style.setProperty('--rw-frame-h', frameH + 'px');

      const rect = this.stage.getBoundingClientRect();
      this.W = rect.width || vw;
      this.H = rect.height || frameH;

      this.fs = this.mode === 'ring' ? 1.08 : 1;
      this.style.setProperty('--rw-fs', String(this.fs));

      let modelH;
      if (this.mode === 'ring') {
        modelH = Math.max(200, Math.round((this.H - 34 - 18) / 1.08));
        this.unit = Math.max(120, 0.3 * this.W);
      } else {
        modelH = Math.max(200, Math.round(this.H - 24 - 18));
        this.unit = Math.max(90, this.W * 0.32 * 1.6);
      }
      this.stage.style.setProperty('--rw-model-h', modelH + 'px');

      const hx = this.mode === 'ring' ? 0.5 * this.W : 0.3 * this.W;
      const hy = this.mode === 'ring' ? 34 : 22;
      this.stage.style.setProperty('--rw-hx', hx + 'px');
      this.stage.style.setProperty('--rw-hy', hy + 'px');
      this.style.setProperty('--rw-ax', ((hx / this.W) * 100).toFixed(2) + '%');

      for (const b of this.bodies) {
        b.w = b.el.offsetWidth || Math.round(modelH * 0.5625);
      }

      if (prevMode !== this.mode) {
        this.setIndex(this.index, true);
      }
      this.renderAll();
    }

    setStill(val) {
      if (this.still === val) return;
      this.still = val;
      this.classList.toggle('rw--still', val);
    }

    kick() {
      if (!this.visible || document.hidden) return;
      if (!this.raf) {
        this.lastTime = 0;
        this.raf = requestAnimationFrame((ts) => this.tick(ts));
      }
    }

    tick(ts) {
      this.raf = 0;
      if (!this.visible || document.hidden) return;

      const dt = this.lastTime ? Math.min(0.034, (ts - this.lastTime) / 1000) : 1 / 60;
      this.lastTime = ts;

      let settled = true;

      if (this.mode === 'ring') {
        if (this.reduced && !this.dragging) {
          this.cur = this.target;
          this.vel = 0;
        } else {
          const h = dt / 3;
          for (let s = 0; s < 3; s++) {
            const acc = -this.K * (this.cur - this.target) - this.C * this.vel;
            this.vel += acc * h;
            this.cur += this.vel * h;
          }
          if (Math.abs(this.cur - this.target) <= 0.0005 && Math.abs(this.vel) <= 0.0005 && !this.dragging) {
            this.cur = this.target;
            this.vel = 0;
          } else {
            settled = false;
          }
        }
      } else {
        const N = this.N;
        for (const b of this.bodies) {
          const goal = mod(b.a - this.target, N);
          if (!b._initGoal) {
            b._prevGoal = goal;
            b._initGoal = true;
          } else if (Math.abs(goal - b._prevGoal) > N / 2) {
            b.trip = true;
            b.from = b.x;
          }
          b._prevGoal = goal;

          if (this.reduced && !this.dragging) {
            b.g = goal;
            b.x = goal;
            b.vel = 0;
            b.trip = false;
            continue;
          }

          const tau = this.dragging ? 0.016 : (b.trip ? 0.1 : 0.03 + 0.04 * Math.min(goal, 4));
          b.g += (goal - b.g) * (1 - Math.exp(-dt / tau));

          const h = dt / 3;
          for (let s = 0; s < 3; s++) {
            const acc = -this.K * (b.x - b.g) - this.C * b.vel;
            b.vel += acc * h;
            b.x += b.vel * h;
          }

          if (b.trip && Math.abs(b.x - goal) < 0.02) {
            b.trip = false;
          }
          if (Math.abs(b.x - goal) > 0.0006 || Math.abs(b.vel) > 0.0006 || this.dragging) {
            settled = false;
          } else {
            b.x = goal;
            b.g = goal;
            b.vel = 0;
          }
        }
      }

      if (settled && !this.dragging) {
        this.setStill(true);
        this.renderAll();
      } else {
        this.setStill(false);
        this.renderAll();
        this.raf = requestAnimationFrame((t) => this.tick(t));
      }
    }

    put(b, x, bottom, scale, opacity, blur, z) {
      const half = (b.w * scale) / 2;
      if (x + half < -4 || x - half > this.W + 4) {
        opacity = 0;
      }
      const el = b.el;
      el.style.transform = `translate3d(${x.toFixed(2)}px, ${(-bottom).toFixed(2)}px, 0) translateX(-50%) scale(${scale.toFixed(4)})`;
      el.style.opacity = opacity.toFixed(3);
      el.style.zIndex = String(z);
      el.style.visibility = opacity < 0.01 ? 'hidden' : 'visible';
      el.style.pointerEvents = opacity < 0.5 ? 'none' : 'auto';

      const br = Math.round(blur * 10) / 10;
      const bStr = br > 0.05 ? `blur(${br}px)` : '';
      if (bStr !== b.lastBlur) {
        b.lastBlur = bStr;
        el.style.filter = bStr;
      }
    }

    renderAll() {
      const W = this.W;
      const H = this.H;
      if (!W || !H) return;

      if (this.mode === 'ring') {
        const cx = 0.5 * W;
        const R = 0.62 * W;
        const P = 1.65 * W;
        const floor = H - 34;
        const horizon = 0.36 * H;
        const step = (2 * Math.PI) / this.N;

        for (const b of this.bodies) {
          let phi = mod((b.a - this.cur) * step, 2 * Math.PI);
          if (phi > Math.PI) phi -= 2 * Math.PI;
          const z = R * (1 - Math.cos(phi));
          const persp = P / (P + z);
          const sl = Math.abs(phi) / step;
          const scale = persp * (1 + (this.fs - 1) * clamp(1 - sl, 0, 1));
          const x = cx + R * Math.sin(phi) * persp;
          const feet = horizon + (floor - horizon) * persp;
          const bottom = H - feet;
          const blur = sl <= 1 ? 1.8 * sl : Math.min(1.8 + (sl - 1) * 2, 6.5);
          let opacity = clamp((Math.cos(phi) + 0.55) / 0.3, 0, 1);
          if (this.still && sl < 0.02) opacity = 0;
          const zIdx = Math.round(scale * 1000);
          this.put(b, x, bottom, scale, opacity, blur, zIdx);
        }
      } else {
        const ax = 0.3, ay = 22, sx = 0.32, sy = 22, sr = 0.76, ex = 0.55, d = 4;
        for (const b of this.bodies) {
          const goal = mod(b.a - this.target, this.N);
          let k = b.x;
          let e = -1;

          if (b.trip) {
            const denom = Math.abs(goal - b.from) || 1;
            const u = clamp(Math.abs(b.x - b.from) / denom, 0, 1);
            if (goal > b.from) {
              if (u < 0.5) e = 2 * u * 1.4;
              else k = goal + 2 * (1 - u);
            } else {
              if (u < 0.5) k = b.from + 2 * u;
              else e = 2 * (1 - u) * 1.4;
            }
          } else if (k < 0) {
            e = Math.min(-k, 1.4);
          }

          if (e >= 0) {
            const x = W * (ax - ex * e);
            const bottom = ay - 22 * e;
            const scale = 1 + 0.14 * e;
            const opacity = Math.max(0, 1 - 1.05 * e);
            const blur = 4 * Math.min(e, 1);
            this.put(b, x, bottom, scale, opacity, blur, 1100);
          } else {
            const x = W * (ax + sx * k);
            const bottom = ay + sy * k;
            const scale = Math.pow(sr, k);
            let opacity = k <= d - 1 ? 1 - 0.13 * k : Math.max(0, 0.61 * (4 - k));
            if (this.still && Math.abs(k) < 0.02) opacity = 0;
            const blur = Math.min(0.9 * k, 3.2);
            const zIdx = 1000 - Math.round(10 * k);
            this.put(b, x, bottom, scale, opacity, blur, zIdx);
          }
        }
      }
    }

    bodyRank(b) {
      if (this.mode === 'ring') {
        let r = mod(b.a - Math.round(this.target), this.N);
        if (r > this.N / 2) r -= this.N;
        return r;
      }
      return mod(b.a - Math.round(this.target), this.N);
    }

    setIndex(i, silent = false) {
      const idx = mod(i, this.n);
      this.index = idx;
      this.kick();

      // Accessibility of queue bodies
      for (const b of this.bodies) {
        const k = this.bodyRank(b);
        const reachable = k !== 0 && (this.mode === 'ring' ? Math.abs(k) <= 2 : k <= 3);
        if (b.hit) b.hit.tabIndex = reachable ? 0 : -1;
        b.el.setAttribute('aria-hidden', reachable ? 'false' : 'true');
      }

      if (silent) {
        this.style.setProperty('--rw-progress', ((idx + 1) / this.n).toFixed(3));
        return;
      }

      if (this.zoomed) this.closePopup();
      if (this.activeSheetPicker) this.closeSheet(false);

      this.style.setProperty('--rw-progress', ((idx + 1) / this.n).toFixed(3));

      // Heroes
      this.heroes.forEach((h, hi) => {
        const on = hi === idx;
        h.classList.toggle('was', h.classList.contains('is-on') && !on);
        h.classList.toggle('is-on', on);
        h.setAttribute('aria-hidden', on ? 'false' : 'true');
        const zoomBtn = h.querySelector('[data-rw-zoom]');
        if (zoomBtn) zoomBtn.tabIndex = on ? 0 : -1;
      });

      // Light sweep
      if (!this.reduced) {
        this.stage.classList.remove('is-sweep');
        void this.stage.offsetWidth;
        this.stage.classList.add('is-sweep');
      }

      // Live announcement
      const lookName = LOOKS_META[idx].name;
      if (this.liveEl) this.liveEl.textContent = `Look ${idx + 1}: ${lookName}`;

      // Ticks
      this.ticks.forEach((t, ti) => {
        t.setAttribute('aria-current', ti === idx ? 'true' : 'false');
        t.classList.toggle('is-past', ti < idx);
      });

      // Panels
      this.panels.forEach((p, pi) => {
        p.hidden = pi !== idx;
        p.classList.remove('is-in');
      });
      const activePanel = this.panels[idx];
      if (activePanel) {
        void activePanel.offsetWidth;
        activePanel.classList.add('is-in');
        const tpl = activePanel.querySelector('template[data-rw-pieces-text]');
        if (tpl && this.piecesEl) {
          this.piecesEl.textContent = tpl.content.textContent.trim();
          this.piecesEl.classList.remove('is-swap');
          void this.piecesEl.offsetWidth;
          this.piecesEl.classList.add('is-swap');
        }
      }

      this.clearHot();
      if (this.playing) this.restartAutoBar();
    }

    moveTo(T) {
      this.target = T;
      this.setStill(false);
      this.setIndex(mod(T, this.n), false);
    }

    next() {
      this.moveTo(Math.round(this.target) + 1);
    }

    prev() {
      this.moveTo(Math.round(this.target) - 1);
    }

    go(i) {
      let d = mod(i - this.index, this.n);
      if (d > this.n / 2) d -= this.n;
      this.moveTo(Math.round(this.target) + d);
    }

    /* ---- Autoplay ---- */
    play(on) {
      this.playing = on;
      this.classList.toggle('is-playing', on);
      this.autoBtn?.classList.toggle('is-playing', on);
      this.autoBtn?.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (on) {
        this.restartAutoBar();
      } else {
        clearTimeout(this.autoTimer);
        this.ticks.forEach(t => t.classList.remove('is-run'));
      }
    }

    restartAutoBar() {
      this.ticks.forEach(t => t.classList.remove('is-run'));
      void this.offsetWidth;
      const curTick = this.ticks[this.index];
      if (curTick && this.playing) curTick.classList.add('is-run');
      this.scheduleAuto();
    }

    scheduleAuto() {
      clearTimeout(this.autoTimer);
      if (!this.playing) return;
      const ms = Number(this.dataset.speed || 5000);
      this.autoTimer = setTimeout(() => {
        if (this.playing && this.visible && !this.dragging && !document.hidden && !this.panelHover && !this.zoomed && !this.engaged) {
          this.next();
        } else if (this.playing) {
          this.restartAutoBar();
        }
      }, ms);
    }

    engage() {
      if (this.engaged) return;
      this.engaged = true;
      this.play(false);
    }

    /* ---- Custom Cursor ---- */
    initCursor() {
      if (!this.canHover) {
        this.cursorEl?.remove();
        this.cursorEl = null;
        return;
      }
      this.classList.add('rw--cursor');
      let cx = 0, cy = 0, tx = 0, ty = 0;
      let active = false;
      this._cursorRaf = 0;

      const step = () => {
        this._cursorRaf = 0;
        const f = this.reduced ? 1 : 0.18;
        cx += (tx - cx) * f;
        cy += (ty - cy) * f;
        this.cursorEl.style.transform = `translate3d(${cx.toFixed(1)}px, ${cy.toFixed(1)}px, 0)`;
        if (Math.hypot(tx - cx, ty - cy) > 0.2) {
          this._cursorRaf = requestAnimationFrame(step);
        }
      };

      this.stage.addEventListener('pointermove', (e) => {
        if (e.pointerType !== 'mouse') return;
        const r = this.stage.getBoundingClientRect();
        tx = e.clientX - r.left;
        ty = e.clientY - r.top;
        if (!active) {
          active = true;
          cx = tx;
          cy = ty;
          this.cursorEl.style.transform = `translate3d(${cx}px, ${cy}px, 0)`;
          this.cursorEl.classList.add('is-on');
        }
        const overZoom = !this.dragging && !!e.target.closest('.rw__zoom');
        const overLink = !this.dragging && !!e.target.closest('.rw__pin, .rw__hit');
        this.cursorEl.classList.toggle('is-view', overZoom && !overLink);
        this.cursorEl.classList.toggle('is-link', overLink);

        if (!this._cursorRaf) {
          this._cursorRaf = requestAnimationFrame(step);
        }
      });

      this.stage.addEventListener('pointerleave', () => {
        active = false;
        this.cursorEl.classList.remove('is-on', 'is-link', 'is-view');
      });
    }

    /* ---- Hot Linking ---- */
    clearHot() {
      this.querySelectorAll('.is-hot').forEach(el => el.classList.remove('is-hot'));
    }

    hot(n, scroll = false) {
      this.clearHot();
      const scope = this.zoomed ? this.lbEl : this.heroes[this.index];
      const pin = scope?.querySelector(`[data-rw-pin="${n}"]`);
      pin?.classList.add('is-hot');

      const panel = this.panels[this.index];
      const card = panel?.querySelector(`[data-rw-card="${n}"]`);
      if (!card) return;
      card.classList.add('is-hot');

      if (scroll) {
        const list = panel.querySelector('.rw__items');
        const behavior = this.reduced ? 'auto' : 'smooth';
        if (list && list.scrollWidth > list.clientWidth + 2) {
          const lr = list.getBoundingClientRect();
          const cr = card.getBoundingClientRect();
          list.scrollBy({ left: cr.left - lr.left - 20, behavior });
        } else if (list && list.scrollHeight > list.clientHeight + 2) {
          list.scrollTo({ top: card.offsetTop - list.offsetTop - 12, behavior });
        } else {
          const cr = card.getBoundingClientRect();
          if (cr.top < 0 || cr.bottom > window.innerHeight - 140) {
            window.scrollBy({ top: cr.top - 0.3 * window.innerHeight, behavior });
          }
        }
      }
    }

    /* ---- Lightbox ("View look" popup) ---- */
    openPopup() {
      if (this.zoomed) return;
      this.engage();
      this.clearHot();
      clearTimeout(this.lbTimer);

      const hero = this.heroes[this.index];
      if (!hero) return;
      const fig = hero.querySelector('.rw__figure');
      const a = fig.getBoundingClientRect();

      this.lbStage.innerHTML = '';
      const wrap = document.createElement('div');
      wrap.className = 'rw__lb-model';
      const morphClone = hero.querySelector('.rw__morph').cloneNode(true);
      morphClone.querySelector('.rw__zoom')?.remove();
      morphClone.querySelector('.rw__pins')?.remove();
      morphClone.querySelectorAll('.rw__pin').forEach(p => { p.tabIndex = 0; });
      const img = morphClone.querySelector('img');
      if (img) {
        img.loading = 'eager';
        img.classList.add('is-decoded');
      }
      const foot = hero.style.getPropertyValue('--rw-foot');
      if (foot) wrap.style.setProperty('--rw-foot', foot);

      wrap.appendChild(morphClone);
      this.lbStage.appendChild(wrap);

      const sr = this.lbStage.getBoundingClientRect();
      const h = Math.max(160, Math.min(sr.height, sr.width / 0.5625));
      wrap.style.setProperty('--rw-model-h', Math.round(h) + 'px');
      if (img) img.sizes = Math.round(h * 0.5625) + 'px';

      const numStr = String(this.index + 1).padStart(2, '0');
      this.lbKicker.textContent = `${this.lbEl.dataset.word || 'Look'} ${numStr}`;
      this.lbName.textContent = LOOKS_META[this.index].name;

      this.zoomed = true;
      this.classList.add('rw--zoom');
      this.lbEl.setAttribute('aria-hidden', 'false');

      if (!this.reduced && a.height > 0) {
        const b = wrap.querySelector('.rw__figure').getBoundingClientRect();
        if (b.height > 0) {
          wrap.style.transition = 'none';
          wrap.style.transformOrigin = '0 100%';
          wrap.style.transform = `translate3d(${a.left - b.left}px, ${a.bottom - b.bottom}px, 0) scale(${a.height / b.height})`;
          void wrap.offsetWidth;
          wrap.style.transition = '';
          wrap.style.transform = '';
        }
      }

      this.lbClose?.focus({ preventScroll: true });
    }

    closePopup() {
      if (!this.zoomed) return;
      const wasInside = this.lbEl.contains(document.activeElement);
      const wrap = this.lbStage.querySelector('.rw__lb-model');
      const hero = this.heroes[this.index];
      const a = hero?.querySelector('.rw__figure')?.getBoundingClientRect();
      const b = wrap?.querySelector('.rw__figure')?.getBoundingClientRect();

      if (!this.reduced && wrap && a && b && a.height > 0 && b.height > 0) {
        wrap.style.transformOrigin = '0 100%';
        wrap.style.transform = `translate3d(${a.left - b.left}px, ${a.bottom - b.bottom}px, 0) scale(${a.height / b.height})`;
      }

      this.zoomed = false;
      this.classList.remove('rw--zoom');
      this.lbEl.setAttribute('aria-hidden', 'true');
      clearTimeout(this.lbTimer);
      this.lbTimer = setTimeout(() => {
        if (!this.zoomed) this.lbStage.innerHTML = '';
      }, this.reduced ? 0 : 950);

      if (wasInside) this.stage.focus({ preventScroll: true });
    }

    /* ---- Pickers & Size Sheet ---- */
    isMobile() {
      return window.innerWidth <= 749;
    }

    ensureSheetHost() {
      if (this.sheetHost) return this.sheetHost;
      const host = document.createElement('div');
      host.className = 'rw-sheet-host';
      host.hidden = true;
      const scrim = document.createElement('button');
      scrim.type = 'button';
      scrim.className = 'rw__pick-scrim';
      scrim.setAttribute('data-rw-pick-close', '');
      scrim.tabIndex = -1;
      scrim.setAttribute('aria-hidden', 'true');
      host.appendChild(scrim);

      host.addEventListener('click', (e) => this.handleActionClick(e));
      host.addEventListener('change', (e) => {
        this.engage();
        this.handleOptionChange(e);
      });
      host.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
          e.preventDefault();
          this.closeSheet(true);
        }
      });

      document.body.appendChild(host);
      this.sheetHost = host;
      return host;
    }

    syncHostTokens(host) {
      const cs = getComputedStyle(this);
      const props = [
        '--rw-panel', '--rw-text', '--rw-muted', '--rw-line', '--rw-accent',
        '--rw-on-accent', '--rw-btn-bg', '--rw-btn-fg', '--rw-btn-radius',
        '--rw-pill-radius', '--rw-bar-r', '--rw-thumb-radius', '--rw-pt-size',
        '--rw-price', '--rw-opt', '--rw-ease', '--rw-ease-sheet', '--rw-ease-spring'
      ];
      for (const p of props) {
        host.style.setProperty(p, cs.getPropertyValue(p));
      }
      host.style.fontFamily = cs.fontFamily;
      host.style.color = cs.color;
    }

    openPicker(card) {
      const picker = card.querySelector('[data-rw-picker]');
      const addBtn = card.querySelector('[data-rw-add]');
      if (!picker || !addBtn) return;

      if (this.isMobile()) {
        if (this.activeSheetPicker && this.activeSheetPicker !== picker) {
          this.closeSheet(false);
        }
        const host = this.ensureSheetHost();
        this.syncHostTokens(host);
        picker._homeCard = card;
        picker.hidden = false;
        host.appendChild(picker);
        host.hidden = false;
        void host.offsetWidth;
        host.classList.add('is-open');
        this.classList.add('rw--picking');
        this.activeSheetPicker = picker;
        this.activeSheetCard = card;
        card.classList.add('is-picking');
        addBtn.setAttribute('aria-expanded', 'true');
        const checked = picker.querySelector('input[type="radio"]:checked');
        checked?.focus({ preventScroll: true });
      } else {
        picker.hidden = false;
        card.classList.add('is-picking');
        addBtn.setAttribute('aria-expanded', 'true');
        const checked = picker.querySelector('input[type="radio"]:checked');
        checked?.focus({ preventScroll: true });
        card.scrollIntoView({ block: 'nearest', behavior: this.reduced ? 'auto' : 'smooth' });
      }
    }

    closePicker(card, returnFocus = false) {
      if (!card) return;
      const picker = card.querySelector('[data-rw-picker]') || (this.activeSheetCard === card ? this.activeSheetPicker : null);
      const addBtn = card.querySelector('[data-rw-add]');
      if (picker && this.activeSheetPicker === picker) {
        this.closeSheet(returnFocus);
        return;
      }
      if (picker) picker.hidden = true;
      card.classList.remove('is-picking');
      if (addBtn && !card.classList.contains('is-added')) {
        addBtn.setAttribute('aria-expanded', 'false');
      }
      if (returnFocus) addBtn?.focus({ preventScroll: true });
    }

    closeSheet(returnFocus = true) {
      if (!this.activeSheetPicker) return;
      const picker = this.activeSheetPicker;
      const card = this.activeSheetCard || picker._homeCard;
      const addBtn = card?.querySelector('[data-rw-add]');

      picker.hidden = true;
      if (card) {
        card.appendChild(picker);
        card.classList.remove('is-picking');
      }
      if (addBtn && !card?.classList.contains('is-added')) {
        addBtn.setAttribute('aria-expanded', 'false');
      }
      this.activeSheetPicker = null;
      this.activeSheetCard = null;
      this.classList.remove('rw--picking');
      if (this.sheetHost) {
        this.sheetHost.classList.remove('is-open');
        this.sheetHost.hidden = true;
      }
      if (returnFocus) addBtn?.focus({ preventScroll: true });
    }

    getCardForEl(el) {
      const card = el.closest('[data-rw-card]');
      if (card) return card;
      const picker = el.closest('[data-rw-picker]');
      return picker?._homeCard || this.activeSheetCard || null;
    }

    handleOptionChange(e) {
      const radio = e.target.closest('input[data-rw-option]');
      if (!radio) return;
      const card = this.getCardForEl(radio);
      const picker = radio.closest('[data-rw-picker]');
      if (!card || !picker) return;

      const variantsJson = picker.querySelector('script[data-rw-variants]');
      if (!variantsJson) return;
      const variants = JSON.parse(variantsJson.textContent);

      const selectedVal = radio.value;
      const match = variants.find(v => v.o[0] === selectedVal);
      const confirmBtn = picker.querySelector('[data-rw-confirm]');
      const confirmLabel = picker.querySelector('[data-rw-confirm-label]');

      picker.querySelectorAll('.rw__pill').forEach(pill => {
        const inp = pill.querySelector('input');
        const v = variants.find(x => x.o[0] === inp.value);
        pill.classList.toggle('is-unavailable', !v || !v.a);
      });

      if (match && match.a) {
        card.dataset.selected = String(match.id);
        card.dataset.touched = '1';
        if (confirmBtn) confirmBtn.disabled = false;
        if (confirmLabel) confirmLabel.textContent = confirmLabel.dataset.add || 'Add to bag';
      } else {
        card.dataset.selected = '';
        if (confirmBtn) confirmBtn.disabled = true;
        if (confirmLabel) confirmLabel.textContent = this.dataset.msgSoldout || 'Sold out';
      }
    }

    markAdded(card) {
      card.classList.remove('is-loading', 'is-picking');
      card.classList.add('is-added');
      const addBtn = card.querySelector('[data-rw-add]');
      if (addBtn) {
        addBtn.setAttribute('aria-label', addBtn.dataset.addedLabel || 'Added to bag');
        addBtn.removeAttribute('aria-expanded');
      }
      this.closePicker(card, false);
      if (this.isMobile() && !this.reduced && navigator.vibrate) {
        try { navigator.vibrate(12); } catch {}
      }
      this.checkPanelComplete(card.closest('[data-rw-panel]'));
    }

    checkPanelComplete(panel) {
      if (!panel) return;
      const cards = Array.from(panel.querySelectorAll('[data-rw-card]'));
      if (cards.length >= 2 && cards.every(c => c.classList.contains('is-added'))) {
        panel.classList.add('is-complete');
        const msg = panel.querySelector('[data-rw-msg]');
        if (msg) msg.textContent = '';
      }
    }

    confirmCard(card) {
      if (!card || card.classList.contains('is-added') || card.classList.contains('is-loading')) return;
      const panel = card.closest('[data-rw-panel]');
      const msgEl = panel?.querySelector('[data-rw-msg]');
      if (msgEl) msgEl.textContent = '';

      card.dataset.touched = '1';
      const id = Number(card.dataset.selected);
      if (!id) {
        if (msgEl) msgEl.textContent = this.dataset.msgError || 'Couldn’t add to bag. Please try again.';
        return;
      }

      card.classList.add('is-loading');
      try {
        addToBag([{ id, quantity: 1 }]);
        this.markAdded(card);
      } catch (err) {
        card.classList.remove('is-loading');
        if (msgEl) msgEl.textContent = this.dataset.msgError || err.message;
      }
    }

    addFullLook(panel) {
      if (!panel || panel.classList.contains('is-complete')) return;
      const cta = panel.querySelector('[data-rw-all]');
      if (!cta || cta.classList.contains('is-loading')) return;

      const msgEl = panel.querySelector('[data-rw-msg]');
      if (msgEl) msgEl.textContent = '';

      const cards = Array.from(panel.querySelectorAll('[data-rw-card]')).filter(c => !c.classList.contains('is-added'));
      const ready = [];
      const pending = [];

      for (const c of cards) {
        const confirmBtn = c.querySelector('[data-rw-confirm]');
        if (confirmBtn && confirmBtn.disabled) continue;
        if (c.dataset.touched === '1' && c.dataset.selected) {
          ready.push(c);
        } else {
          pending.push(c);
        }
      }

      if (ready.length > 0) {
        cta.classList.add('is-loading');
        ready.forEach(c => c.classList.add('is-loading'));
        try {
          addToBag(ready.map(c => ({ id: Number(c.dataset.selected), quantity: 1 })));
          ready.forEach(c => this.markAdded(c));
        } catch (err) {
          ready.forEach(c => c.classList.remove('is-loading'));
          if (msgEl) msgEl.textContent = this.dataset.msgError || err.message;
        } finally {
          cta.classList.remove('is-loading');
        }
      }

      if (pending.length > 0) {
        if (this.isMobile()) {
          this.openPicker(pending[0]);
        } else {
          pending.forEach(c => this.openPicker(c));
        }
        pending[0].scrollIntoView({ block: 'nearest', behavior: this.reduced ? 'auto' : 'smooth' });
        if (msgEl) {
          const tpl = this.dataset.msgChoose || 'Pick a size for: [items]';
          const names = pending.map(c => c.dataset.title).join(', ');
          msgEl.textContent = tpl.replace('[items]', names);
        }
      }
    }

    /* ---- Event Delegation ---- */
    handleActionClick(e) {
      if (Date.now() < this.suppressClickUntil) return;

      const target = e.target;

      // 1. pick-close
      if (target.closest('[data-rw-pick-close]')) {
        const card = this.getCardForEl(target);
        this.closePicker(card, true);
        return;
      }

      // 2. popup close button
      if (target.closest('[data-rw-zoom-close]')) {
        this.closePopup();
        return;
      }

      // 3. click on popup backdrop or stage beside model
      if (this.zoomed && (target === this.lbEl || target === this.lbStage)) {
        this.closePopup();
        return;
      }

      // 4. zoom open
      if (target.closest('[data-rw-zoom]')) {
        this.openPopup();
        return;
      }

      // 5. next
      if (target.closest('[data-rw-next]')) {
        this.next();
        return;
      }

      // 6. prev
      if (target.closest('[data-rw-prev]')) {
        this.prev();
        return;
      }

      // 7. tick
      const tickBtn = target.closest('[data-rw-tick]');
      if (tickBtn) {
        this.go(Number(tickBtn.dataset.rwTick));
        return;
      }

      // 8. autoplay toggle
      if (target.closest('[data-rw-auto]')) {
        if (!this.playing) this.engaged = false;
        this.play(!this.playing);
        return;
      }

      // 9. pin
      const pinBtn = target.closest('[data-rw-pin]');
      if (pinBtn) {
        this.engage();
        this.hot(Number(pinBtn.dataset.rwPin), true);
        return;
      }

      // 10. queue body hit
      const goBtn = target.closest('[data-rw-go]');
      if (goBtn) {
        const bodyEl = goBtn.closest('[data-rw-model]');
        const b = this.bodies.find(x => x.el === bodyEl);
        if (b) {
          const k = this.bodyRank(b);
          if (k === 0) this.openPopup();
          else if (Math.abs(k) < 6) this.moveTo(Math.round(this.target) + k);
        }
        return;
      }

      // 11. size confirm
      if (target.closest('[data-rw-confirm]')) {
        const card = this.getCardForEl(target);
        this.confirmCard(card);
        return;
      }

      // 12. plus button
      const addBtn = target.closest('[data-rw-add]');
      if (addBtn) {
        const card = addBtn.closest('[data-rw-card]');
        if (!card || card.classList.contains('is-added') || card.classList.contains('is-loading')) return;
        if (card.classList.contains('is-picking')) {
          this.closePicker(card, false);
        } else {
          this.openPicker(card);
        }
        return;
      }

      // 13. add full look
      const allBtn = target.closest('[data-rw-all]');
      if (allBtn) {
        this.addFullLook(allBtn.closest('[data-rw-panel]'));
      }
    }

    bindEvents() {
      this.addEventListener('click', (e) => this.handleActionClick(e));

      if (this.panelEl) {
        this.panelEl.addEventListener('click', (e) => {
          if (e.target.closest('button, a, input, select, label')) {
            this.engage();
          }
        });
        this.panelEl.addEventListener('change', (e) => {
          this.engage();
          this.handleOptionChange(e);
        });
        this.panelEl.addEventListener('pointerenter', (e) => {
          if (e.pointerType === 'mouse') this.panelHover = true;
        });
        this.panelEl.addEventListener('pointerleave', (e) => {
          if (e.pointerType === 'mouse') {
            this.panelHover = false;
            if (this.playing && !this.engaged) this.restartAutoBar();
          }
        });
        this.panelEl.addEventListener('pointerover', (e) => {
          if (e.pointerType !== 'mouse') return;
          const card = e.target.closest('[data-rw-card]');
          if (card) this.hot(Number(card.dataset.rwCard), false);
        });
        this.panelEl.addEventListener('pointerout', (e) => {
          if (e.pointerType !== 'mouse') return;
          const card = e.target.closest('[data-rw-card]');
          if (card && !card.contains(e.relatedTarget)) {
            this.clearHot();
          }
        });
      }

      // Keyboard on stage & Escape anywhere
      this.stage.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowRight') {
          e.preventDefault();
          this.next();
        } else if (e.key === 'ArrowLeft') {
          e.preventDefault();
          this.prev();
        }
      });

      this._onDocKey = (e) => {
        if (e.key === 'Escape') {
          if (this.activeSheetPicker) {
            e.preventDefault();
            this.closeSheet(true);
          } else if (this.zoomed) {
            e.preventDefault();
            this.closePopup();
          }
        }
      };
      document.addEventListener('keydown', this._onDocKey);

      // Trackpad horizontal wheel
      this.stage.addEventListener('wheel', (e) => {
        if (Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
        e.preventDefault();
        if (Date.now() < this.wheelLockUntil) return;
        this.wheelAcc += e.deltaX;
        if (Math.abs(this.wheelAcc) > 45) {
          if (this.wheelAcc > 0) this.next();
          else this.prev();
          this.wheelAcc = 0;
          this.wheelLockUntil = Date.now() + 520;
        }
      }, { passive: false });

      // Pointer drag / swipe on stage
      let ptr = null;
      this.stage.addEventListener('pointerdown', (e) => {
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        if (this.zoomed) return;
        ptr = {
          id: e.pointerId,
          sx: e.clientX,
          sy: e.clientY,
          t: this.target,
          drag: false,
          samples: [{ x: e.clientX, time: performance.now() }]
        };
      });

      this.stage.addEventListener('pointermove', (e) => {
        if (!ptr || e.pointerId !== ptr.id) return;
        if (e.pointerType === 'mouse' && (e.buttons & 1) === 0) {
          finishDrag(e);
          return;
        }
        const dx = e.clientX - ptr.sx;
        const dy = e.clientY - ptr.sy;

        if (!ptr.drag) {
          if (Math.abs(dy) > 10 && Math.abs(dy) > Math.abs(dx)) {
            ptr = null;
            return;
          }
          if (Math.abs(dx) > 8 && Math.abs(dx) > 1.2 * Math.abs(dy)) {
            ptr.drag = true;
            this.dragging = true;
            this.classList.add('is-dragging');
            try { this.stage.setPointerCapture(ptr.id); } catch {}
          }
        }

        if (ptr.drag) {
          ptr.samples.push({ x: e.clientX, time: performance.now() });
          if (ptr.samples.length > 6) ptr.samples.shift();
          this.target = ptr.t - dx / this.unit;
          this.setStill(false);
          this.kick();
        }
      });

      const finishDrag = (e) => {
        if (!ptr || e.pointerId !== ptr.id) return;
        const p = ptr;
        ptr = null;
        if (!p.drag) return;

        this.dragging = false;
        this.classList.remove('is-dragging');
        this.suppressClickUntil = Date.now() + 60;

        const dx = e.clientX - p.sx;
        const first = p.samples[0];
        const last = p.samples[p.samples.length - 1];
        const dt = Math.max(1, last.time - first.time);
        const vx = (last.x - first.x) / dt;
        const sign = -1;
        const from = Math.round(p.t);

        if (this.isMobile()) {
          if (Math.abs(dx) > 30 || Math.abs(vx) > 0.3) {
            this.moveTo(from + sign * (dx > 0 ? 1 : -1));
          } else {
            this.moveTo(from);
          }
        } else {
          let i = Math.round(this.target + sign * vx * 160 / this.unit);
          if (i === from && Math.abs(vx) > 0.3) {
            i = from + sign * (vx > 0 ? 1 : -1);
          }
          i = clamp(i, from - 2, from + 2);
          this.moveTo(i);
        }
      };

      this.stage.addEventListener('pointerup', finishDrag);
      this.stage.addEventListener('pointercancel', finishDrag);
    }
  }

  customElements.define('runway-section', RunwaySection);

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initBagUI);
  } else {
    initBagUI();
  }
})();
