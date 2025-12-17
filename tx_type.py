import pandas as pd


df = pd.read_csv("data/eth_last_24h.csv")

# 1. Sayısal Dağılım
type_counts = df['address_type'].value_counts()
type_ratios = df['address_type'].value_counts(normalize=True) * 100

print("\n--- Ethereum Ağ Kompozisyonu (Son 24s) ---")
print(f"Toplam Etkileşime Girilen Adres: {len(df)}")
print("-" * 40)
print(f"EOA (Normal Cüzdanlar): {type_counts.get('EOA', 0)} (%{type_ratios.get('EOA', 0):.2f})")
print(f"Smart Contracts (Kontratlar): {type_counts.get('Smart Contract', 0)} (%{type_ratios.get('Smart Contract', 0):.2f})")
print("-" * 40)

# 2. Hacimsel Dağılım (Para nereye gidiyor?)
# Hacim verisini sayıya çevirelim (Hata önleme)
df['total_volume'] = pd.to_numeric(df['total_volume'], errors='coerce').fillna(0)

vol_stats = df.groupby('address_type')['total_volume'].sum()
total_vol = vol_stats.sum()

print("\n--- Hacim Akışı (Volume Flow) ---")
print(f"EOA'lara Giden: {vol_stats.get('EOA', 0):.2f} ETH (%{(vol_stats.get('EOA', 0)/total_vol)*100:.2f})")
print(f"Kontratlara Giden: {vol_stats.get('Smart Contract', 0):.2f} ETH (%{(vol_stats.get('Smart Contract', 0)/total_vol)*100:.2f})")