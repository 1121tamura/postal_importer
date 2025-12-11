FROM python:3.12-slim

# 作業ディレクトリを設定
WORKDIR /app

# Pythonの出力をバッファリングしない
ENV PYTHONUNBUFFERED=1

# pyproject.tomlをコピーして依存パッケージをインストール
COPY pyproject.toml ./

# 開発モードでインストールするため、srcディレクトリを作成
RUN mkdir -p src && \
    touch src/__init__.py && \
    pip install --no-cache-dir -e .

# デフォルトコマンド
CMD ["python", "-m", "src.main"]
