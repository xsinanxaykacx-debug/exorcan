export function renderTopbar(title) {
  return `<div class="topbar-left"><span>EXORCAN</span><span>/</span><span class="crumb-current">${title}</span></div><div class="topbar-right"><span class="connection-pill"><i class="status-dot"></i> Veri servisi bekleniyor</span><button class="icon-button" type="button" aria-label="Yenile" data-action="refresh">↻</button></div>`;
}
