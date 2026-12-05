import io
import pandas as pd
import plotly.express as px
import streamlit as st
from coating_physics import (
    COATING_SYSTEMS, compute_hull_areas, simulate_twin_state,
    compute_hydro_penalty, area_weighted_underwater_roughness,
)
from lca_engine import calculate_5yr_coating_lca, compare_all_underwater_systems
from hull_3d import build_superyacht_3d_twin
from paint_calculator import calculate_detailed_paint_requirement
from data_catalogue import load_coating_products, load_fuel_factors, load_sources

st.set_page_config(page_title="HullShield LCA-Twin v2", layout="wide")
st.title("🛥️ HullShield LCA-Twin v2")
st.caption("Parametrik gövde modeli • Kaplama durumu • Boya envanteri • Senaryo bazlı çevresel etki tahmini")
st.warning(
    "Bu sürüm bir mühendislik/akademik prototiptir. Geometri, kaplama verileri, emisyon faktörleri ve hidrodinamik korelasyonlar "
    "doğrulanmış üretici veya deney verileriyle kalibre edilmeden tasarım onayı ya da ISO 14040 uygunluk beyanı için kullanılamaz."
)

YACHT_PRESETS = {
    "Özel Boyut (Manuel Giriş)": None,
    "38m Sport / Semi-Displacement Yacht": {"loa": 38.0, "lwl": 34.5, "beam": 7.8, "draft": 2.1, "fb": 2.6, "cb": 0.48},
    "55m Displacement Superyacht": {"loa": 55.0, "lwl": 50.5, "beam": 9.8, "draft": 2.9, "fb": 3.4, "cb": 0.54},
    "85m Expedition / Explorer Superyacht": {"loa": 85.0, "lwl": 79.0, "beam": 13.8, "draft": 4.2, "fb": 4.8, "cb": 0.61},
}
with st.sidebar:
    st.header("1. Tekne geometrisi")
    preset_name = st.selectbox("Yat sınıfı", list(YACHT_PRESETS), index=2)
    preset = YACHT_PRESETS[preset_name]
    loa = st.number_input("LOA (m)", 20.0, 140.0, preset["loa"] if preset else 55.0, 0.5)
    lwl = st.number_input("LWL (m)", 18.0, float(loa), min(float(loa), preset["lwl"] if preset else 50.5), 0.5)
    beam = st.number_input("Genişlik B (m)", 5.0, 22.0, preset["beam"] if preset else 9.8, 0.1)
    draft = st.number_input("Draft T (m)", 1.2, 7.5, preset["draft"] if preset else 2.9, 0.1)
    freeboard = st.number_input("Freeboard (m)", 1.5, 9.0, preset["fb"] if preset else 3.4, 0.1)
    cb = st.slider("Blok katsayısı Cb", 0.40, 0.72, preset["cb"] if preset else 0.54, 0.01)
    speed = st.slider("Servis hızı (knot)", 9.0, 24.0, 14.0, 0.5)
    st.header("2. Kaplama sistemi")
    uw_options = [k for k, v in COATING_SYSTEMS.items() if v["category"] == "Underwater"]
    top_options = [k for k, v in COATING_SYSTEMS.items() if v["category"] == "Topside"]
    uw_coating = st.selectbox("Su altı sistemi", uw_options)
    top_coating = st.selectbox("Su üstü son kat", top_options)
    app_method = st.selectbox("Uygulama yöntemi", [
        "Airless Spray (Tersane - %28 Kayıp)",
        "Electrostatic Spray (Düşük Kayıp - %18)",
        "Roller / Brush (Lokal Rötuş - %10)",
    ])
    st.header("3. Operasyon ve çevre")
    days = st.slider("Son boya/temizlikten geçen gün", 0, 730, 240, 15)
    idle = st.slider("Limanda hareketsiz kalma (%)", 20, 95, 80, 2) / 100
    temp = st.slider("Deniz suyu sıcaklığı (°C)", 12.0, 30.0, 24.0, 0.5)
    uv = st.slider("UV indeksi", 2.0, 11.0, 8.5, 0.5)

