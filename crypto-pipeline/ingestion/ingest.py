import requests, boto3, pandas as pd, os
from datetime import datetime, timezone
from tenacity import retry, stop_after_attempt, wait_fixed

#Reads passwords from environment variables, with defaults for local testing

MINIO_URL = os.getenv("MINIO_ENDPOINT", "http://minio:9000")
MINIO_KEY = os.getenv("MINIO_KEY",      "minioadmin")
MINIO_SEC = os.getenv("MINIO_SECRET",   "minioadmin")
BUCKET = "datalake"

#If CoinGecko API fails, retry up to 3 times with a 10 second wait between attempts

@retry(stop=stop_after_attempt(3), wait=wait_fixed(10))
def fetch_prices() -> pd.DataFrame:
    url     = "https://api.coingecko.com/api/v3/coins/markets"
    params  = {"vs_currency": "usd",
                "ids": "bitcoin,ethereum,solana",
                "sparkline": "false"}
    r = requests.get(url, params=params, timeout=15) #Visits the CoinGecko website and retrieves the current prices of Bitcoin, Ethereum, and Solana in USD.
    r.raise_for_status()
    df = pd.DataFrame(r.json())
    return df[["id", "symbol", "current_price", "market_cap", "total_volume", "price_change_percentage_24h"]]

def write_to_lake(df: pd.DataFrame):
    s3 = boto3.client("s3", 
                      endpoint_url              = MINIO_URL, 
                      aws_access_key_id         = MINIO_KEY, 
                      aws_secret_access_key     = MINIO_SEC)
    ts = datetime.now(timezone.utc)
    key = f"raw/prices/dt={ts.date()}/prices_{ts.isoformat()}.parquet"
    local_path = "/tmp/batch.parquet"
    df.to_parquet(local_path, index=False)
    s3.upload_file(local_path, BUCKET, key)
    print(f"[OK] wrote {len(df)} records to s3://{BUCKET}/{key}")

if __name__ == "__main__":
    df = fetch_prices()
    write_to_lake(df)