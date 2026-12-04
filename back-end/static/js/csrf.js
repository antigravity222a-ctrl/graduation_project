/**
 * YARA Senior - Universal CSRF & AJAX Fetch Helper
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function getCsrfToken() {
    return getCookie('csrftoken') || document.querySelector('meta[name="csrf-token"]')?.getAttribute('content') || '';
}

async function djangoFetch(url, options = {}) {
    const defaultHeaders = {
        'X-CSRFToken': getCsrfToken(),
        'X-Requested-With': 'XMLHttpRequest',
        'Content-Type': 'application/json',
        'Accept': 'application/json',
    };

    if (options.body instanceof FormData) {
        delete defaultHeaders['Content-Type'];
    }

    options.headers = {
        ...defaultHeaders,
        ...(options.headers || {})
    };

    const response = await fetch(url, options);
    if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || errorData.detail || `فشل الطلب (${response.status})`);
    }
    return response.json();
}

// إشعار بسيط بالنجاح أو التنبيه (Toast Notification)
function showToast(message, type = 'success') {
    const existing = document.getElementById('global-toast');
    if (existing) existing.remove();

    const toast = document.createElement('div');
    toast.id = 'global-toast';
    toast.className = `fixed bottom-6 left-1/2 -translate-x-1/2 z-50 flex items-center gap-3 px-6 py-3 rounded-full shadow-2xl text-sm font-semibold transition-all duration-300 ${
        type === 'success' ? 'bg-wine text-paper shadow-wine/40' : 'bg-red-600 text-white shadow-red-600/40'
    }`;
    const iconSpan = document.createElement('span');
    iconSpan.textContent = type === 'success' ? '✦' : '⚠';
    const msgSpan = document.createElement('span');
    msgSpan.textContent = String(message ?? '');
    toast.appendChild(iconSpan);
    toast.appendChild(msgSpan);
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translate(-50%, 20px)';
        setTimeout(() => toast.remove(), 400);
    }, 4000);
}

