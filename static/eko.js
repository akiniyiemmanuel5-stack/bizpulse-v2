// eko.js — BizPulse 2.0 Interactivity — By Akinyi Emmanuel

// Mobile menu toggle
function toggleMenu() {
    const menu = document.getElementById('mobileMenu');
    if (menu) menu.classList.toggle('open');
}

// Animate stat values on page load
function animateValues() {
    const values = document.querySelectorAll('.stat-value');
    values.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(10px)';
        el.style.transition = 'all 0.4s ease';
        setTimeout(() => {
            el.style.opacity = '1';
            el.style.transform = 'translateY(0)';
        }, 100);
    });
}

// Animate health bar on load
function animateHealthBar() {
    const bar = document.querySelector('.health-bar-fill');
    if (bar) {
        const target = bar.style.width;
        bar.style.width = '0%';
        setTimeout(() => {
            bar.style.width = target;
        }, 300);
    }
}

// Highlight active nav link
function setActiveNav() {
    const path = window.location.pathname;
    const links = document.querySelectorAll('.nav-link');
    links.forEach(link => {
        if (link.getAttribute('href') === path) {
            link.classList.add('active');
        }
    });
}

// Confirm before deleting
function confirmDelete(event) {
    if (!confirm('Are you sure you want to delete this? This cannot be undone.')) {
        event.preventDefault();
    }
}

// Attach delete confirmations
function attachDeleteConfirms() {
    const deleteBtns = document.querySelectorAll('.btn-del');
    deleteBtns.forEach(btn => {
        btn.addEventListener('click', confirmDelete);
    });
}

// Fade in page content
function fadeInPage() {
    const main = document.querySelector('.main-content');
    if (main) {
        main.style.opacity = '0';
        main.style.transform = 'translateY(8px)';
        main.style.transition = 'all 0.35s ease';
        setTimeout(() => {
            main.style.opacity = '1';
            main.style.transform = 'translateY(0)';
        }, 50);
    }
}

// Run everything on load
document.addEventListener('DOMContentLoaded', () => {
    fadeInPage();
    animateValues();
    animateHealthBar();
    setActiveNav();
    attachDeleteConfirms();
});