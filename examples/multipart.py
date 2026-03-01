#!/usr/bin/env python3
"""
Stor Files S3 API — Multipart Upload (Python/boto3)

Demonstrates uploading large files using multipart upload (>5MB).
Parts must be at least 5MB (except the last part).

Usage:
    export STOR_S3_ACCESS_KEY="your-access-key"
    export STOR_S3_SECRET_KEY="your-secret-key"
    python examples/multipart.py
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

KEY = "example/multipart-test.bin"
PART_SIZE = 5 * 1024 * 1024  # 5MB minimum
TOTAL_SIZE = 11 * 1024 * 1024  # 11MB (3 parts: 5+5+1)

print(f"Uploading {TOTAL_SIZE // (1024*1024)}MB file in parts...\n")

# Generate random data
data = os.urandom(TOTAL_SIZE)

# 1. Create multipart upload
print("1. CreateMultipartUpload...")
mp = s3.create_multipart_upload(
    Bucket=BUCKET, Key=KEY, ContentType="application/octet-stream"
)
upload_id = mp["UploadId"]
print(f"   UploadId: {upload_id}")

# 2. Upload parts
print("\n2. Uploading parts...")
parts = []
part_num = 1
offset = 0

while offset < TOTAL_SIZE:
    end = min(offset + PART_SIZE, TOTAL_SIZE)
    chunk = data[offset:end]

    resp = s3.upload_part(
        Bucket=BUCKET,
        Key=KEY,
        UploadId=upload_id,
        PartNumber=part_num,
        Body=chunk,
    )

    parts.append({"ETag": resp["ETag"], "PartNumber": part_num})
    print(f"   Part {part_num}: {len(chunk) // (1024*1024)}MB, ETag: {resp['ETag']}")

    offset = end
    part_num += 1

# 3. Complete
print("\n3. CompleteMultipartUpload...")
s3.complete_multipart_upload(
    Bucket=BUCKET,
    Key=KEY,
    UploadId=upload_id,
    MultipartUpload={"Parts": parts},
)

# 4. Verify
head = s3.head_object(Bucket=BUCKET, Key=KEY)
print(f"   Final size: {head['ContentLength']} bytes")
print(f"   Match: {head['ContentLength'] == TOTAL_SIZE}")

# 5. Cleanup
s3.delete_object(Bucket=BUCKET, Key=KEY)
print("\n4. Cleaned up test file")
print("\nMultipart upload completed successfully!")
