# Müşteriden İstenecek Materyaller ve Onaylar — İNC Loto V2

Hazırlanma: Aralık 2026 · Demo: https://incloto.vercel.app

Bu liste, sitenin gerçek alan adında (incloto.com) yayına alınmadan önce İNC Loto'dan alınması gereken içerikleri ve onayları toplar.
Sitede **hiçbir teknik, ticari veya hukuki bilgi tahminle doldurulmamıştır**; eksik alanlar sitede "Belirtilmemiş" veya "Ürün kodu için ekibimize danışın" olarak görünür.
Ürün bazındaki ayrıntılı liste: **`URUN-VERI-EKSIKLERI.csv`** (170 satır; Excel'de açılır, her satırda ürün adı, kategori, detay sayfası bağlantısı ve eksik konu).

Öncelik: 🔴 yayından önce zorunlu · 🟠 yayından önce önerilir · 🟢 yayından sonra da tamamlanabilir

---

## 1. Hukuki ve kurumsal onaylar

| # | Konu | Durum | İstenen | Öncelik |
|---|---|---|---|---|
| 1.1 | **KVKK aydınlatma metni** | Yok. Formlar kişisel veri toplamadığı (sunucuya göndermediği) için şu an metin bağlantısı da yok. | Hukuk biriminin onayladığı aydınlatma metni (ve varsa çerez politikası). Ayrı sayfa olarak eklenip formlara bağlanacak. | 🔴 |
| 1.2 | **Referans logoları** (25 kuruluş) | eski sitedeki referanslar sayfasından alındı; **demo sürümde gizli**. | Her logo için kullanım izni ve güncellik onayı. Onaylananlar tek ayarla (`tools/refs.json → "onay": true`) Kurumsal sayfada görünür. | 🔴 |
| 1.3 | **Kalite belgeleri / sertifikalar** | Sitede hiçbir sertifika veya standart iddiası yok ("sertifikalı" ifadeleri kaldırıldı). | Varsa belge kopyaları (ISO, CE, ürün test raporları), kapsamları ve geçerlilik tarihleri. Hangi ürün için geçerli olduğu açıkça belirtilmeli. | 🟠 |
| 1.4 | **OEM üretim desteği kapsamı** | Kurumsal sayfada yalnız elektrik devre kesici kilitleme ekipmanları için OEM üretim desteği sunulduğu ve kapsamın görüşmeyle belirlendiği yazıyor (eski sitedeki ifadeye dayanır). | Hangi ürün gruplarında, minimum adet, baskı/logo seçenekleri, süreler. | 🟠 |
| 1.5 | **Teslim süreleri ve stok bilgisi** | Sitede stok durumu, teslim süresi veya "aynı gün" iddiası yok; fiyat ve stok bilgisinin teklif talebiyle iletileceği belirtiliyor. | Genel teslim süresi politikası (yazılmasını isterlerse) ve stok bilgisinin sitede gösterilip gösterilmeyeceği kararı. | 🟢 |
| 1.6 | **Çalışma saatleri** | Bilinmediği için sitede yok. | Hafta içi / cumartesi saatleri (iletişim sayfasına ve yapılandırılmış veriye eklenir). | 🟢 |
| 1.7 | **Sosyal medya hesapları** | Doğrulanmış hesap olmadığı için bağlantı yok. | Resmî hesap adresleri (LinkedIn, Instagram vb.). | 🟢 |
| 1.8 | **Adres** | "Örnek Mahallesi, Şehit Cahar Dudayev Caddesi No:28 K:4 D:5 Ataşehir / İstanbul" eski siteden alındı. | Adresin güncelliğinin teyidi. | 🟠 |

## 2. Görseller

| # | Konu | Durum | İstenen | Öncelik |
|---|---|---|---|---|
| 2.1 | **Gerçek firma, ekip, depo ve eğitim fotoğrafları** | Eğitim, Kurumsal, İletişim ve ana sayfadaki fotoğraflar Pexels lisanslı **temsili görsellerdir** ve sayfada "Temsili görsel" etiketiyle gösterilir. | Ofis/depo, ekip, sahada uygulama ve eğitim fotoğrafları (yatay, en az 2000 px genişlik). Kişilerin görünür olduğu fotoğraflar için kullanım izni. | 🟠 |
| 2.2 | **Düşük çözünürlüklü ürün görselleri** | **97 ürün** görseli 600 px'ten küçük (en çok: Elektrik Devre Kesiciler 20, Emniyet Asma Kilitler 19, Lockout İstasyon ve Çanta 14, Kilit Çoklandırıcılar 10, Set Ürünler 9). | Bu ürünlerin üretici kaynaklı, beyaz zeminli, en az 1200 px görselleri. Liste: CSV'de "düşük çözünürlüklü görsel". | 🟠 |
| 2.3 | **Turuncu ve mor kilit görsellerinin renk doğruluğu** | Otomatik renk kontrolünde tüm görseller adlarındaki renkle eşleşti; ancak turuncu kilitlerin fotoğrafları kırmızıya, mor kilitlerinkiler laciverte yakın görünüyor (üretici fotoğrafı). | Gerçek ürün rengini yansıtan fotoğraflar veya mevcutların doğru olduğunun teyidi. | 🟢 |
| 2.4 | **Ek ürün görselleri** | Çoğu üründe tek görsel var. | Farklı açılardan / uygulama hâlinde ürün fotoğrafları (isteğe bağlı). | 🟢 |

## 3. Ürün kodları (toplam 35 ürün)

### 3.1 Doğrulanması gereken 11 kod — sitede **gösterilmiyor**
Kod yalnızca görselin dosya adından çıkarıldı; ürün sayfasında yazılı değil. Doğrulanınca sitede gösterilecek.

| Ürün | Dosya adındaki kod |
|---|---|
| 38mm Çelik Çene Emniyet Asma Kilit - Sarı | LS-G02-YLW |
| 38mm Çelik Çene Emniyet Asma Kilit - Mavi | LS-G03-BLUE |
| 38mm Çelik Çene Emniyet Asma Kilit - Siyah | LS-G05-BLACK |
| 38mm Çelik Çene Emniyet Asma Kilit - Turuncu | LS-G07-ORJ |
| 38mm Çelik Çene Emniyet Asma Kilit - Mor | LS-G08-PRP |
| 76mm Uzun Çelik Çene Emniyet Asma Kilit - Siyah | LS-G25-BLACK |
| Akrep Tip 6 Delikli Plastik Çoklayıcı | LS-K42 |
| Endüstriyel Elektrik Fişi Kilitleme Ekipmanları | LS-D45-1 |
| Darbeye Dayanıklı Güvenlik Elektrik Fişi Kilidi | LS-D41 |
| Taşınabilir Loto Kutusu | LS-Z03 |
| Büyük Plastik Duvara Monte Edilebilen Asma Kilit İstasyonları | LS-B202 |

### 3.2 Kodu hiç bulunmayan 8 ürün
76mm Uzun Çelik Çene Emniyet Asma Kilit (Kahverengi, Gri) · 38mm Çelik Çene Emniyet Asma Kilit (Gri, Kahverengi) · Alüminyum Alaşımlı Kare Tip Asma Kilitler (Kırmızı; Kırmızı-Sarı; Kırmızı-Mavi; Kırmızı-Yeşil).

### 3.3 Kaynak seri tablosuyla uyuşmayan 8 kod
Ürün sayfasında yazan kod, aynı sayfadaki seri tablosunda geçmiyor. Hangisinin doğru olduğu teyit edilmeli.

| Ürün | Sayfadaki kod |
|---|---|
| 38mm Çelik Çene Emniyet Asma Kilit - Kırmızı | LS-G01-RED |
| 38mm Plastik Çene Emniyet Asma Kilit - Sarı | LS-G12-YLW |
| 38mm Çelik Çene Emniyet Asma Kilit - Yeşil | LS-G04-GREEN |
| İnce Çelik Çene Emniyet Asma Kilit - Sarı | LS-G72-YLW |
| İnce Çelik Çene Emniyet Asma Kilit - Kırmızı | LS-G71-RED |
| 4mm İnce Plastik 38mm Emniyet Asma Kilit - Beyaz | LS-G78N-WHT |
| Plastik Gövde Çelik Kablo Emniyet Asma Kilit - Turuncu | LS-G47-ORJ |
| Endüstriyel Güvenlik Çelik Yalıtım Kablo Kilitleme Ekipmanı | LS-L02-1 |

### 3.4 Biçimi standart dışı 6 kod (kaynakta böyle yazılı)
LS-G49-Gray (Plastik Gövde Çelik Kablo Kilit - Gri) · "LS-L11-1 / LS-L11-2" (Endüstriyel Güvenlik Çelik Yalıtım Kablo Kilitleme Ekipmanı) · "LS-F11/LS-F15PLUS" (Dayanıklı Polipropilen Sürgülü Vana Kilitleme Ekipmanları) · "LS-8811/LS-8812" (Taşınabilir Emniyet Kilidi Kutusu) · BD-B7 (Alüminyum Kapaksız Duvara Asılabilen LOTO İstasyonları) · LT-P35 (İskele Etiketi).
Tek ürün sayfasında iki kod varsa bunlar ayrı ürünler olarak mı listelenmeli, karar gerekiyor.

### 3.5 Aynı kodu paylaşan 2 ürün
Büyük Boy Acil Soket Kilitleme Ekipmanı ve Soket Kapağı Kilitleme Ekipmanı — ikisi de **LS-D63**.

### 3.6 Aynı adı taşıyan farklı ürünler (8 grup, 17 ürün)
Kodları farklı ama adları aynı; aramada ve teklif listesinde ayırt etmek zorlaşıyor. Ayırt edici ad (ör. ölçü veya model) önerisi istenmeli:
Acil Stop Buton Kilitleme Ekipmanı (LS-D51, LS-D52, LS-D54) · Endüstriyel Güvenlik Çelik Yalıtım Kablo Kilitleme Ekipmanı (LS-L02-1, LS-L11) · Ayarlanabilir Küresel Vana Kilitleme Ekipmanı (LS-F06A, LS-F07) · Dayanıklı Polipropilen Sürgülü Vana Kilitleme Ekipmanları (LS-F11/F15PLUS, LS-F16) · Kelebek Vana Kilitleme Ekipmanı (LS-F20, LS-F22) · Etiketli Alüminyum Grubu Çoklandırıcı (LS-K52, LS-K53) · Kilitleme Etiketi (LS-LT02, LS-T03-TR) · İskele Etiketi (LS-SLT01, LT-P35).
Not: iki ürünün eski sitedeki adresi sayısal (`/urun/42.html`, `/urun/4.html`); ad netleştiğinde okunur adrese taşınması ve eski adresin yönlendirilmesi önerilir.

## 4. Teknik ürün bilgileri

| # | Konu | Durum | İstenen |
|---|---|---|---|
| 4.1 | **Yapılandırılmış teknik değer yok** | **93 ürün** (Elektrik Devre Kesiciler 25, Kilit Çoklandırıcılar 13, Set Ürünler 13, Vana Kilitleme 12, Lockout İstasyon ve Çanta 11…). Bu ürünlerde ölçü, malzeme, uyumluluk tablosu yok; filtrelerde ve karşılaştırmada "Belirtilmemiş" görünür. | Ürün başına teknik föy: malzeme, ölçüler, uygun kesici/vana/kablo aralığı, ağırlık. |
| 4.2 | **Açıklama metni olmayan ürün** | 1 ürün: Otomatik Geri Çekilebilir Kablo Kilitleme. | Ürün açıklaması. |
| 4.3 | **Teknik belgeler** | Sitede indirilebilir föy, katalog PDF'i veya kullanım kılavuzu yok; ürün sayfalarında "Teknik bilgi talep et" düğmesi var. | Ürün föyleri / güncel katalog PDF'i (yayımlanması istenirse). |
| 4.4 | **Teknik uyumluluk** | Ana sayfadaki "Hangi ekipmanı kilitlemek istiyorsunuz?" bölümü yalnız ürün gruplarına yönlendirir; uygunluk iddiası yoktur. | Uygunluk tabloları (ör. hangi kesici kilidi hangi şalter tipine uyar). |

## 5. Eğitim ve EKED içerikleri — uzman onayı

| # | İçerik | İstenen |
|---|---|---|
| 5.1 | Eğitim ve Danışmanlık sayfası metinleri (eski sitedeki eğitim içeriği, süreler: 4 saat — 3 teorik + 1 pratik — veya 8 saat) | Eğitmenin / iş güvenliği uzmanının içerik ve sürelerin güncelliğini onaylaması. |
| 5.2 | Ana sayfadaki "Bakımdan önce: kes, kilitle, etiketle, doğrula" farkındalık canlandırması | Adımların sadeleştirilmiş anlatımının uzman tarafından onaylanması. Canlandırmada "yalnızca farkındalık amaçlıdır; gerçek uygulama makineye özel prosedürle, yetkin kişilerce belirlenmelidir" uyarısı var. |
| 5.3 | Eğitim sertifikası / katılım belgesi verilip verilmediği | Sitede bu konuda iddia yok; veriliyorsa kapsamı. |
| 5.4 | Mevzuat atıfları | Sitede yalnız genel ifadeler var; belirli yönetmelik maddesi anılmadı. Anılması isteniyorsa uzman onaylı metin. |

## 6. Alan adı ve hesaplar (geçiş günü)
- incloto.com DNS yönetim erişimi (veya DNS kayıtlarını girecek kişi) — **DNS değişikliği ayrıca onayınızla yapılacak.**
- Google Search Console ve (isteniyorsa) Google Analytics / Tag Manager hesabı; çerez onayı gerekip gerekmediği KVKK metniyle birlikte değerlendirilmeli.
- WhatsApp hattı (0 551 942 62 12) ve info@incloto.com adresinin teklif taleplerini alacak kişiye yönlendirildiğinin teyidi.
