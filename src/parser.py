"""郵便番号CSVパース機能"""

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Optional


@dataclass
class PostalCodeData:
    """郵便番号データ"""

    postal_code: str
    prefecture: str
    city: str
    town: str
    prefecture_kana: str
    city_kana: str
    town_kana: str

    def to_dict(self) -> dict:
        """辞書形式に変換"""
        return {
            "postal_code": self.postal_code,
            "prefecture": self.prefecture,
            "city": self.city,
            "town": self.town,
            "prefecture_kana": self.prefecture_kana,
            "city_kana": self.city_kana,
            "town_kana": self.town_kana,
        }


class PostalCodeParser:
    """郵便番号CSVパーサー"""

    def __init__(self, csv_path: Path):
        """
        Args:
            csv_path: 郵便番号CSVファイルのパス
        """
        self.csv_path = csv_path

    def parse(self, limit: Optional[int] = None) -> Iterator[PostalCodeData]:
        """
        CSVファイルをパースして郵便番号データを返す

        日本郵便の郵便番号CSVフォーマット:
        0: 全国地方公共団体コード (JIS X0401、X0402)
        1: (旧)郵便番号 (5桁)
        2: 郵便番号 (7桁)
        3: 都道府県名カナ
        4: 市区町村名カナ
        5: 町域名カナ
        6: 都道府県名
        7: 市区町村名
        8: 町域名
        9-14: その他フラグ

        Args:
            limit: 読み込む最大行数 (指定しない場合は全行読み込み)

        Yields:
            PostalCodeData: 郵便番号データ
        """
        print(f"CSVファイルをパース中: {self.csv_path}")

        count = 0
        with open(self.csv_path, "r", encoding="shift_jis") as f:
            reader = csv.reader(f)

            for row in reader:
                if limit and count >= limit:
                    break

                if len(row) < 9:
                    # データが不完全な行はスキップ
                    continue

                # 郵便番号からハイフンを除去
                postal_code = row[2].replace("-", "")

                # カナデータの全角カタカナを半角に変換せずそのまま使用
                prefecture_kana = row[3].strip()
                city_kana = row[4].strip()
                town_kana = row[5].strip()

                # 漢字データ
                prefecture = row[6].strip()
                city = row[7].strip()
                town = row[8].strip()

                data = PostalCodeData(
                    postal_code=postal_code,
                    prefecture=prefecture,
                    city=city,
                    town=town,
                    prefecture_kana=prefecture_kana,
                    city_kana=city_kana,
                    town_kana=town_kana,
                )

                yield data
                count += 1

        print(f"パース完了: {count}件")

    def parse_to_list(self, limit: Optional[int] = None) -> list[PostalCodeData]:
        """
        CSVファイルをパースしてリストで返す

        Args:
            limit: 読み込む最大行数

        Returns:
            郵便番号データのリスト
        """
        return list(self.parse(limit=limit))

    def parse_to_dict_list(self, limit: Optional[int] = None) -> list[dict]:
        """
        CSVファイルをパースして辞書のリストで返す

        Args:
            limit: 読み込む最大行数

        Returns:
            郵便番号データの辞書のリスト
        """
        return [data.to_dict() for data in self.parse(limit=limit)]
