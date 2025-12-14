# postal_importer

日本郵便の郵便番号CSVをダウンロード・パース・APIアップロードするツール

## 機能

- 日本郵便の公式サイトから郵便番号CSVをダウンロード
- CSVファイルをパースして郵便番号データを抽出
- OpenAPI仕様書から自動生成されたAPIクライアントを使用してデータをアップロード

## 必要要件

- Python 3.12以上
- Docker (APIクライアント生成に使用)

## 実行前提条件

このツールを実行する前に、以下のサービスが起動している必要があります:

- **データベース (PostgreSQL/MySQL等)**: 郵便番号データを格納するデータベースが起動していること
- **API サーバー**: 郵便番号データを受け付けるAPIサーバーが起動していること
  - デフォルト: `http://localhost:8000`
  - OpenAPI仕様書 ([openapi.yaml](openapi/openapi.yaml)) に準拠したAPIサーバーが必要

## セットアップ

### 1. 依存パッケージのインストール

```bash
pip install -e .
```

開発用パッケージもインストールする場合:

```bash
pip install -e ".[dev]"
```

### 2. APIクライアントの生成

OpenAPI仕様書からPythonクライアントを自動生成します:

```bash
./generate_client.sh
```

このスクリプトは以下を実行します:
- [openapi.yaml](openapi/openapi.yaml)からPythonクライアントを生成
- 生成されたクライアントを `generated/postal_api_client/` に配置
- 自動的にクライアントをインストール

### 3. 環境変数の設定

`.env.example` をコピーして `.env` を作成し、API設定を記載します:

```bash
cp .env.example .env
```

`.env` の内容を編集:

```bash
# API設定
API_BASE_URL=http://localhost:8000
API_USERNAME=admin
API_PASSWORD=password

# 日本郵便 郵便番号データURL (全国一括)
POSTAL_CODE_URL=https://www.post.japanpost.jp/zipcode/dl/kogaki/zip/ken_all.zip
```

### 環境変数の説明

| 変数名 | 説明 | デフォルト値 |
|--------|------|-------------|
| `API_BASE_URL` | APIサーバーのベースURL | `http://localhost:8000` |
| `API_USERNAME` | Basic認証のユーザー名 | なし |
| `API_PASSWORD` | Basic認証のパスワード | なし |
| `POSTAL_CODE_URL` | 日本郵便の郵便番号データURL | `https://www.post.japanpost.jp/zipcode/dl/kogaki/zip/ken_all.zip` |

## 使い方

### コマンドラインから実行

#### 全ての処理を実行 (ダウンロード・パース・アップロード)

```bash
python -m src.main --all
```

#### ダウンロードのみ

```bash
python -m src.main --download
```

#### パースのみ

```bash
python -m src.main --parse --csv-path csv_data/KEN_ALL.CSV
```

#### アップロードのみ

```bash
python -m src.main --upload --csv-path csv_data/KEN_ALL.CSV
```

#### テスト用 (100件のみ処理)

```bash
python -m src.main --all --limit 100
```

#### バッチサイズを指定

```bash
python -m src.main --all --batch-size 500
```

### Pythonコードから使用

```python
from src.downloader import PostalCodeDownloader
from src.parser import PostalCodeParser
from src.uploader import PostalCodeUploader

# ダウンロード
downloader = PostalCodeDownloader()
csv_path = downloader.download_and_extract()

# パース
parser = PostalCodeParser(csv_path)
postal_data_list = parser.parse_to_list(limit=100)  # limitを指定しない場合は全件

# アップロード
with PostalCodeUploader() as uploader:
    result = uploader.upload_bulk(postal_data_list, batch_size=1000)
    print(f"アップロード完了: {result['uploaded_count']}件")
```

## プロジェクト構成

```
.
├── openapi/
│   └── openapi.yaml              # API仕様書
├── generated/
│   └── postal_api_client/        # 自動生成されたAPIクライアント
├── src/
│   ├── downloader.py             # CSVダウンロード機能
│   ├── parser.py                 # CSVパース機能
│   ├── uploader.py               # API一括投入機能
│   └── main.py                   # メインスクリプト
├── tests/
│   ├── test_downloader.py        # ダウンロード機能のテスト
│   ├── test_parser.py            # パース機能のテスト
│   └── test_uploader.py          # アップロード機能のテスト
├── csv_data/                     # CSVダウンロード先
├── generate_client.sh            # APIクライアント生成スクリプト
├── pyproject.toml                # プロジェクト設定
├── .env.example                  # 環境変数の例
└── README.md                     # このファイル
```

## API仕様

### エンドポイント

#### 郵便番号検索
- **POST** `/api/postal-codes/`
- 郵便番号で住所を検索

#### 郵便番号全件取得
- **GET** `/api/postal-codes/all/`
- 登録済みの全ての郵便番号データを取得

#### 郵便番号一括投入
- **POST** `/api/postal-codes/bulk/`
- 郵便番号データを一括で投入

詳細は [openapi.yaml](openapi/openapi.yaml) を参照してください。

## テスト

テストを実行:

```bash
pytest
```

カバレッジ付きでテスト実行:

```bash
pytest --cov=src --cov-report=html
```

## コードフォーマット

```bash
# blackでフォーマット
black src tests

# isortでimport文を整理
isort src tests

# flake8でコードスタイルチェック
flake8 src tests
```

## トラブルシューティング

### generate_client.sh でエラーが出る場合

DevContainer内で実行している場合、ホストのDockerパスを動的に取得する必要があります。
スクリプトは自動的に対応していますが、うまくいかない場合は以下を試してください:

1. Docker Desktop for Mac/Windowsの設定で、ワークスペースのパスが共有されているか確認
2. npmを使用してローカルにOpenAPI Generatorをインストール:

```bash
npm install @openapitools/openapi-generator-cli -g
openapi-generator-cli generate \
    -i openapi/openapi.yaml \
    -g python \
    -o generated/postal_api_client \
    --package-name postal_api_client
```

### API接続エラーが出る場合

1. `.env` ファイルが正しく設定されているか確認
2. API_BASE_URLがアクセス可能か確認
3. Basic認証の情報が正しいか確認

## ライセンス

このプロジェクトは自由に使用できます。

## 参考

- [日本郵便 - 郵便番号データダウンロード](https://www.post.japanpost.jp/zipcode/download.html)
- [OpenAPI Generator](https://openapi-generator.tech/)
