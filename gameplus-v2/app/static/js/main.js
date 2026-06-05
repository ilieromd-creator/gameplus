// ═══════════════════════════════════════
// GAMEPLUS — main.js
// ═══════════════════════════════════════

// Toggle mobile nav
function toggleNav() {
  const nav = document.getElementById('navLinks');
  nav.classList.toggle('open');
  const toggleBtn = document.getElementById('navToggle');
  if(toggleBtn) toggleBtn.classList.toggle('open');
}

// Auto-dismiss flash messages after 5s and Handle Button Loaders
document.addEventListener('DOMContentLoaded', function () {
  
  // Button Loading State for Forms
  document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', function(e) {
      const submitBtn = form.querySelector('button[type="submit"]');
      if(submitBtn && !submitBtn.classList.contains('no-loader')) {
        submitBtn.classList.add('is-loading');
      }
    });
  });

  const flashes = document.querySelectorAll('.flash');
  flashes.forEach(function (flash) {
    setTimeout(function () {
      flash.style.transition = 'opacity .5s ease, transform .5s ease';
      flash.style.opacity = '0';
      flash.style.transform = 'translateX(110%)';
      setTimeout(function () { flash.remove(); }, 500);
    }, 5000);
  });

  // Animate stat numbers on homepage
  document.querySelectorAll('.hero-stat-value').forEach(function (el) {
    const text = el.textContent.replace('+', '').trim();
    const num = parseInt(text);
    if (!isNaN(num) && num > 0) {
      animateCount(el, num);
    }
  });

  // Active nav highlighting
  const path = window.location.pathname;
  document.querySelectorAll('.nav-link').forEach(function (link) {
    if (link.getAttribute('href') === path) {
      link.classList.add('active');
    }
  });

  // 1. Scroll Reveal (Implementare idee: Scroll Reveal)
  const revealElements = document.querySelectorAll('.card, .t-card, .game-card, .stat-card, .section h2');
  revealElements.forEach(el => el.classList.add('reveal-element'));
  
  const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('revealed');
        revealObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });

  revealElements.forEach(el => revealObserver.observe(el));

  // 4. Dark Mode Toggle (Implementare idee: Dark mode toggle)

  // 4. Dark Mode Toggle (Implementare idee: Dark mode toggle)
  const darkToggle = document.getElementById('darkModeToggle');
  if (darkToggle) {
    darkToggle.addEventListener('click', () => {
      document.body.classList.toggle('dark-ultra');
      const isUltra = document.body.classList.contains('dark-ultra');
      localStorage.setItem('theme', isUltra ? 'dark-ultra' : 'dark-soft');
      darkToggle.textContent = isUltra ? '☀️' : '🌙';
    });
    
    // Check saved theme
    // Check saved theme
    if (localStorage.getItem('theme') === 'dark-ultra') {
      document.body.classList.add('dark-ultra');
      darkToggle.textContent = '☀️';
    }
  }

  // 5. Preview Card la Hover (Implementare idee: Preview card la hover)
  const previewCard = document.createElement('div');
  previewCard.classList.add('user-preview-card');
  document.body.appendChild(previewCard);

  // Funcție pentru a afișa cardul
  const showPreview = (e, el) => {
    const username = el.getAttribute('data-username') || 'Gamer';
    const level = el.getAttribute('data-level') || '1';
    const avatar = el.getAttribute('data-avatar') || '';
    
    previewCard.innerHTML = `
      <div style="display: flex; align-items: center; gap: 12px;">
        <div style="width: 45px; height: 45px; background: var(--bg3); border-radius: 50%; display: grid; place-items: center; font-weight: bold; overflow: hidden; border: 1px solid rgba(255,255,255,0.1);">
          ${avatar ? `<img src="${avatar}" style="width: 100%; height: 100%; object-fit: cover;">` : `<span style="color:white;">${username[0].toUpperCase()}</span>`}
        </div>
        <div>
          <div style="font-weight: bold; color: white; font-size: 14px;">${username}</div>
          <div style="font-size: 11px; color: var(--cyan); font-weight: 700; text-transform: uppercase;">Nivel ${level}</div>
        </div>
      </div>
      <div style="margin-top: 10px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.05); font-size: 11px; color: var(--text2);">
        Click pentru a vedea profilul complet.
      </div>
    `;
    
    const rect = el.getBoundingClientRect();
    previewCard.style.left = rect.left + 'px';
    previewCard.style.top = (rect.bottom + window.scrollY + 10) + 'px';
    previewCard.classList.add('visible');
  };

  // Atașăm evenimentele pentru elementele cu clasa .user-preview
  document.addEventListener('mouseover', (e) => {
    const target = e.target.closest('.user-preview');
    if (target) {
      showPreview(e, target);
    }
  });

  document.addEventListener('mouseout', (e) => {
    const target = e.target.closest('.user-preview');
    if (target) {
      previewCard.classList.remove('visible');
    }
  });
});

// Count-up animation
function animateCount(el, target) {
  const suffix = el.textContent.includes('+') ? '+' : '';
  let current = 0;
  const step = Math.max(1, Math.floor(target / 40));
  const interval = setInterval(function () {
    current = Math.min(current + step, target);
    el.textContent = current + suffix;
    if (current >= target) clearInterval(interval);
  }, 30);
}

// Smooth card hover glow
document.querySelectorAll('.t-card, .game-card').forEach(function (card) {
  card.addEventListener('mousemove', function (e) {
    const rect = card.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    const cx = rect.width / 2;
    const cy = rect.height / 2;
    const dx = (x - cx) / cx;
    const dy = (y - cy) / cy;
    card.style.transform = 'translateY(-4px) rotateX(' + (-dy * 3) + 'deg) rotateY(' + (dx * 3) + 'deg)';
  });
  card.addEventListener('mouseleave', function () {
    card.style.transform = '';
  });
});