areas = compute_hull_areas(loa, lwl, beam, draft, freeboard, cb)
zones = simulate_twin_state(days, idle, temp, uv, uw_coating, top_coating)
avg_ks = area_weighted_underwater_roughness(zones)
clean_ks = COATING_SYSTEMS[uw_coating]["initial_ks_um"]
hydro = compute_hydro_penalty(lwl, areas["underwater_m2"], speed, avg_ks, clean_ks)
lca = calculate_5yr_coating_lca(lwl, areas, speed, idle, temp, uv, uw_coating, top_coating)
df_comp = compare_all_underwater_systems(lwl, areas, speed, idle, temp, uv, top_coating)
df_paint, paint_sum = calculate_detailed_paint_requirement(areas, uw_coating, top_coating, app_method)

t1, t2, t3, t4, t5 = st.tabs(["🌐 3B durum modeli", "🎨 Boya sarfiyatı", "♻️ 5 yıllık etki tahmini", "📊 Senaryo karşılaştırması", "📚 Veri kaynakları"] )
with t1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tahmini deplasman", f"{areas['displacement_ton']:,.0f} t")
    c2.metric("Su altı alanı ağırlıklı ks", f"{avg_ks:.1f} µm")
    c3.metric("Model direnç farkı", f"+{hydro['drag_increase_pct']:.2f}%")
    c4.metric("Yıllık model yakıt farkı", f"{hydro['extra_fuel_ton_yr']:.2f} t/yıl")
    left, right = st.columns([1.35, 1])
    with left:
        st.plotly_chart(build_superyacht_3d_twin(loa, lwl, beam, draft, freeboard, cb, zones), use_container_width=True)
    with right:
        st.subheader("Bölgesel durum göstergeleri")
        st.dataframe(pd.DataFrame([{"Bölge": k, "ks (µm)": round(v["ks_um"], 1), "Kalan DFT (µm)": v["dft_um"], "Parlaklık (GU)": round(v["gloss_gu"], 1)} for k, v in zones.items()]), use_container_width=True, hide_index=True)
    st.caption("Gövde geometrisi sentetik/parametriktir; 3B yüzey CAD veya tarama verisinden türetilmemiştir. ks alan ağırlıkları %70 düz karina / %30 sintine-pervane bölgesi varsayımıdır.")
with t2:
    a, b, c, d = st.columns(4)
    a.metric("Su altı kaplama alanı", f"{areas['underwater_coated_m2']:,.1f} m²", "Boottop dahil")
    b.metric("Su üstü kaplama alanı", f"{areas['topside_m2']:,.1f} m²")
    c.metric("Pratik boya ihtiyacı", f"{paint_sum['total_practical_liters']:,.1f} L")
    d.metric("20 L ambalaj", f"{paint_sum['total_20l_drums']} adet", f"Tahmini €{paint_sum['total_paint_cost_eur']:,.0f}")
    st.dataframe(df_paint, use_container_width=True, hide_index=True)
    st.caption("Boottop su altı kaplama sistemiyle boyanıyor varsayılmıştır. Ambalaj 20 L kabul edilmiştir. Fiyatlar ve kayıp oranları tedarikçi/tersane verisiyle doğrulanmalıdır.")
with t3:
    a, b, c, d = st.columns(4)
    a.metric("5Y toplam GWP tahmini", f"{lca['total_gwp_ton']:.3f} t CO₂e")
    b.metric("VOC içerik miktarı", f"{lca['voc_content_kg']:.1f} kg")
    c.metric("Teorik uygulanan bakır", f"{lca['applied_copper_kg']:.1f} kg Cu")
    d.metric("Boya malzemesi + yakıt farkı", f"€{lca['total_cost_eur']:,.0f}")
    breakdown = pd.DataFrame({"Yaşam döngüsü modülü": ["A1–A3 Ürün", "A4–A5 Uygulama", "B1–B5 Operasyonel fark", "C1–C4 Ömür sonu"], "GWP (t CO₂e)": [lca["gwp_a1_a3_ton"], lca["gwp_a4_a5_ton"], lca["gwp_b1_b5_ton"], lca["gwp_c1_c4_ton"]]})
    st.plotly_chart(px.bar(breakdown, x="Yaşam döngüsü modülü", y="GWP (t CO₂e)", text_auto=True), use_container_width=True)
    st.write("**Su altı bakım yılları:**", ", ".join(map(str, lca["uw_maintenance_years"])))
    st.write("**Su üstü bakım yılları:**", ", ".join(map(str, lca["top_maintenance_years"])))
    st.caption("Maliyet göstergesi boya malzemesi ve model yakıt farkını içerir; işçilik, havuzlama, yüzey hazırlığı ve vergi dahil değildir. VOC değeri boya içeriğidir; atmosfere salınan VOC emisyonu değildir. Bakır değeri teorik uygulanan bakır yüküdür; denize salınım değildir. B modülü, modelin yıllık ortalama pürüzlülük senaryolarından hesaplanan temiz yüzeye göre operasyonel farktır.")
