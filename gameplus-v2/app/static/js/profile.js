// Tabs keyboard support and switching
function switchTab(tabId) {
  // update buttons
  document.querySelectorAll('.custom-tab-btn').forEach(btn => {
    btn.classList.remove('active');
    btn.setAttribute('aria-selected', 'false');
  });
  const btn = document.getElementById('tab-btn-' + tabId);
  if (btn) { btn.classList.add('active'); btn.setAttribute('aria-selected', 'true'); }

  // hide all panels
  document.querySelectorAll('[role="tabpanel"]').forEach(p => p.style.display = 'none');
  const panel = document.getElementById('tab-' + tabId);
  if (panel) panel.style.display = '';
}

// Keyboard navigation for tabs
document.addEventListener('keydown', (e) => {
  const active = document.querySelector('[role="tab"][aria-selected="true"]');
  if (!active) return;
  const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
  const idx = tabs.indexOf(active);
  if (e.key === 'ArrowRight') {
    const next = tabs[(idx + 1) % tabs.length]; next.focus(); next.click();
  } else if (e.key === 'ArrowLeft') {
    const prev = tabs[(idx - 1 + tabs.length) % tabs.length]; prev.focus(); prev.click();
  } else if (e.key === 'Home') { tabs[0].focus(); tabs[0].click(); }
  else if (e.key === 'End') { tabs[tabs.length-1].focus(); tabs[tabs.length-1].click(); }
});

// Load more matches via fragment endpoint
document.addEventListener('DOMContentLoaded', function() {
  const loadBtn = document.getElementById('loadMoreMatches');
  if (loadBtn) {
    loadBtn.addEventListener('click', function() {
      const nextPage = this.getAttribute('data-next-page');
      const username = loadBtn.getAttribute('data-username');
      fetch(`/profil/${username}/matches_fragment?page=${nextPage}`)
        .then(r => r.text())
        .then(html => {
          const container = document.getElementById('matchesList');
          container.insertAdjacentHTML('beforeend', html);
          // increment or remove button
          const newPage = parseInt(nextPage) + 1;
          // simple heuristic: if less than per_page items returned, remove button
          if (!html.trim()) { this.remove(); }
          else { this.setAttribute('data-next-page', newPage); }
        }).catch(err => { console.error(err); });
    });
  }
});
