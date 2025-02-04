from pathlib import Path
import pandas as pd


class InvalidKey(Exception):
    pass


class MultipleOccurrences(InvalidKey):
    pass


class KeyNotFound(InvalidKey):
    pass


def search_css_field(): ...


def find_tc_by_id(tc_id: int, df):
    return df[df["TC_ID"] == tc_id]


class CSVParser:
    def __init__(self, csv_file: Path):
        self.content = pd.read_csv(csv_file)

    def fetch_row_by_key(self, key_column: str, key_value) -> pd.Series:
        row = self.content[self.content[key_column] == key_value]
        if len(row) > 1:
            raise (
                MultipleOccurrences(
                    "A key should be associated with only one row",
                )
            )
        elif len(row) <= 0:
            raise (
                KeyNotFound(
                    "There are no rows associated with the provided key",
                )
            )
        return row.squeeze()
