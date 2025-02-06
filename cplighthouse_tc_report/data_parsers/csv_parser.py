from pathlib import Path
import csv


class InvalidKey(Exception):
    pass


class MultipleOccurrences(InvalidKey):
    pass


class KeyNotFound(InvalidKey):
    pass


class CSVParser:
    def __init__(self, csv_file: Path):
        self.csv_file = csv_file

    def fetch_row_by_value(self, search_column: str, search_value):
        with open(self.csv_file, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            matching_rows = [
                row
                for row in reader
                if row[search_column] == str(search_value)
            ]
            return matching_rows

    def fetch_row_by_key(self, key_column: str, key_value):
        matching_rows = self.fetch_row_by_value(key_column, key_value)

        if len(matching_rows) > 1:
            raise MultipleOccurrences(
                "A key should be associated with only one row",
            )
        elif len(matching_rows) == 0:
            raise KeyNotFound(
                (
                    f"There are no rows associated with the provided key "
                    f"(key={key_value})"
                ),
            )

        identified_row = matching_rows[0]
        return identified_row
