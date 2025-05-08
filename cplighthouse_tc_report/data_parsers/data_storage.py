from pathlib import Path

import pandas as pd
from pandas.api.types import is_integer_dtype

BASE_PATH = Path.cwd() / "cplighthouse_tc_report" / "data" / "saved_data"


class BadFormattedData(Exception):
    pass


class DuplicatedId(BadFormattedData):
    pass


class SavedDataForProjectNotFound(Exception):
    pass


def values_in_column_are_integers(df, column: str):
    return is_integer_dtype(df[column])


def values_in_column_set_are_integers(df, columns):
    for column in columns:
        if not values_in_column_are_integers(df, column):
            return False
    return True


def values_are_unique_in_column(df, column: str):
    if df[column].is_unique:
        return True
    return False


def find_save_file(save_directory: Path, project_name: str):
    save_directory.mkdir(parents=True, exist_ok=True)
    file_path = save_directory / f"{project_name}.csv"
    file_path.touch(exist_ok=True)
    return file_path


def validate_data(df):
    if not values_are_unique_in_column(df, "tc_id"):
        raise DuplicatedId("Multiple lines found for the same tc_id")
    if values_in_column_set_are_integers(
        df, ["tc_id", "severity", "difficulty"]
    ):
        raise BadFormattedData(
            "All values in the challenge info must be integers", df
        )


def save_project_challenge_info(
    project_name: str,
    challenge_info: pd.DataFrame,
    save_directory: Path = BASE_PATH,
):
    challenge_editable_info = challenge_info[
        ["tc_id", "severity", "difficulty"]
    ]
    validate_data(challenge_editable_info)
    file_path = find_save_file(save_directory, project_name)
    challenge_editable_info.to_csv(file_path, index=False)


def load_project_challenge_info(
    project_name,
    save_directory: Path = BASE_PATH,
) -> pd.DataFrame:
    file_path = save_directory / f"{project_name}.csv"
    try:
        df = pd.read_csv(file_path)
    except (FileNotFoundError, pd.errors.EmptyDataError) as exc:
        raise SavedDataForProjectNotFound(
            "No CSV data found for the project", project_name
        ) from exc
    return df
