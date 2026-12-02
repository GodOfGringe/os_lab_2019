#!/usr/bin/env bash
set -euo pipefail

tmp=$(mktemp -d)
mnt="$tmp/mount"
cache="$tmp/cache"
key="bonus-${tmp##*/}.bin"
uploaded=0

cleanup() {
    local status=$?
    if mountpoint -q "$mnt"; then
        umount "$mnt" || status=1
    fi
    if (( uploaded )); then
        python3 - "$key" <<'PY' || status=1
import os
import sys
from benchmark.native_s3 import make_client

make_client().delete_object(Bucket=os.environ["S3_BUCKET"], Key=sys.argv[1])
PY
    fi
    if ! mountpoint -q "$mnt"; then
        rm -rf -- "$tmp" || status=1
    fi
    if (( status == 0 )); then
        echo "Тестовый объект удалён, s3fs размонтирован"
    fi
    exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

mkdir "$mnt" "$cache"
umask 077
printf '%s:%s\n' "$AWS_ACCESS_KEY_ID" "$AWS_SECRET_ACCESS_KEY" > "$tmp/passwd"
head -c 16777216 /dev/urandom > "$tmp/source.bin"
python3 -m benchmark.native_s3

mount_s3() {
    s3fs "$S3_BUCKET" "$mnt" \
        -o "passwd_file=$tmp/passwd" \
        -o "url=$S3_ENDPOINT" -o use_path_request_style "$@"
    mountpoint -q "$mnt"
}

mount_s3
uploaded=1
cp -- "$tmp/source.bin" "$mnt/$key"
echo "Записано через s3fs: $key (16 МиБ)"
umount "$mnt"

mount_s3 -o "use_cache=$cache"
python3 - "$tmp/source.bin" "$mnt/$key" "$key" <<'PY'
import hashlib
import os
import sys
from pathlib import Path
from time import perf_counter
from benchmark.native_s3 import make_client

source, mounted, key = sys.argv[1:]
expected = hashlib.sha256(Path(source).read_bytes()).hexdigest()

for label in ("cold", "warm"):
    started = perf_counter()
    data = Path(mounted).read_bytes()
    elapsed_ms = (perf_counter() - started) * 1000
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit(f"SHA-256 не совпал при чтении s3fs ({label})")
    print(f"s3fs {label}: {elapsed_ms:.2f} мс")

response = make_client().get_object(Bucket=os.environ["S3_BUCKET"], Key=key)
with response["Body"] as body:
    actual = hashlib.sha256(body.read()).hexdigest()
print(f"SHA-256 исходника: {expected}")
print(f"SHA-256 через S3 API: {actual}")
if actual != expected:
    raise SystemExit("SHA-256 не совпал")
print("SHA-256 совпал")
PY
