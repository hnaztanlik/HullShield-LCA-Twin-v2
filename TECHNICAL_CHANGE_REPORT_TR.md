# HullShield LCA-Twin v2 — Teknik Değişiklik Raporu

## 1. Kapsam

Bu paket, mevcut uygulamanın üzerine yazmadan oluşturulmuş ayrı bir ilk geliştirme sürümüdür. Amaç, mevcut modelin iddialarını büyütmek değil; hesaplama sınırlarını görünür kılmak, aynı girdilerin modüller arasında tutarlı kullanılmasını sağlamak ve test edilebilir bir temel oluşturmaktır.

## 2. Yapılan değişiklikler

| Alan | v1 davranışı | v2 değişikliği |
|---|---|---|
| Boya envanteri | LCA yalnızca seçili son katları hesaplarken boya modülü astar ve tie-coat da içeriyordu | `coating_inventory.py` ortak katman kaynağı; boya ve LCA aynı katmanları kullanıyor |
| Boottop | Toplam alanda görünmesine rağmen boya ve LCA kaplama alanına dahil değildi | Su altı kaplama alanına eklendi; bu atama varsayım olarak arayüzde belirtiliyor |
| Bakım sayısı | 5 yıl / servis ömrü kesirli katsayı olarak kullanılıyordu | Başlangıç uygulaması ve ufuk bitmeden gerçekleşen bakım yılları ayrı ayrı hesaplanıyor |
| VOC | “VOC emisyonu” gibi sunuluyordu | “VOC içerik miktarı” olarak adlandırıldı; atmosfere salım modeli henüz yok |
| Bakır | “Denize salınım” gibi sunuluyordu | “Teorik uygulanan bakır” olarak adlandırıldı; çözünme/salım modeli henüz yok |
| Pürüzlülük | Üç su altı bölgesinin basit aritmetik ortalamasıydı | Düz karina/sintine-pervane alan ağırlığı kullanılıyor; 70/30 oranı geçici varsayım |
| Operasyonel etki | 365 günlük tek durum 5 ile çarpılıyordu | Beş yılın her biri için yıl ortası durumundan yıllık fark hesaplanıp toplanıyor |
| DFT | Genel 35 µm yüzey pürüzlülük payı her katmana ekleniyordu | Varsayılan ek pay 0 µm; üretici DFT değeri esas alınıyor |
| Test | Otomatik test yoktu | 7 adet pytest testi eklendi |
| Beyan | ISO 14040 / EN 15804 uyumunu çağrıştıran ifade vardı | Doğrulanmış uygunluk iddiası kaldırıldı; prototip ve veri sınırlamaları açıklandı |

## 3. Örnek senaryo: 55 m yat

Girdi: LOA 55 m, LWL 50,5 m, B 9,8 m, T 2,9 m, Cb 0,54, hız 14 knot, idle oranı 0,80, deniz suyu 24 °C, UV 8,5; silikon foul-release ve high-solid PU topcoat.

| Gösterge | v1 | v2 | Yorum |
|---|---:|---:|---|
| LCA boya hacmi | 445,0 L | 926,7 L | v1 astar/tie-coat içermiyordu; v2 ortak envanteri kullanıyor |
| Boya sarfiyatı modülü | 957,8 L | 926,7 L | v1'de genel 17,5 µm DFT ek payı vardı; v2 varsayılan olarak kaldırdı |
| VOC göstergesi | 88,1 kg | 200,6 kg | v2 tüm katmanların VOC içeriğini içeriyor; bu atmosferik emisyon değil |
| A1-A3 | 1,50 t CO₂e | 2,851 t CO₂e | v2 astar/tie-coat ve boot-top alanını da kapsıyor |
| B1-B5 | 43,10 t CO₂e | 55,775 t CO₂e | v2 yıllık durumları ayrı ayrı topluyor; hâlâ kalibrasyon gerektirir |
| C1-C4 | 1,00 t CO₂e | 1,056 t CO₂e | Boot-top alanı ve uygulama sayısı kapsamda |
| Toplam GWP tahmini | 45,80 t CO₂e | 60,099 t CO₂e | Kapsam ve yöntem değiştiği için doğrudan performans kıyası değildir |
| Maliyet göstergesi | 132.242 € | 61.369 € | Tanımlar aynı değil: v1 alan bazlı kaplama maliyetini kullanıyordu; v2 tahmini boya malzemesi + model yakıt farkını kullanıyor. İşçilik/havuzlama dahil değil |

**Önemli:** Bu tablo bir “v2 daha iyi/kötü” kıyası değildir. Değerlerdeki farkların önemli bölümü kapsamın, envanterin ve zaman entegrasyonunun düzeltilmesinden kaynaklanır. Katsayıların doğrulanması tamamlanmadan bu sayılar gerçek yat performansı veya çevresel beyan olarak yayımlanmamalıdır.

## 4. Bilinen sınırlamalar / açık işler

- Kaplama özellikleri ve GWP/VOC/bakır girdileri henüz üretici TDS/SDS/EPD kaynaklarına bağlanmadı.
- A4-A5 ve C1-C4 sabit katsayıları geçici varsayımdır; süreç bazlı envanterle değiştirilmelidir.
- VOC içeriğinden gerçek hava emisyonuna geçmek için uygulama, transfer, yakalama ve arıtma verileri gerekir.
- Bakırın denize salımı için çözünme, biyoyararlanım, servis ömrü ve bakım/temizlik senaryoları gerekir.
- Hidrodinamik hesap sürtünme odaklıdır; toplam gemi direnci ve gerçek güç/yakıt tahmini değildir.
- 3B gövde sentetik parametriktir; CAD/offset/laser scan verisi kullanılmıyor.
- Bakımda tüm katman yığınının yenilendiği varsayılmıştır; gerçek tersane bakım spesifikasyonuyla ayrıştırılmalıdır.

## 5. Test sonucu

`pytest -q` sonucu: **7 passed**. Python modülleri `py_compile` ile derleme kontrolünden geçirilmiştir.
