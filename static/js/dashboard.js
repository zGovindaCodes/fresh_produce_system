function initializeDashboard() {
  const sidebar = document.getElementById('sidebar');
  const toggle = document.getElementById('menuToggle');
  const backdrop = document.getElementById('sidebarBackdrop');
  function closeSidebar() { sidebar?.classList.remove('open'); backdrop?.classList.remove('show'); toggle?.setAttribute('aria-expanded', 'false'); }
  if (toggle && !toggle.dataset.sidebarToggleBound) {
    toggle.dataset.sidebarToggleBound = 'true';
    toggle.addEventListener('click', () => { const open = sidebar.classList.toggle('open'); backdrop?.classList.toggle('show', open); toggle.setAttribute('aria-expanded', String(open)); });
  }
  if (backdrop && !backdrop.dataset.sidebarBackdropBound) {
    backdrop.dataset.sidebarBackdropBound = 'true';
    backdrop.addEventListener('click', closeSidebar);
  }
  const dataElement = document.getElementById('weekly-sales-data');
  const canvas = document.getElementById('salesChart');
  if (!dataElement || !canvas || !window.Chart) return;
  let rows;
  try { rows = JSON.parse(dataElement.textContent); } catch { return; }
  if (!Array.isArray(rows) || rows.length === 0) return;
  if (!rows.some(row => Number(row.total) > 0)) return;
  document.getElementById('chartEmpty')?.remove();
  canvas.style.display = 'block';
  new Chart(canvas, { type: 'line', data: { labels: rows.map(r => r.date), datasets: [{ label: 'Sales', data: rows.map(r => r.total), borderColor: '#168447', backgroundColor: 'rgba(22,132,71,.09)', fill: true, tension: .35 }] }, options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } } });
}

document.addEventListener('DOMContentLoaded', initializeDashboard);
document.addEventListener('ajax:loaded', initializeDashboard);
