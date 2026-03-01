#!/usr/bin/env python3
"""
Stor Files S3 API — Full Test Suite (Python/boto3)

Tests all S3 operations: Put, Head, Get, Range, Copy, List, Multipart, Delete

Usage:
    export STOR_S3_ACCESS_KEY="your-access-key"
    export STOR_S3_SECRET_KEY="your-secret-key"
    python examples/full_test.py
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

passed = 0
failed = 0


def ok(name):
    global passed
    passed += 1
    print(f"  [PASS] {name}")


def fail(name, err):
    global failed
    failed += 1
    print(f"  [FAIL] {name}: {err}")


TEST_KEY = "test/boto3-test.txt"
COPY_KEY = "test/boto3-copy.txt"
content = b"Hello from boto3 full test! " + os.urandom(64)

# 1. PutObject
print("\n1. PutObject")
try:
    s3.put_object(Bucket=BUCKET, Key=TEST_KEY, Body=content, ContentType="text/plain")
    ok("PutObject")
except Exception as e:
    fail("PutObject", e)

# 2. HeadObject
print("\n2. HeadObject")
try:
    head = s3.head_object(Bucket=BUCKET, Key=TEST_KEY)
    if head["ContentLength"] == len(content):
        ok(f"HeadObject (size={head['ContentLength']})")
    else:
        fail("HeadObject", f"size {head['ContentLength']} != {len(content)}")
except Exception as e:
    fail("HeadObject", e)

# 3. GetObject
print("\n3. GetObject")
try:
    resp = s3.get_object(Bucket=BUCKET, Key=TEST_KEY)
    body = resp["Body"].read()
    if body == content:
        ok("GetObject content matches")
    else:
        fail("GetObject", f"content mismatch ({len(body)} bytes)")
except Exception as e:
    fail("GetObject", e)

# 4. Range request
print("\n4. GetObject (Range)")
try:
    resp = s3.get_object(Bucket=BUCKET, Key=TEST_KEY, Range="bytes=0-9")
    partial = resp["Body"].read()
    if partial == content[:10]:
        ok(f"Range request ({len(partial)} bytes)")
    else:
        fail("Range request", "content mismatch")
except Exception as e:
    fail("Range request", e)

# 5. CopyObject
print("\n5. CopyObject")
try:
    s3.copy_object(
        Bucket=BUCKET, CopySource=f"{BUCKET}/{TEST_KEY}", Key=COPY_KEY
    )
    head = s3.head_object(Bucket=BUCKET, Key=COPY_KEY)
    if head["ContentLength"] == len(content):
        ok("CopyObject")
    else:
        fail("CopyObject", "size mismatch")
except Exception as e:
    fail("CopyObject", e)

# 6. ListObjectsV2
print("\n6. ListObjectsV2")
try:
    resp = s3.list_objects_v2(Bucket=BUCKET, Prefix="test/", MaxKeys=10)
    keys = [o["Key"] for o in resp.get("Contents", [])]
    if TEST_KEY in keys:
        ok(f"ListObjectsV2 ({len(keys)} objects)")
    else:
        fail("ListObjectsV2", f"{TEST_KEY} not in results")
except Exception as e:
    fail("ListObjectsV2", e)

# 7. Multipart upload
print("\n7. Multipart Upload")
MULTI_KEY = "test/boto3-multipart.bin"
try:
    part_size = 5 * 1024 * 1024
    total_size = 11 * 1024 * 1024
    multi_data = os.urandom(total_size)

    mp = s3.create_multipart_upload(
        Bucket=BUCKET, Key=MULTI_KEY, ContentType="application/octet-stream"
    )
    upload_id = mp["UploadId"]

    parts = []
    for i in range(0, total_size, part_size):
        chunk = multi_data[i : min(i + part_size, total_size)]
        part_num = i // part_size + 1
        resp = s3.upload_part(
            Bucket=BUCKET,
            Key=MULTI_KEY,
            UploadId=upload_id,
            PartNumber=part_num,
            Body=chunk,
        )
        parts.append({"ETag": resp["ETag"], "PartNumber": part_num})

    s3.complete_multipart_upload(
        Bucket=BUCKET,
        Key=MULTI_KEY,
        UploadId=upload_id,
        MultipartUpload={"Parts": parts},
    )

    head = s3.head_object(Bucket=BUCKET, Key=MULTI_KEY)
    if head["ContentLength"] == total_size:
        ok(f"Multipart ({total_size // (1024*1024)}MB, {len(parts)} parts)")
    else:
        fail("Multipart", f"size {head['ContentLength']} != {total_size}")

    s3.delete_object(Bucket=BUCKET, Key=MULTI_KEY)
except Exception as e:
    fail("Multipart", e)

# 8. Cleanup
print("\n8. DeleteObject (cleanup)")
for key in [TEST_KEY, COPY_KEY]:
    try:
        s3.delete_object(Bucket=BUCKET, Key=key)
        ok(f"Deleted {key}")
    except Exception as e:
        fail(f"Delete {key}", e)

# Summary
print(f"\n{'=' * 40}")
print(f"  PASSED: {passed}")
print(f"  FAILED: {failed}")
print(f"{'=' * 40}")
exit(1 if failed > 0 else 0)
