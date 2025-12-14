"""郵便番号インポーターのメインスクリプト"""

import argparse
import sys
from pathlib import Path

from src.downloader import PostalCodeDownloader
from src.parser import PostalCodeParser
from src.uploader import PostalCodeUploader


def main():
    """メイン処理"""
    parser = argparse.ArgumentParser(
        description="日本郵便の郵便番号CSVをダウンロード・パース・APIアップロード"
    )

    parser.add_argument(
        "--download",
        action="store_true",
        help="郵便番号CSVをダウンロード",
    )

    parser.add_argument(
        "--parse",
        action="store_true",
        help="CSVファイルをパース",
    )

    parser.add_argument(
        "--upload",
        action="store_true",
        help="APIにアップロード",
    )

    parser.add_argument(
        "--all",
        action="store_true",
        help="ダウンロード・パース・アップロードを全て実行",
    )

    parser.add_argument(
        "--csv-path",
        type=str,
        help="CSVファイルのパス (--parseまたは--uploadを使用する場合)",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="処理する最大行数 (テスト用)",
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=1000,
        help="アップロード時のバッチサイズ (デフォルト: 1000)",
    )

    parser.add_argument(
        "--api-url",
        type=str,
        help="APIのベースURL (デフォルト: 環境変数 API_BASE_URL)",
    )

    parser.add_argument(
        "--username",
        type=str,
        help="Basic認証のユーザー名 (デフォルト: 環境変数 API_USERNAME)",
    )

    parser.add_argument(
        "--password",
        type=str,
        help="Basic認証のパスワード (デフォルト: 環境変数 API_PASSWORD)",
    )

    args = parser.parse_args()

    # 引数チェック
    if not any([args.download, args.parse, args.upload, args.all]):
        parser.print_help()
        print("\nエラー: --download, --parse, --upload, --all のいずれかを指定してください")
        sys.exit(1)

    csv_path = None

    try:
        # ダウンロード処理
        if args.download or args.all:
            print("=" * 60)
            print("郵便番号CSVダウンロード")
            print("=" * 60)
            downloader = PostalCodeDownloader()
            csv_path = downloader.download_and_extract()
            print()

        # パース処理
        postal_data_list = None
        if args.parse or args.upload or args.all:
            if csv_path is None:
                if args.csv_path:
                    csv_path = Path(args.csv_path)
                else:
                    # デフォルトのCSVパス
                    csv_path = Path("csv_data/KEN_ALL.CSV")

            if not csv_path.exists():
                print(f"エラー: CSVファイルが見つかりません: {csv_path}")
                sys.exit(1)

            print("=" * 60)
            print("CSVパース")
            print("=" * 60)
            parser_obj = PostalCodeParser(csv_path)
            postal_data_list = parser_obj.parse_to_list(limit=args.limit)
            print(f"パース完了: {len(postal_data_list)}件")
            print()

        # アップロード処理
        if args.upload or args.all:
            if postal_data_list is None:
                print("エラー: パース済みデータがありません")
                sys.exit(1)

            print("=" * 60)
            print("API一括アップロード")
            print("=" * 60)
            with PostalCodeUploader(
                api_base_url=args.api_url,
                username=args.username,
                password=args.password,
            ) as uploader:
                result = uploader.upload_bulk(
                    postal_data_list, batch_size=args.batch_size
                )

            print()
            print("=" * 60)
            print("アップロード結果")
            print("=" * 60)
            print(f"総件数: {result['total_count']}")
            print(f"成功: {result['uploaded_count']}")
            print(f"失敗: {result['failed_count']}")
            print(f"バッチ数: {result['batches']}")

        print()
        print("処理が完了しました！")

    except KeyboardInterrupt:
        print("\n\n処理が中断されました")
        sys.exit(1)
    except Exception as e:
        print(f"\nエラーが発生しました: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
