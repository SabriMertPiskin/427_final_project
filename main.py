import os
import pandas as pd
from google.cloud import bigquery
from google.oauth2 import service_account

# --- AYARLAR ---
KEY_PATH = "credentials.json"
COST_LIMIT_GB = 15.0  # Eğer sorgu 15 GB'tan fazla veri okuyacaksa iptal et

def get_client():
    if not os.path.exists(KEY_PATH):
        raise FileNotFoundError(f"HATA: {KEY_PATH} dosyası bulunamadı!")
    credentials = service_account.Credentials.from_service_account_file(KEY_PATH)
    return bigquery.Client(credentials=credentials, project=credentials.project_id)

def fetch_ethereum_data():
    client = get_client()

    # --- OPTİMİZE EDİLMİŞ SQL SORGUSU ---
    # Partition Pruning (block_timestamp) kullanarak maliyeti düşürüyoruz.
    # Logic: 
    # 1. Son 24 saatteki işlemleri al.
    # 2. Alıcı (Receiver) adresleri Contracts tablosuyla eşleştir (Sadece o gün aktif olanlar).
    # 3. Gönderici (Sender) zaten EOA'dır, onları doğrudan özetle.
    
    query = """
    WITH raw_txs AS (
        SELECT
            from_address,
            to_address,
            -- Wei to Ether conversion (Precision loss is acceptable for classification)
            SAFE_DIVIDE(CAST(value AS NUMERIC), 1e18) AS value_eth,
            block_timestamp
        FROM
            `bigquery-public-data.crypto_ethereum.transactions`
        WHERE
            -- PARTITION FILTER: Bu satır hayati önem taşıyor!
            block_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
    ),

    -- Alıcıların kontrat olup olmadığını kontrol et
    contract_check AS (
        SELECT
            t.to_address,
            TRUE AS is_contract
        FROM
            raw_txs t
        INNER JOIN
            `bigquery-public-data.crypto_ethereum.contracts` c
        ON
            t.to_address = c.address
        GROUP BY 
            t.to_address
    ),

    -- Gönderici İstatistikleri (Senders are always EOA)
    sender_stats AS (
        SELECT
            from_address AS address,
            COUNT(*) as tx_count,
            SUM(value_eth) as total_volume,
            'EOA' as address_type
        FROM
            raw_txs
        GROUP BY
            from_address
    ),

    -- Alıcı İstatistikleri
    receiver_stats AS (
        SELECT
            t.to_address AS address,
            COUNT(*) as tx_count,
            SUM(t.value_eth) as total_volume,
            CASE 
                WHEN c.is_contract IS TRUE THEN 'Smart Contract'
                ELSE 'EOA' 
            END as address_type
        FROM
            raw_txs t
        LEFT JOIN
            contract_check c ON t.to_address = c.to_address
        WHERE 
            t.to_address IS NOT NULL
        GROUP BY
            t.to_address, c.is_contract
    )

    -- Sonuçları Birleştir
    SELECT * FROM sender_stats
    UNION ALL
    SELECT * FROM receiver_stats
    """

    print("Sorgu maliyeti hesaplanıyor (Dry Run)...")
    
    # DRY RUN CONFIG
    job_config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
    query_job = client.query(query, job_config=job_config)
    
    bytes_processed = query_job.total_bytes_processed
    gb_processed = bytes_processed / (1024 ** 3)
    
    print(f"Tahmini İşlem Hacmi: {gb_processed:.2f} GB")

    if gb_processed > COST_LIMIT_GB:
        print(f"DİKKAT: Sorgu limiti aşıldı ({COST_LIMIT_GB} GB). İşlem durduruluyor.")
        return None

    print("Maliyet uygun. Veri çekiliyor (Bu biraz sürebilir)...")
    
    # GERÇEK SORGU
    df = client.query(query).to_dataframe()
    return df

if __name__ == "__main__":
    df = fetch_ethereum_data()
    
    if df is not None and not df.empty:
        print(f"\n Veri başarıyla çekildi! Satır Sayısı: {len(df)}")
        print("\n--- İlk 5 Satır ---")
        print(df.head())
        
        # Veriyi kaybetmemek için CSV'ye atalım (Checkpoint)
        df.to_csv("data/eth_last_24h.csv", index=False)
        print("\n Veri 'data/eth_last_24h.csv' olarak kaydedildi.")
    else:
        print(" Veri boş veya bir hata oluştu.")