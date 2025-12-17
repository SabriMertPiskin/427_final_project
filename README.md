# Ethereum On-Chain Address Classifier & Behavioral Analysis

## Project Overview
This project is a quantitative analysis tool designed to classify Ethereum addresses based on their transaction behavior over the last 24 hours. By leveraging **Google BigQuery** for server-side aggregation and **Python** for statistical analysis, it distinguishes between "Whales", "High-Frequency Bots", and "Casual Users" without relying on expensive RPC nodes.

![Analysis Result](data/eth_behavior_plot.png)

## Architecture & Tech Stack

* **Data Source:** Google BigQuery Public Datasets (`crypto_ethereum`).
* **ETL Strategy:** * **Extract:** SQL query optimized with `block_timestamp` partition pruning to minimize cost.
    * **Transform:** Server-side aggregation (joining `transactions` with `contracts`) to reduce data transfer.
    * **Load:** Fetched into Pandas DataFrame for local analysis.
* **Classification Logic:** Statistical quantile analysis (Top 1% / Top 10%) rather than hardcoded thresholds to adapt to market volatility.

## Methodology (The Quant Approach)

Instead of using magic numbers (e.g., "Volume > 10 ETH"), this project uses dynamic percentiles ($Q_{0.99}$) to label addresses:

1.  **Whale:** Volume > $99^{th}$ Percentile ($Q_{0.99}$)
2.  **High-Frequency Bot:** Tx Count > $99^{th}$ Percentile AND Volume < $Q_{99}$
3.  **Active Trader:** Volume > $90^{th}$ Percentile ($Q_{0.90}$)
4.  **Casual User:** The remaining population.

*Note: The vertical striations observed on the left side of the Log-Log plot represent the discrete nature of transaction counts (integer values) in low-frequency users.*

## 🛠 Installation & Usage

### 1. Prerequisites
* Python 3.10+
* Google Cloud Platform Account (Service Account Key required)

### 2. Setup
```bash
# Clone the repo
git clone [https://github.com/YOUR_USERNAME/eth-address-classifier.git](https://github.com/YOUR_USERNAME/eth-address-classifier.git)

# Install dependencies
pip install pandas google-cloud-bigquery matplotlib seaborn db-dtypes

# Authentication
# Place your 'credentials.json' in the root directory.
# Step 1: Fetch data from BigQuery (ETL)
python main.py

# Step 2: Perform Statistical Labeling & Plotting
python analysis.py