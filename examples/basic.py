#!/usr/bin/env python3
"""
Stor Files S3 API — Basic Operations (Python/boto3)

Demonstrates: PutObject, HeadObject, GetObject, DeleteObject

Usage:
    export STOR_S3_ACCESS_KEY="your-access-key"
    export STOR_S3_SECRET_KEY="your-secret-key"
    python examples/basic.py
"""
import os
import boto3

ENDPOINT = os.environ.get("STOR_S3_ENDPOINT", "https://upload.stor.co.id")
BUCKET = os.environ.get("STOR_S3_BUCKET", "files")
ACCESS_KEY = os.environ.get("STOR_S3_ACCESS_KEY", "")
SECRET_KEY = os.environ.get("STOR_S3_SECRET_KEY", "")

if not ACCESS_KEY or not SECRET_KEY:
    print("Set STOR_S3_ACCESS_KEY and STOR_S3_SECRET_KEY env vars")
    exit(1)

s3 = boto3.client(
    "s3",
    endpoint_url=ENDPOINT,
    aws_access_key_id=ACCESS_KEY,
    aws_secret_access_key=SECRET_KEY,
    region_name="auto",
)

KEY = "example/hello.txt"
content = b"Hello from Stor Files S3 API!"

# 1. Upload
print("1. PutObject...")
s3.put_object(Bucket=BUCKET, Key=KEY, Body=content, ContentType="text/plain")
print(f"   Uploaded {KEY}")

# 2. Check metadata
print("\n2. HeadObject...")
head = s3.head_object(Bucket=BUCKET, Key=KEY)
print(f"   Size: {head['ContentLength']} bytes")
print(f"   Type: {head['ContentType']}")
print(f"   ETag: {head['ETag']}")

# 3. Download
print("\n3. GetObject...")
resp = s3.get_object(Bucket=BUCKET, Key=KEY)
body = resp["Body"].read()
print(f"   Content: {body.decode()}")
print(f"   Match: {body == content}")

# 4. Delete
print("\n4. DeleteObject...")
s3.delete_object(Bucket=BUCKET, Key=KEY)
print(f"   Deleted {KEY}")

print("\nAll basic operations completed successfully!")
