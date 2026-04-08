"""
Cloudflare R2 storage integration (S3-compatible).

Handles upload/download of wine photos and labels.
Falls back to local filesystem when R2 is not configured.
All keys are prefixed with macave/ to namespace within a shared bucket.

Config via environment variables:
    R2_ACCOUNT_ID       Cloudflare account ID
    R2_ACCESS_KEY_ID    R2 API token access key
    R2_SECRET_ACCESS_KEY R2 API token secret
    R2_BUCKET_NAME      Bucket name (default: hygiene-ai)
"""
import os

R2_ACCOUNT_ID = os.environ.get('R2_ACCOUNT_ID', '')
R2_ACCESS_KEY_ID = os.environ.get('R2_ACCESS_KEY_ID', '')
R2_SECRET_ACCESS_KEY = os.environ.get('R2_SECRET_ACCESS_KEY', '')
R2_BUCKET_NAME = os.environ.get('R2_BUCKET_NAME', 'hygiene-ai')
R2_ENDPOINT = f'https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com' if R2_ACCOUNT_ID else ''

_client = None


def is_cloud_enabled():
    return bool(R2_ACCOUNT_ID and R2_ACCESS_KEY_ID and R2_SECRET_ACCESS_KEY)


def _get_client():
    global _client
    if _client is not None:
        return _client
    if not is_cloud_enabled():
        return None
    import boto3
    _client = boto3.client(
        's3',
        endpoint_url=R2_ENDPOINT,
        aws_access_key_id=R2_ACCESS_KEY_ID,
        aws_secret_access_key=R2_SECRET_ACCESS_KEY,
        region_name='auto',
    )
    return _client


def upload_bytes(data: bytes, key: str, content_type: str = 'image/jpeg') -> str:
    client = _get_client()
    if client is None:
        return _local_save(data, key)
    try:
        client.put_object(
            Bucket=R2_BUCKET_NAME, Key=key,
            Body=data, ContentType=content_type,
        )
        return f'r2://{key}'
    except Exception as e:
        print(f"R2 upload error: {e}, falling back to local")
        return _local_save(data, key)


def download_bytes(key: str) -> bytes:
    if key.startswith('r2://'):
        r2_key = key[5:]
        client = _get_client()
        if client:
            try:
                response = client.get_object(Bucket=R2_BUCKET_NAME, Key=r2_key)
                return response['Body'].read()
            except Exception as e:
                print(f"R2 download error: {e}")
                return b''
        return b''
    full_path = _to_local_path(key)
    if os.path.exists(full_path):
        with open(full_path, 'rb') as f:
            return f.read()
    return b''


def get_url(key: str) -> str:
    if key.startswith('r2://'):
        r2_key = key[5:]
        return f'/wine_image/{r2_key}'
    if key.startswith('wine_photos/'):
        filename = key.replace('wine_photos/', '', 1)
        return f'/wine_image/{filename}'
    return f'/wine_image/{key}'


def delete_file(key: str):
    if key.startswith('r2://'):
        r2_key = key[5:]
        client = _get_client()
        if client:
            try:
                client.delete_object(Bucket=R2_BUCKET_NAME, Key=r2_key)
            except Exception:
                pass
        return
    full_path = _to_local_path(key)
    if os.path.exists(full_path):
        os.remove(full_path)


def list_files(prefix: str = '') -> list:
    client = _get_client()
    if client:
        try:
            response = client.list_objects_v2(Bucket=R2_BUCKET_NAME, Prefix=prefix)
            return [obj['Key'] for obj in response.get('Contents', [])]
        except Exception:
            return []
    local_dir = os.path.join(os.path.dirname(__file__), 'wine_photos', prefix)
    if os.path.isdir(local_dir):
        return [os.path.join(prefix, f) for f in os.listdir(local_dir)]
    return []


def _local_save(data: bytes, key: str) -> str:
    full_path = _to_local_path(key)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, 'wb') as f:
        f.write(data)
    return key


def _to_local_path(key: str) -> str:
    if key.startswith('wine_photos/'):
        return os.path.join(os.path.dirname(__file__), key)
    return os.path.join(os.path.dirname(__file__), 'wine_photos', key)
