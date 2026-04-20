import streamlit as st
import math

# --- SAYFA VE KURUMSAL KİMLİK AYARLARI ---
st.set_page_config(page_title="Çal MYO Dijital Tarım V2", layout="wide", page_icon="🍇")

st.title("🍇 Çal MYO Dijital Tarım Teknolojileri KDS Simülatörü V2.0")
st.markdown("""
**Pamukkale Üniversitesi Çal Meslek Yüksekokulu** - *İleri Seviye Dijital Tarım Laboratuvarı*
Bu simülatör; yeraltı sensörleri, mikro-klima verileri ve kullanıcı tarafından tanımlanan 7 kritik bitki fizyolojisi parametresini kullanarak otonom kararlar üretir.
""")

st.divider()

# --- YAN PANEL BÖLÜM 1: BİTKİ OPTİMUM EŞİKLERİ (ÖĞRENCİ/ARAŞTIRMACI GİRİŞİ) ---
st.sidebar.header("🔬 1. Bitki Fizyolojisi Parametreleri")
st.sidebar.markdown("Literatür verilerini manuel olarak giriniz.")

hedef_bitki = st.sidebar.text_input("Araştırılan Bitki Adı", "Çal Karası Üzümü")

# Temel Eşikler
max_ec_siniri = st.sidebar.number_input("Maksimum EC Dayanımı (dS/m)", 0.5, 8.0, 3.5, 0.1)
vpd_min_siniri = st.sidebar.number_input("Min. İdeal VPD (kPa)", 0.2, 2.0, 1.0, 0.1)
vpd_max_siniri = st.sidebar.number_input("Max. İdeal VPD (kPa)", 0.5, 4.0, 1.8, 0.1)
max_tansiyon_siniri = st.sidebar.number_input("Max. Su Tansiyonu (kPa)", 10, 200, 70, 5)

# Yeni Eklenen İleri Seviye Parametreler
st.sidebar.subheader("🚀 İleri Seviye Parametreler")
kc_katsayisi = st.sidebar.number_input("Bitki Katsayısı (Kc)", 0.1, 1.5, 1.1, 0.05)
kok_derinligi = st.sidebar.number_input("Etkili Kök Derinliği (cm)", 10, 200, 40, 5)
min_sicaklik = st.sidebar.number_input("Biyolojik Min. Sıcaklık (°C)", 0, 25, 10, 1)

st.sidebar.divider()

# --- YAN PANEL BÖLÜM 2: CANLI SENSÖR VERİLERİ ---
st.sidebar.header("📡 2. Saha Sensör Verileri")

st.sidebar.subheader("🌍 Yeraltı")
moisture = st.sidebar.slider("FDR Toprak Nemi (%)", 10, 60, 25)
fertilizer = st.sidebar.slider("Sıvı Gübre Dozu (kg/da)", 0, 40, 15)
tension = st.sidebar.slider("Tansiyometre (kPa)", 0, 200, 65)

st.sidebar.subheader("🌤️ Meteoroloji")
temp = st.sidebar.slider("Hava Sıcaklığı (°C)", 0, 45, 32)
humidity = st.sidebar.slider("Bağıl Nem (%)", 10, 100, 35)

# --- MATEMATİKSEL ALGORİTMALAR ---

# 1. EC ve VPD Hesaplamaları
ec_value = 0.5 + (fertilizer * 0.1) / (moisture / 20)
svp = 0.6108 * math.exp((17.27 * temp) / (temp + 237.3))  
avp = svp * (humidity / 100)                              
vpd = svp - avp                                           

# --- EKRAN YERLEŞİMİ (DASHBOARD) ---
st.header(f"Analiz Raporu: {hedef_bitki}")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("💧 Yeraltı ve Kök")
    st.metric("Toprak EC", f"{ec_value:.2f} dS/m", f"Sınır: {max_ec_siniri}")
    st.metric("Su Tansiyonu", f"{tension} kPa", f"Sınır: {max_tansiyon_siniri}")
    st.info(f"Hedef Sulama Derinliği: {kok_derinligi} cm")

with col2:
    st.subheader("🌤️ Mikro-Klima")
    st.metric("VPD (Buhar Basıncı)", f"{vpd:.2f} kPa", f"İdeal: {vpd_min_siniri}-{vpd_max_siniri}")
    st.metric("Hava Sıcaklığı", f"{temp} °C", f"Min. Eşik: {min_sicaklik} °C")

with col3:
    st.subheader("📈 Verim Faktörü")
    st.write(f"**Bitki Katsayısı (Kc):** {kc_katsayisi}")
    st.write(f"**VPD Durumu:** {'Uygun' if vpd_min_siniri <= vpd <= vpd_max_siniri else 'Stresli'}")
    st.progress(min(max((moisture-10)/50, 0.0), 1.0), text=f"Toprak Nem Seviyesi: %{moisture}")

st.divider()

# --- ÇAL MYO KDS KARAR MOTORU (HIERARCHICAL DECISION ENGINE) ---
st.header("🤖 Çal MYO Otonom Karar Merkezi")

# KDS KARAR HİYERARŞİSİ
if ec_value > max_ec_siniri:
    st.error("🚨 ACİL DURUM: GÜBRELEME İPTAL / YIKAMA (LEACHING) AKTİF.")
    st.markdown(f"**Gerekçe:** EC değeri ({ec_value:.2f}), {hedef_bitki} için tanımlanan sınırı ({max_ec_siniri}) aştı. Kökleri korumak için sadece saf su verilmeli.")

elif temp < min_sicaklik:
    st.warning("⏸️ SİSTEM DURDURULDU: DÜŞÜK SICAKLIK STRESİ.")
    st.markdown(f"**Gerekçe:** Hava sıcaklığı ({temp}°C), bitkinin biyolojik minimum sıcaklığının ({min_sicaklik}°C) altında. Bitki suyu çekemez, sulama kök çürüklüğüne yol açar.")

elif tension < 15 or moisture > 45:
    st.warning("⏸️ SİSTEM BEKLEMEDE: TOPRAK SUYA DOYGUN.")
    st.markdown("**Gerekçe:** Yeraltı sensörleri tarla kapasitesine ulaşıldığını doğruladı. Kök boğulmasını önlemek için vana kapalı.")

elif vpd > vpd_max_siniri or tension > max_tansiyon_siniri * 0.8:
    st.success("✅ SİSTEM AKTİF: OPTİMUM SULAMA BAŞLATILDI.")
    st.markdown(f"**Gerekçe:** {hedef_bitki} stres sınırlarına ulaştı. Kc çarpanı ({kc_katsayisi}) kullanılarak {kok_derinligi} cm derinliğe kadar su iletimi başlatıldı.")

else:
    st.info("ℹ️ SİSTEM İZLEMEDE: HER ŞEY NORMAL.")
    st.markdown("**Gerekçe:** Mevcut tüm parametreler manuel olarak girilen optimum aralıkta seyrediyor.")