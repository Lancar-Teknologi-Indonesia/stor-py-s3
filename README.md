# stor-py-s3

Python examples for the [Stor Files](https://stor.co.id) S3-compatible API using boto3.

## Setup

```bash
pip install boto3
```

Set your credentials as environment variables:

```bash
export STOR_S3_ACCESS_KEY="your-access-key"
export STOR_S3_SECRET_KEY="your-secret-key"
```

You can generate S3 keys from your [Stor Files dashboard](https://stor.co.id/s3-keys).

## Examples

| File | Description |
|------|-------------|
| `examples/basic.py` | PutObject, GetObject, HeadObject, DeleteObject |
| `examples/multipart.py` | Multipart upload for large files (>5MB) |
| `examples/range_request.py` | Streaming with Range requests (video/audio) |
| `examples/full_test.py` | Full test suite — all operations |

## Run

```bash
# Basic operations
python examples/basic.py

# Multipart upload
python examples/multipart.py

# Full test suite
python examples/full_test.py
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `STOR_S3_ACCESS_KEY` | — | Your S3 access key (starts with `STOR`) |
| `STOR_S3_SECRET_KEY` | — | Your S3 secret key |
| `STOR_S3_ENDPOINT` | `https://upload.stor.co.id` | S3 endpoint URL |
| `STOR_S3_BUCKET` | `files` | Bucket name |

## Documentation

Full S3 API documentation: [stor.co.id/docs/s3-api](https://stor.co.id/docs/s3-api)

## License

MIT
