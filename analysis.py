import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# CSV'den veriyi oku
FILE_PATH = "data/eth_last_24h.csv"

def analyze_and_label():
    print(f"📂 Veri okunuyor: {FILE_PATH}...")
    try:
        df = pd.read_csv(FILE_PATH)
    except FileNotFoundError:
        print("❌ HATA: CSV dosyası bulunamadı. Önce main.py çalıştırılmalı.")
        return

    # Veri Tipi Dönüşümleri (Garanti olsun)
    df['total_volume'] = pd.to_numeric(df['total_volume'], errors='coerce').fillna(0)
    df['tx_count'] = pd.to_numeric(df['tx_count'], errors='coerce').fillna(0)

    # --- FİLTRELEME ---
    # Sadece EOA (Kullanıcı) adreslerine odaklanalım. 
    # Kontratların davranışı farklıdır (otomatiktir), onları analiz dışı bırakıyoruz.
    users_df = df[df['address_type'] == 'EOA'].copy()
    
    if users_df.empty:
        print("⚠️ HATA: Hiç EOA adresi bulunamadı. Veri setini kontrol et.")
        return

    print(f"🔍 Analiz edilen Tekil Kullanıcı (EOA) Sayısı: {len(users_df)}")

    # --- İSTATİSTİKSEL EŞİK DEĞERLERİ (QUANTİLES) ---
    # Quant mantığı: Verinin dağılımına göre sınırları belirle.
    
    # Hacim (Volume) için 99. ve 90. yüzdelik dilim
    vol_99 = users_df['total_volume'].quantile(0.99)
    vol_90 = users_df['total_volume'].quantile(0.90)
    
    # İşlem Sayısı (Frequency) için 99. yüzdelik dilim
    tx_99 = users_df['tx_count'].quantile(0.99)

    print("\n📊 İstatistiksel Eşikler (Son 24 Saat):")
    print(f"   🔹 Whale (Balina) Sınırı (Vol > Top %1): {vol_99:.2f} ETH")
    print(f"   🔹 Active Trader Sınırı (Vol > Top %10): {vol_90:.2f} ETH")
    print(f"   🔹 High-Freq Bot Sınırı (Tx > Top %1): {tx_99:.0f} işlem")

    # --- ETİKETLEME MANTIĞI ---
    conditions = [
        # 1. WHALE: Hacmi çok yüksek olanlar (İşlem sayısı az olsa bile)
        (users_df['total_volume'] >= vol_99),
        
        # 2. HIGH-FREQ BOT: İşlem sayısı çok yüksek ama hacmi "Balina" değil
        (users_df['tx_count'] >= tx_99) & (users_df['total_volume'] < vol_99),
        
        # 3. ACTIVE TRADER: Hacmi ortalamanın üstünde
        (users_df['total_volume'] >= vol_90),
    ]
    
    choices = ['Whale 🐋', 'High-Freq Bot 🤖', 'Active Trader 📈']
    
    # Varsayılan: Casual User (Sıradan Kullanıcı)
    users_df['label'] = np.select(conditions, choices, default='Casual User')

    # --- SONUÇLARI GÖSTER ---
    print("\n🏷️  Sınıflandırma Sonuçları:")
    print(users_df['label'].value_counts())

    # --- GÖRSELLEŞTİRME (LOG-LOG PLOT) ---
    # Finansal verilerde Logaritmik ölçek şarttır. Yoksa küçük veriler görünmez.
    plot_clusters(users_df)
    
    return users_df

def plot_clusters(df):
    # Emojileri temizle ve renk paletini ayarla
    clean_labels = {
        'Whale 🐋': 'High Volume (Whale)',
        'High-Freq Bot 🤖': 'High Frequency (Bot)',
        'Active Trader 📈': 'Active Trader',
        'Casual User': 'Casual User'
    }
    df['label_clean'] = df['label'].map(clean_labels).fillna(df['label'])

    plt.figure(figsize=(14, 9))
    
    # Scatter Plot (Daha profesyonel renkler)
    # alpha=0.5 yoğunluğu görmek için önemlidir
    sns.scatterplot(
        data=df, 
        x='tx_count', 
        y='total_volume', 
        hue='label_clean', 
        palette='deep', 
        style='label_clean',
        alpha=0.5,
        s=40 
    )

    # Logaritmik ölçekler
    plt.xscale('log')
    plt.yscale('log')
    
    # Eşik Değer Çizgileri (Referanslar)
    vol_99 = df['total_volume'].quantile(0.99)
    tx_99 = df['tx_count'].quantile(0.99)
    
    plt.axhline(y=vol_99, color='r', linestyle='--', alpha=0.5, label=f'Top 1% Vol ({vol_99:.2f} ETH)')
    plt.axvline(x=tx_99, color='g', linestyle='--', alpha=0.5, label=f'Top 1% Tx ({tx_99:.0f} tx)')

    # En büyük Balinayı İşaretle (Annotation)
    max_vol_user = df.loc[df['total_volume'].idxmax()]
    plt.annotate(
        f"Top Whale\n{max_vol_user['total_volume']:.0f} ETH",
        xy=(max_vol_user['tx_count'], max_vol_user['total_volume']),
        xytext=(max_vol_user['tx_count'] * 0.5, max_vol_user['total_volume'] * 0.5),
        arrowprops=dict(facecolor='black', shrink=0.05),
        fontsize=10,
        fontweight='bold'
    )

    # Başlık ve Eksenler
    plt.title('Ethereum Address Classification & Behavior Analysis (Last 24h)', fontsize=16, fontweight='bold')
    plt.xlabel('Daily Transaction Count (Log Scale)', fontsize=12)
    plt.ylabel('Total Volume Sent in ETH (Log Scale)', fontsize=12)
    plt.legend(loc='upper left', bbox_to_anchor=(1, 1))
    plt.grid(True, which="major", ls="-", alpha=0.2)
    
    plt.tight_layout()
    
    # Grafiği Kaydet (Raporlama için)
    plt.savefig("data/eth_behavior_plot.png", dpi=300)
    print("\n📈 Grafik 'data/eth_behavior_plot.png' olarak kaydedildi ve açılıyor...")
    plt.show()
    
if __name__ == "__main__":
    labeled_df = analyze_and_label()