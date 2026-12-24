export function dashboardPage() {
 return { title:"Genel Bakış", render:()=>`
 <div class="heading-row"><div><div class="eyebrow">OPERASYON MERKEZİ</div><h1 class="page-heading">Genel Bakış</h1><p class="page-subtitle">Canlı futbol verisi toplama ve analiz durumunu tek ekrandan izleyin.</p></div><div class="heading-actions"><button class="secondary-button" data-action="refresh">↻ Yenile</button></div></div>
 <div class="metric-grid">
  <article class="panel"><span class="metric-icon">◉</span><div class="metric-label">Canlı maç</div><div class="metric-value">—</div><div class="metric-note">Veri servisi bağlandığında gösterilecek</div></article>
  <article class="panel"><span class="metric-icon">⌁</span><div class="metric-label">Oran gözlemi</div><div class="metric-value">—</div><div class="metric-note">Henüz ölçülmüş kayıt yok</div></article>
  <article class="panel"><span class="metric-icon">◷</span><div class="metric-label">Son veri zamanı</div><div class="metric-value">—</div><div class="metric-note">Kaynak zaman damgası bekleniyor</div></article>
  <article class="panel"><span class="metric-icon">◎</span><div class="metric-label">Kaynak durumu</div><div class="metric-value" style="font-size:18px">Beklemede</div><div class="metric-note">Bağlantı henüz yapılandırılmadı</div></article>
 </div>
 <div class="content-grid">
  <section class="panel"><div class="panel-head"><div><h2 class="panel-title">Canlı maç akışı</h2><div class="panel-description">Kaynaklardan doğrulanmış anlık karşılaşmalar</div></div><span class="soft-pill">CANLI AKIŞ</span></div><div class="empty-state"><div class="empty-icon">⌁</div><div class="empty-title">Henüz canlı veri yok</div><div class="empty-copy">Bu alan, veri toplama servisi bağlandıktan sonra gerçek maçları gösterecek. Örnek veya simüle edilmiş kayıt kullanılmıyor.</div></div></section>
  <section class="panel"><div class="panel-head"><div><h2 class="panel-title">Sistem bileşenleri</h2><div class="panel-description">Uygulama hazırlık durumu</div></div></div>
   <div class="source-row"><div><div class="source-name">Web arayüzü</div><div class="source-detail">Modüler HTML / CSS / JavaScript</div></div><span class="state-text" style="color:var(--green)">Hazır</span></div>
   <div class="source-row"><div><div class="source-name">Veri API servisi</div><div class="source-detail">Henüz oluşturulmadı</div></div><span class="state-text">Beklemede</span></div>
   <div class="source-row"><div><div class="source-name">Veri tabanı</div><div class="source-detail">Şema ve kayıt motoru bekleniyor</div></div><span class="state-text">Beklemede</span></div>
   <div class="source-row"><div><div class="source-name">Canlı veri toplayıcı</div><div class="source-detail">Kaynak davranışı doğrulanıyor</div></div><span class="state-text">Beklemede</span></div>
  </section>
 </div>
 <div class="info-banner"><span>ⓘ</span><div><strong>Veri bütünlüğü:</strong> Ekranda gerçek kaynaklardan gelmeyen maç, skor veya oran gösterilmez. Boş alanlar, henüz veri toplanmadığını ifade eder.</div></div>`
 };
}
