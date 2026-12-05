# HullShield v2 — Sprint 02: Veri Kaynakları ve İzlenebilirlik

## Bu sprintte eklenenler

- `data/coating_products.json`: iki üreticiye özgü denizcilik kaplaması EPD kaydı. Değerler orijinal 1 kg beyan biriminde tutulur.
- `data/fuel_emission_factors.json`: IMO yakıt türüne göre CO2 dönüşüm faktörleri.
- `data/sources.json`: kaynak türü, yayıncı, tarih, URL, çıkarılan alanlar ve sınırlamalar kaydı.
- `data_catalogue.py`: JSON kayıtlarını okuyan ve ürün EPD kayıtlarının birim/eşleştirme güvenlik kontrollerini yapan yardımcı modül.
- Streamlit arayüzüne `Veri kaynakları` sekmesi eklendi.
- Katalog ve IMO faktörleri için iki otomatik test eklendi.

## Kaynaklı ürün kayıtları

### Jotun SeaQuantum X200

- EPD: NEPD-7034-6432-EN
- Beyan birimi: 1 kg ürün
- Yoğunluk: 1.9 kg/L
- Hacimce katı madde: 55 ± 2%
- DFT: 75–175 µm
- GWP-total A1/A2/A3: 3.95 / 0.0513 / 0.0955 kg CO2e per declared unit
- A1-A3 toplamı: 4.0968 kg CO2e/kg ürün
- Geçerlilik: 02.07.2029'a kadar
- Kaynak: Norwegian EPD Foundation; Jotun A/S

### Jotun Megayacht Imperial Antifouling

- EPD: NEPD-4317-3551-EN
- Beyan birimi: 1 kg ürün
- Yoğunluk: 1.6 kg/L
- Hacimce katı madde: 47 ± 2%
- DFT: 75–150 µm
- Servis dönemi notu: sınırlı hareketsiz dönemlerde tam sistemin parçası olarak 36 aya kadar
- GWP-total A1/A2/A3: 4.16 / 0.194 / 0.144 kg CO2e per declared unit
- A1-A3 toplamı: 4.498 kg CO2e/kg ürün
- Geçerlilik: 28.03.2028'e kadar
- Kaynak: Norwegian EPD Foundation; Jotun A/S

## Yakıt faktörleri

IMO MEPC.395(82) belgesindeki yakıt CO2 dönüşüm faktörleri kaydedildi. Bunlar yakıtın karbon içeriğine dayalı tank-to-wake CO2 faktörleridir; well-to-wake yaşam döngüsü GHG yoğunluğu değildir.

## Bilinçli olarak yapılmayan eşleştirme

EPD'ler genel `Silicone Foul-Release`, `SPC` veya `Hard Epoxy` arketiplerine otomatik bağlanmadı. EPD ürünleri belirli formülasyon, üretim tesisi, ürün işlevi ve beyan birimini temsil eder. Ürün-kaplama sistemi uygunluğu ve karşılaştırılabilirlik doğrulanmadan bu verileri genel model girdisine dönüştürmek hatalı olabilir.

EPD'nin kg başına GWP verisi, yoğunlukla dönüşüm ve birim denetimi yapılmadan kg/L veya L başına faktör olarak kullanılmamalıdır. Ayrıca EPD ürün beyanı, bütün gövde kaplama sisteminin veya gemi operasyonunun LCA sonucu değildir.

## Doğrulama

- Python derleme kontrolü: başarılı
- pytest: 9 test başarılı
- Streamlit AppTest: sonuç aşağıdaki çalıştırma ortamına göre ayrıca raporlanır.

## Sonraki adım

Kullanıcıdan gerçek ürün TDS/SDS/EPD dosyaları ve tekne yakıt/operasyon verileri toplanmalı. Sonrasında ürün kimliği, ürün yoğunluğu, katı madde, DFT/WFT, VOC, biyosit/metal içeriği, EPD modülleri, coğrafya ve tarih için alan bazlı eşleştirme/inceleme yapılmalı.