with t4:
    st.dataframe(df_comp, use_container_width=True, hide_index=True)
    buffer = io.BytesIO()
    assumptions = pd.DataFrame([
        ["Geometri", "Ampirik alan tahmini; CAD doğrulaması yok"],
        ["Boottop", "Su altı kaplama sistemine dahil edildi"],
        ["Bakım", "Başlangıçta uygulama + servis ömrü dolmadan önce tam sistem yenilemesi"],
        ["Transfer verimi", "%72 varsayılan; uygulama yöntemine göre boya sayfasında değişir"],
        ["VOC", "Boya içeriği; emisyon faktörü/abatement modeli yok"],
        ["Bakır", "Uygulanan teorik miktar; salım modeli yok"],
        ["A4-A5 ve C1-C4", "Geçici sabit katsayılar; kaynak doğrulaması gerekli"],
        ["Hidrodinamik", "Sürtünme ağırlıklı ilk yaklaşım; toplam gemi direnci modeli değil"],
    ], columns=["Parametre", "Varsayım / sınır"])
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df_paint.to_excel(writer, sheet_name="Boya_Envanteri", index=False)
        df_comp.to_excel(writer, sheet_name="Sistem_Karsilastirma", index=False)
        breakdown.to_excel(writer, sheet_name="LCA_Modulleri", index=False)
        assumptions.to_excel(writer, sheet_name="Varsayimlar", index=False)
    st.download_button("📥 HullShield v2 senaryo raporunu indir (.xlsx)", buffer.getvalue(), f"HullShield_v2_{int(loa)}m.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

with t5:
    st.subheader("Kaynaklı ürün verileri ve veri kalitesi")
    st.info("Bu katalogdaki ürün EPD verileri, mevcut genel kaplama arketiplerine otomatik aktarılmaz. Ürün kimliği, kaplama rolü, coğrafya, beyan birimi ve sistem sınırı doğrulanmadan eşleştirme yapılmaz.")
    products = load_coating_products()
    for product in products:
        with st.expander(f"{product['manufacturer']} — {product['product']} ({product['epd_number']})"):
            st.write(f"**Uygulama:** {product['application']}")
            st.write(f"**Üretim yeri/pazarı:** {product['market_and_manufacturing_site']}")
            st.write(f"**Beyan birimi:** {product['declared_unit']} | **Geçerlilik:** {product['valid_to']}")
            st.write(f"**PCR:** {product['pcr']}")
            st.write("**Teknik veriler (EPD'den):**", product['technical_data'])
            st.write("**GWP-total (kg CO₂e / beyan birimi):**", product['lca_gwp_total_kg_co2e_per_declared_unit'])
            st.caption("Ürün EPD'si; tüm gövde kaplama sisteminin, uygulamanın veya gemi operasyonunun LCA sonucu değildir.")
            st.markdown(f"[EPD belgesini aç]({product['source_url']})")
    st.subheader("Yakıt CO₂ dönüşüm faktörleri")
    fuel_data = load_fuel_factors()
    st.dataframe(pd.DataFrame(fuel_data['factors']), use_container_width=True, hide_index=True)
    st.caption(f"Kaynak: {fuel_data['source']['title']}. {fuel_data['source']['scope_note']}")
    st.markdown(f"[IMO belgesini aç]({fuel_data['source']['url']})")
    st.subheader("Kaynak kayıt defteri")
    source_rows = [{"ID": x['id'], "Tür": x['source_type'], "Başlık": x['title'], "Yayıncı": x['publisher'], "Tarih": x.get('publication_date', '—'), "Sınırlamalar": x['limitations'], "URL": x['url']} for x in load_sources()]
    st.dataframe(pd.DataFrame(source_rows), use_container_width=True, hide_index=True)
    st.caption("Veri durumu: Üretici EPD'si = ürün özelinde kaynaklı veri; IMO faktörü = resmi metodolojik kaynak; genel boya arketipleri ve bazı mühendislik katsayıları = doğrulama bekleyen varsayımlar.")
