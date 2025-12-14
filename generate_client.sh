#!/bin/bash
# DevContainer内で実行する場合、ホストのパスを動的に取得
# Docker volumeのマウント情報から実際のホストパスを取得

CONTAINER_ID=$(basename $(cat /proc/1/cpuset))
HOST_PATH=$(docker inspect -f '{{ range .Mounts }}{{ if eq .Destination "/workspace" }}{{ .Source }}{{ end }}{{ end }}' $CONTAINER_ID 2>/dev/null)

# ホストパスが取得できない場合は、hostnameから取得を試みる
if [ -z "$HOST_PATH" ]; then
    CONTAINER_ID=$(hostname)
    HOST_PATH=$(docker inspect -f '{{ range .Mounts }}{{ if eq .Destination "/workspace" }}{{ .Source }}{{ end }}{{ end }}' $CONTAINER_ID)
fi

docker run --rm \
    -v "${HOST_PATH}:/local" \
    openapitools/openapi-generator-cli:latest generate \
    -i /local/openapi/openapi.yaml \
    -g python \
    -o /local/generated/postal_api_client \
    --package-name postal_api_client

# 生成成功後、自動でインストール
if [ $? -eq 0 ]; then
    echo "クライアントコードの生成に成功しました。インストールを開始します..."
    uv pip install --system -e generated/postal_api_client
    echo "クライアントコードのインストール完了！"
else
    echo "クライアントコードの生成に失敗しました。"
    exit 1
fi
