#!/usr/bin/env python3
"""
Stor Files S3 API — Range Requests (Python/boto3)

Demonstrates streaming partial content with Range headers.
Useful for video/audio streaming or resumable downloads.

Usage:
    export STOR_S3_ACCESS_KEY="your-access-key"
    export STOR_S3_SECRET_KEY="your-secret-key"
    python examples/range_request.py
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

KEY = "example/range-test.txt"
content = b"ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"

# Upload test file
print("1. Upload test file...")
s3.put_object(Bucket=BUCKET, Key=KEY, Body=content, ContentType="text/plain")
print(f"   Uploaded {len(content)} bytes")

# Range: first 10 bytes
print("\n2. Range: bytes=0-9 (first 10 bytes)...")
r1 = s3.get_object(Bucket=BUCKET, Key=KEY, Range="bytes=0-9")
p1 = r1["Body"].read()
print(f"   Content-Range: {r1.get('ContentRange', 'N/A')}")
print(f"   Data: {p1.decode()}")

# Range: last 10 bytes
print("\n3. Range: bytes=-10 (last 10 bytes)...")
r2 = s3.get_object(Bucket=BUCKET, Key=KEY, Range="bytes=-10")
p2 = r2["Body"].read()
print(f"   Data: {p2.decode()}")

# Range: middle chunk
print("\n4. Range: bytes=10-19 (middle 10 bytes)...")
r3 = s3.get_object(Bucket=BUCKET, Key=KEY, Range="bytes=10-19")
p3 = r3["Body"].read()
print(f"   Data: {p3.decode()}")

# Cleanup
s3.delete_object(Bucket=BUCKET, Key=KEY)
print("\n5. Cleaned up")
print("\nRange request examples completed!")
