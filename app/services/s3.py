import boto3, tempfile, os
from botocore.client import Config
from app.core.config import settings
from botocore.exceptions import ClientError

def s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name=settings.s3_region,
        config=Config(signature_version="s3v4"),
    )

def ensure_bucket():
    client = s3_client()
    try:
        client.head_bucket(Bucket=settings.s3_bucket)
    except ClientError:
        client.create_bucket(Bucket=settings.s3_bucket)

def upload_bytes(key: str, data: bytes, mime: str):
    ensure_bucket()
    client = s3_client()
    client.put_object(Bucket=settings.s3_bucket, Key=key, Body=data, ContentType=mime)

def get_bytes(key: str) -> bytes:
    client = s3_client()
    resp = client.get_object(Bucket=settings.s3_bucket, Key=key)
    return resp["Body"].read()

def download_to_temp(key: str) -> str:
    data = get_bytes(key)
    tf = tempfile.NamedTemporaryFile(delete=False)
    tf.write(data)
    tf.flush(); tf.close()
    return tf.name
