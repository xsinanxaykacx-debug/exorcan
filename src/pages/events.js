export function eventsPage() {
 return {title:"Maç Olayları",render:()=>`
 <div class="heading-row"><div><div class="eyebrow">SAHA İÇİ OLAYLAR</div><h1 class="page-heading">Maç Olayları</h1><p class="page-subtitle">Gol, kart, oyuncu değişikliği ve sağlayıcının sunduğu diğer olaylar.</p></div></div>
 <section class="panel"><div class="panel-head"><div><h2 class="panel-title">Olay zaman çizelgesi</h2><div class="panel-description">Kaynak olay kimliği ve olay zamanı korunur.</div></div></div><div class="empty-state"><div class="empty-icon">◷</div><div class="empty-title">Olay kaydı bulunmuyor</div><div class="empty-copy">Canlı olay akışı doğrulanıp veri servisine bağlandığında olaylar kronolojik olarak listelenecek.</div></div></section>`
 };
}
