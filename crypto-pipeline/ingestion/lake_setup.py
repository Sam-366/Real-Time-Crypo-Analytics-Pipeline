import boto3, os

S3_URL = os.getenv("S3_ENDPOINT", "http://seaweedfs:8333")
S3_KEY = os.getenv("S3_KEY", "local")
S3_SEC = os.getenv("S3_SECRET", "local")
BUCKET = "datalake"
LAYERS = {"raw": "bronze", "silver": "silver", "gold": "gold"}

s3 = boto3.client("s3", endpoint_url=S3_URL,
                  aws_access_key_id=S3_KEY,
                  aws_secret_access_key=S3_SEC,
                  region_name="us-east-1")

for prefix in LAYERS:
    s3.put_object(Bucket=BUCKET, Key=f"{prefix}/.keep", Body=b"")

print(f"Contents of s3://{BUCKET}\n")
paginator = s3.get_paginator("list_objects_v2")
for prefix, name in LAYERS.items():
    files, size = 0, 0
    for page in paginator.paginate(Bucket=BUCKET, Prefix=f"{prefix}/"):
        for obj in page.get("Contents", []):
            if obj["Key"].endswith(".keep"):
                continue
            files += 1
            size += obj["Size"]
    print(f"{name:7} ({prefix + '/':8}) {files:3} files  {size:>8} bytes")
