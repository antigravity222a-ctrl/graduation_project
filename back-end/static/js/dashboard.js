/**
 * YARA Senior — Staff Operations Dashboard Shell Controller
 */
(function () {
  const THEME_KEY = 'yara_dashboard_theme';
  const SIDEBAR_KEY = 'yara_dashboard_sidebar_collapsed';

  const shell = document.getElementById('db-shell');
  const html = document.documentElement;

  // 1. Light / Dark Mode
  function applyTheme(theme) {
    html.setAttribute('data-theme', theme);
    localStorage.setItem(THEME_KEY, theme);
    const sunIcon = document.getElementById('theme-icon-sun');
    const moonIcon = document.getElementById('theme-icon-moon');
    if (sunIcon && moonIcon) {
      sunIcon.style.display = theme === 'dark' ? 'block' : 'none';
      moonIcon.style.display = theme === 'dark' ? 'none' : 'block';
    }
  }

  const savedTheme = localStorage.getItem(THEME_KEY) || 'light';
  applyTheme(savedTheme);

  document.getElementById('db-theme-toggle')?.addEventListener('click', () => {
    const current = html.getAttribute('data-theme') || 'light';
    applyTheme(current === 'dark' ? 'light' : 'dark');
  });

  // 2. Sidebar Collapse & Mobile Drawer
  if (shell && localStorage.getItem(SIDEBAR_KEY) === '1' && window.innerWidth >= 1024) {
    shell.classList.add('is-collapsed');
  }

  document.getElementById('db-sidebar-collapse')?.addEventListener('click', () => {
    if (!shell) return;
    shell.classList.toggle('is-collapsed');
    localStorage.setItem(SIDEBAR_KEY, shell.classList.contains('is-collapsed') ? '1' : '0');
  });

  function openMobileDrawer() {
    shell?.classList.add('is-mobile-open');
    document.body.style.overflow = 'hidden';
  }
  function closeMobileDrawer() {
    shell?.classList.remove('is-mobile-open');
    document.body.style.overflow = '';
  }

  document.getElementById('db-mobile-menu-btn')?.addEventListener('click', openMobileDrawer);
  document.getElementById('db-mobile-close-btn')?.addEventListener('click', closeMobileDrawer);
  document.getElementById('db-backdrop')?.addEventListener('click', closeMobileDrawer);

  // 3. Dropdowns (Notifications & Profile)
  function setupDropdown(btnId, panelId, onOpen) {
    const btn = document.getElementById(btnId);
    const panel = document.getElementById(panelId);
    if (!btn || !panel) return;

    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      const willOpen = panel.hidden;
      document.querySelectorAll('.db-dropdown[data-auto-close]').forEach((el) => {
        el.hidden = true;
      });
      panel.hidden = !willOpen;
      btn.setAttribute('aria-expanded', String(willOpen));
      if (willOpen && typeof onOpen === 'function') onOpen();
    });
  }

  document.addEventListener('click', () => {
    document.querySelectorAll('.db-dropdown[data-auto-close]').forEach((el) => {
      el.hidden = true;
    });
  });

  // 4. Live Notification Center
  async function loadNotifications() {
    const list = document.getElementById('db-notif-list');
    const badge = document.getElementById('db-notif-badge');
    if (!list) return;

    list.innerHTML = '<div style="padding:1rem;"><div class="db-skeleton" style="height:14px;width:75%;margin-bottom:8px;"></div><div class="db-skeleton" style="height:14px;width:55%;"></div></div>';
    try {
      const data = await djangoFetch('/dashboard/api/notifications/', { method: 'GET' });
      if (badge) {
        badge.textContent = data.count > 99 ? '99+' : String(data.count || 0);
        badge.hidden = !data.count;
      }
      if (!data.items || data.items.length === 0) {
        list.innerHTML = '<div style="padding:1.25rem;text-align:center;font-size:0.82rem;color:var(--db-text-muted);">لا توجد تنبيهات جديدة حالياً.</div>';
        return;
      }
      list.innerHTML = '';
      data.items.forEach((item) => {
        const a = document.createElement('a');
        a.href = item.url;
        a.style.cssText = 'display:block;padding:0.75rem 1rem;border-bottom:1px solid var(--db-border);text-decoration:none;color:var(--db-text);';
        const title = document.createElement('div');
        title.style.cssText = 'font-size:0.82rem;font-weight:700;';
        title.textContent = item.title;
        const sub = document.createElement('div');
        sub.style.cssText = 'font-size:0.74rem;color:var(--db-text-muted);margin-top:0.15rem;';
        sub.textContent = item.subtitle;
        a.appendChild(title);
        a.appendChild(sub);
        list.appendChild(a);
      });
    } catch (err) {
      list.innerHTML = '<div style="padding:1rem;font-size:0.8rem;color:var(--db-danger);">تعذر تحميل التنبيهات.</div>';
    }
  }

  setupDropdown('db-notif-btn', 'db-notif-panel', loadNotifications);
  setupDropdown('db-profile-btn', 'db-profile-panel');

  // 5. Global Search
  const searchInput = document.getElementById('db-global-search');
  const searchPanel = document.getElementById('db-search-results');
  let searchTimer = null;

  if (searchInput && searchPanel) {
    searchInput.addEventListener('input', () => {
      const q = searchInput.value.trim();
      clearTimeout(searchTimer);
      if (q.length < 2) {
        searchPanel.hidden = true;
        return;
      }
      searchTimer = setTimeout(async () => {
        searchPanel.hidden = false;
        searchPanel.innerHTML = '<div style="padding:0.85rem;font-size:0.8rem;color:var(--db-text-muted);">جاري البحث...</div>';
        try {
          const data = await djangoFetch(`/dashboard/api/search/?q=${encodeURIComponent(q)}`, { method: 'GET' });
          if (!data.results || data.results.length === 0) {
            searchPanel.innerHTML = '<div style="padding:0.85rem;font-size:0.8rem;color:var(--db-text-muted);">لا توجد نتائج مطابقة.</div>';
            return;
          }
          searchPanel.innerHTML = '';
          data.results.forEach((res) => {
            const a = document.createElement('a');
            a.href = res.url;
            a.style.cssText = 'display:flex;align-items:center;justify-content:space-between;gap:0.75rem;padding:0.65rem 0.9rem;border-bottom:1px solid var(--db-border);text-decoration:none;color:var(--db-text);';
            const left = document.createElement('div');
            const title = document.createElement('div');
            title.style.cssText = 'font-size:0.82rem;font-weight:700;';
            title.textContent = res.title;
            const sub = document.createElement('div');
            sub.style.cssText = 'font-size:0.72rem;color:var(--db-text-muted);';
            sub.textContent = res.subtitle;
            left.appendChild(title);
            left.appendChild(sub);
            const badge = document.createElement('span');
            badge.className = 'db-badge db-badge-primary';
            badge.textContent = res.type_label;
            a.appendChild(left);
            a.appendChild(badge);
            searchPanel.appendChild(a);
          });
        } catch (err) {
          searchPanel.innerHTML = '<div style="padding:0.85rem;font-size:0.8rem;color:var(--db-danger);">حدث خطأ أثناء البحث.</div>';
        }
      }, 250);
    });

    searchInput.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        searchPanel.hidden = true;
        searchInput.blur();
      }
    });
  }
})();
