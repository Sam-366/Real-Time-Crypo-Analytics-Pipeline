import requests, boto3, pandas as pd, os
from datetime import datetime, timezone
from tenacity import retry, stop_after_attempt, wait_fixed

S3_URL = os.getenv("S3_ENDPOINT", "http://seaweedfs:8333")
S3_KEY = os.getenv("S3_KEY", "local")
S3_SEC = os.getenv("S3_SECRET", "local")
BUCKET = "datalake"


def s3_client():
    return boto3.client(
        "s3",
        endpoint_url=S3_URL,
        aws_access_key_id=S3_KEY,
        aws_secret_access_key=S3_SEC,
        region_name="us-east-1",
    )


@retry(stop=stop_after_attempt(12), wait=wait_fixed(5))
def ensure_bucket():
    s3 = s3_client()
    existing = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
    if BUCKET not in existing:
        s3.create_bucket(Bucket=BUCKET)
        print(f"[OK] created bucket '{BUCKET}'")


@retry(stop=stop_after_attempt(3), wait=wait_fixed(10))
def fetch_prices() -> pd.DataFrame:
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {"vs_currency": "usd",
              "ids": "bitcoin,ethereum,solana",
              "sparkline": "false"}
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    df = pd.DataFrame(r.json())
    return df[["id", "symbol", "current_price",
               "market_cap", "total_volume",
               "price_change_percentage_24h"]]


def write_to_lake(df: pd.DataFrame):
    ts = datetime.now(timezone.utc)
    key = f"raw/prices/dt={ts.date()}/{ts.isoformat()}.parquet"
    local = "/tmp/batch.parquet"
    df.to_parquet(local, index=False)
    s3_client().upload_file(local, BUCKET, key)
    print(f"[OK] wrote {len(df)} rows -> s3://{BUCKET}/{key}")


if __name__ == "__main__":
    ensure_bucket()
    write_to_lake(fetch_prices())
