import matplotlib.pyplot as plt
import pandas as pd

# Veriyi tekrar yükleyelim (Eğer hafızada yoksa)
df = pd.read_csv("data/eth_last_24h.csv")

# Veri temizliği
df['total_volume'] = pd.to_numeric(df['total_volume'], errors='coerce').fillna(0)

# --- İSTER: ORANSAL GRAFİKLER (Section 7, Item 2) ---

# 1. İşlem Adedi Dağılımı (Activity Distribution)
tx_counts = df['address_type'].value_counts()

# 2. Hacim Dağılımı (Volume Distribution)
vol_stats = df.groupby('address_type')['total_volume'].sum()

# Görselleştirme
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7))

# Grafik 1: Adres Tipleri (Smart Contract vs EOA)
colors = ['#ff9999','#66b3ff']
ax1.pie(tx_counts, labels=tx_counts.index, autopct='%1.1f%%', startangle=90, colors=colors, explode=(0.1, 0))
ax1.set_title('Distribution of Active Addresses (EOA vs Contract)')

# Grafik 2: Para Akışı (Hacim Kimde?)
# Eğer bir taraf çok küçükse (örn %0.1) grafikte görünmez, o yüzden log scale yerine etiketi dışarı alıyoruz.
ax2.pie(vol_stats, labels=vol_stats.index, autopct='%1.1f%%', startangle=90, colors=['#99ff99','#ffcc99'], explode=(0.1, 0))
ax2.set_title('Total ETH Volume Distribution (Flow of Funds)')

plt.suptitle('Ethereum Network Composition Analysis', fontsize=16)
plt.tight_layout()

# Kaydet
plt.savefig("data/eth_network_composition.png")
print("✅ Ağ Kompozisyon Grafiği (Section 7.2) oluşturuldu: data/eth_network_composition.png")
plt.show()