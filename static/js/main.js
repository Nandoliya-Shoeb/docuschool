// s:\school\static\js\main.js
// School Document Automation System — Main JavaScript

const MOBILE_BREAKPOINT = 1024;

function isMobileLayout() {
    return window.innerWidth < MOBILE_BREAKPOINT;
}

function getSidebar() {
    return document.getElementById('sidebar');
}

function getAppMain() {
    return document.getElementById('appMain');
}

function getSidebarOverlay() {
    return document.getElementById('sidebarOverlay');
}

function openMobileSidebar() {
    const sidebar = getSidebar();
    const overlay = getSidebarOverlay();
    if (!sidebar) return;
    sidebar.classList.add('mobile-open');
    sidebar.classList.remove('collapsed');
    if (overlay) overlay.classList.add('is-visible');
    document.body.classList.add('sidebar-open');
}

function closeMobileSidebar() {
    const sidebar = getSidebar();
    const overlay = getSidebarOverlay();
    if (!sidebar) return;
    sidebar.classList.remove('mobile-open');
    if (overlay) overlay.classList.remove('is-visible');
    document.body.classList.remove('sidebar-open');
    if (!isMobileLayout()) {
        sidebar.classList.remove('collapsed');
    }
}

/* ── Sidebar Toggle ──────────────────────────────────────────────────────────── */
function toggleSidebar() {
    const sidebar = getSidebar();
    const appMain = getAppMain();
    if (!sidebar) return;

    if (isMobileLayout()) {
        if (sidebar.classList.contains('mobile-open')) {
            closeMobileSidebar();
        } else {
            openMobileSidebar();
        }
        return;
    }

    sidebar.classList.remove('mobile-open');
    const overlay = getSidebarOverlay();
    if (overlay) overlay.classList.remove('is-visible');
    document.body.classList.remove('sidebar-open');

    sidebar.classList.toggle('collapsed');
    if (appMain) {
        appMain.classList.toggle('sidebar-collapsed');
    }
}

function initSidebarMobile() {
    const overlay = getSidebarOverlay();
    const closeBtn = document.getElementById('sidebarClose');
    const sidebar = getSidebar();

    if (overlay) {
        overlay.addEventListener('click', closeMobileSidebar);
    }
    if (closeBtn) {
        closeBtn.addEventListener('click', closeMobileSidebar);
    }
    if (sidebar) {
        sidebar.querySelectorAll('nav a, .border-t a').forEach(function (link) {
            link.addEventListener('click', function () {
                if (isMobileLayout()) closeMobileSidebar();
            });
        });
    }

    window.addEventListener('resize', function () {
        if (!isMobileLayout()) {
            closeMobileSidebar();
            const appMain = getAppMain();
            if (appMain && getSidebar() && !getSidebar().classList.contains('collapsed')) {
                appMain.classList.remove('sidebar-collapsed');
            }
        }
    });
}

/* ── Auto-dismiss Messages ───────────────────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', function () {
    initSidebarMobile();

    const messages = document.querySelectorAll('.toast-message, #messages-container > div');
    messages.forEach(function (msg) {
        setTimeout(function () {
            msg.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            msg.style.opacity = '0';
            msg.style.transform = 'translateX(20px)';
            setTimeout(() => msg.remove(), 500);
        }, 4000);
    });
});

/* ── Loading Overlay ─────────────────────────────────────────────────────────── */
function showLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.classList.remove('hidden');
        overlay.classList.add('flex');
    }
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.classList.add('hidden');
        overlay.classList.remove('flex');
    }
}

document.addEventListener('DOMContentLoaded', function () {
    const downloadForms = document.querySelectorAll('[data-loading="true"]');
    downloadForms.forEach(form => {
        form.addEventListener('submit', function () {
            showLoading();
            setTimeout(hideLoading, 15000);
        });
    });
});

/* ── Confirm Delete ──────────────────────────────────────────────────────────── */
function confirmDelete(url, message) {
    message = message || 'શું તમે ખરેખર આ કાઢવા માંગો છો?';
    if (confirm(message)) {
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = url;
        form.style.display = 'none';

        const csrf = document.querySelector('[name=csrfmiddlewaretoken]');
        if (csrf) {
            const csrfInput = document.createElement('input');
            csrfInput.type = 'hidden';
            csrfInput.name = 'csrfmiddlewaretoken';
            csrfInput.value = csrf.value;
            form.appendChild(csrfInput);
        }
        document.body.appendChild(form);
        form.submit();
    }
}

function toggleSelectAll(sourceId, targetClass) {
    const source = document.getElementById(sourceId);
    if (!source) return;
    const checkboxes = document.querySelectorAll('.' + targetClass);
    checkboxes.forEach(cb => { cb.checked = source.checked; });
    updateColumnOrder();
}

function showToast(message, type) {
    type = type || 'info';
    const container = document.getElementById('messages-container') || createToastContainer();

    const colors = {
        success: 'bg-green-50 border-green-200 text-green-800',
        error:   'bg-red-50 border-red-200 text-red-800',
        info:    'bg-blue-50 border-blue-200 text-blue-800',
    };

    const toast = document.createElement('div');
    toast.className = `flex items-start gap-3 p-4 rounded-xl shadow-lg border animate-slideIn ${colors[type] || colors.info}`;
    toast.innerHTML = `
        <p class="font-gujarati text-sm font-medium flex-1">${message}</p>
        <button type="button" onclick="this.parentElement.remove()" class="text-slate-400 hover:text-slate-600 min-w-[44px] min-h-[44px] flex items-center justify-center">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
            </svg>
        </button>
    `;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(20px)';
        toast.style.transition = 'all 0.5s ease';
        setTimeout(() => toast.remove(), 500);
    }, 4000);
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'messages-container';
    container.className = 'toast-container fixed z-50 space-y-2';
    document.body.appendChild(container);
    return container;
}

function initDragSort(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    let dragItem = null;

    container.querySelectorAll('[draggable="true"]').forEach(item => {
        item.addEventListener('dragstart', function (e) {
            dragItem = this;
            this.classList.add('opacity-50');
            e.dataTransfer.effectAllowed = 'move';
        });

        item.addEventListener('dragend', function () {
            this.classList.remove('opacity-50');
            dragItem = null;
            updateColumnOrder();
        });

        item.addEventListener('dragover', function (e) {
            e.preventDefault();
            e.dataTransfer.dropEffect = 'move';
            if (dragItem && dragItem !== this) {
                const rect = this.getBoundingClientRect();
                const mid = rect.top + rect.height / 2;
                if (e.clientY < mid) {
                    container.insertBefore(dragItem, this);
                } else {
                    container.insertBefore(dragItem, this.nextSibling);
                }
            }
        });
    });
}

function updateColumnOrder() {
    const container = document.getElementById('columnSortContainer');
    const orderInput = document.getElementById('columnOrderInput');
    if (!container || !orderInput) return;

    const order = [];
    container.querySelectorAll('[data-field]').forEach(item => {
        const cb = item.querySelector('input[type="checkbox"]');
        if (cb && cb.checked) {
            order.push(item.dataset.field);
        }
    });
    orderInput.value = JSON.stringify(order);
}

document.addEventListener('DOMContentLoaded', function () {
    const container = document.getElementById('columnSortContainer');
    if (!container) return;
    container.addEventListener('change', function (e) {
        if (e.target && e.target.type === 'checkbox') {
            updateColumnOrder();
        }
    });
});
