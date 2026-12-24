export function sourcesPage() {
 return {title:"Veri Kaynakları",render:()=>`
 <div class="heading-row"><div><div class="eyebrow">ENTEGRASYONLAR</div><h1 class="page-heading">Veri Kaynakları</h1><p class="page-subtitle">Kaynak bağlantılarının rolü ve doğrulama durumu.</p></div></div>
 <div class="content-grid">
  <section class="panel"><div class="panel-head"><div><h2 class="panel-title">Kaynak bağlantıları</h2><div class="panel-description">Henüz etkin bağlantı yok</div></div></div>
   <div class="source-row"><div><div class="source-name">Iddaa Sportsbook API</div><div class="source-detail">Maç listesi, market ve oran detaylarının doğrulanması bekleniyor</div></div><span class="state-text">İnceleniyor</span></div>
   <div class="source-row"><div><div class="source-name">Canlı olay / istatistik uçları</div><div class="source-detail">Ayrı veri sınıfları ve güncelleme sıklığı doğrulanacak</div></div><span class="state-text">İnceleniyor</span></div>
  </section>
  <section class="panel"><div class="panel-head"><div><h2 class="panel-title">Kimlik eşleştirme</h2><div class="panel-description">Tek iç maç kimliği, ayrı sağlayıcı kimlikleri</div></div></div><div class="notice-card"><div class="notice-title">İç maç kimliği</div><div class="notice-copy">EXORCAN tarafından üretilen kalıcı kimlik.</div></div><div style="height:9px"></div><div class="notice-card"><div class="notice-title">Harici sağlayıcı kimlikleri</div><div class="notice-copy">Iddaa event ID ve BetRadar event ID ayrı alanlarda tutulur; aynı maç kaydına bağlanır.</div></div></section>
 </div>
 <div class="info-banner"><span>ⓘ</span><div>Kaynak uçları canlı ortamda ölçülmeden toplama sıklığı, eksiksiz oran geçmişi veya WebSocket davranışı varsayılmayacak.</div></div>`
 };
}
