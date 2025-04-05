from cplighthouse_tc_report.data_parsers.data_storage import (
    BadFormattedData,
    DuplicatedId,
    SavedDataForProjectNotFound,
    find_save_file,
    save_project_challenge_info,
    load_project_challenge_info,
    values_are_unique_in_column,
    values_in_column_are_integers,
    values_in_column_set_are_integers,
)
import pytest
import pandas as pd


@pytest.fixture
def simple_tc_df():
    df = pd.DataFrame(
        {
            "tc_id": [42, 126, 7, 61, 69],
            "severity": [3, 3, 2, 1, 1],
            "difficulty": [1, 3, 2, 1, 2],
        }
    )
    return df


@pytest.fixture
def duplicated_tc_df():
    df = pd.DataFrame(
        {
            "tc_id": [42, 126, 7, 42, 7],
            "severity": [3, 3, 2, 1, 2],
            "difficulty": [1, 3, 2, 3, 2],
        }
    )
    return df


@pytest.fixture
def invalid_severity_df():
    df = pd.DataFrame(
        {
            "tc_id": [42, 126, 7, 42, 7],
            "severity": [3, "invalid_id", 2, 1, 2],
            "difficulty": [1, 3, None, 3, 2],
        }
    )
    return df


@pytest.fixture
def save_directory(tmp_path):
    save_dir = tmp_path / "save_directory"
    save_dir.mkdir(parents=True, exist_ok=True)
    return save_dir


    
@pytest.fixture  
def save_directory_with_a_written_file(tmp_path):
    def _save_dataframe(df: pd.DataFrame = pd.DataFrame()):
        save_dir = tmp_path / "save_directory"
        save_dir.mkdir(parents=True, exist_ok=True)
        file_path = save_dir / "test.csproj.csv"
        df.to_csv(file_path, index=False) 
        return save_dir

    return _save_dataframe


def test_check_multiple_columns_contain_only_integers_should_return_false(
    invalid_severity_df,
):
    # when
    all_integer = values_in_column_set_are_integers(
        invalid_severity_df, ["tc_id", "difficulty"]
    )
    # then
    assert all_integer == False


def test_check_integer_severity_should_return_true(simple_tc_df):
    # when
    all_integer = values_in_column_are_integers(simple_tc_df, "severity")
    # then
    assert all_integer == True


def test_check_string_severity_should_return_false(invalid_severity_df):
    # when
    all_integer = values_in_column_are_integers(
        invalid_severity_df, "severity"
    )
    # then
    assert all_integer == False


def test_check_empty_difficulty_should_return_false(invalid_severity_df):
    # when
    all_integer = values_in_column_are_integers(
        invalid_severity_df, "difficulty"
    )
    # then
    assert all_integer == False


def test_check_unique_tc_ids_should_return_true(simple_tc_df):
    # when
    unique = values_are_unique_in_column(simple_tc_df, "tc_id")
    # then
    assert unique == True


def test_check_unique_tc_ids_should_return_false(duplicated_tc_df):
    # when
    unique = values_are_unique_in_column(duplicated_tc_df, "tc_id")
    # then
    assert unique == False


def test_save_df_with_duplicated_tc_id_should_raise_exception(
    duplicated_tc_df, save_directory
):
    # then
    with pytest.raises(DuplicatedId):
        # when
        save_project_challenge_info(
            project_name="test.csproj",
            challenge_info=duplicated_tc_df,
            save_directory=save_directory,
        )


def test_save_df_with_not_integers_values_should_raise_exception(
    invalid_severity_df, save_directory
):
    # then
    with pytest.raises(BadFormattedData):
        save_project_challenge_info(
            project_name="test.csproj",
            challenge_info=invalid_severity_df,
            save_directory=save_directory,
        )


    
def test_find_save_file_should_return_the_correct_path(
    save_directory_with_a_written_file,
):  
    #given 
    save_dir = save_directory_with_a_written_file()
    # when  
    save_path = find_save_file(save_dir, "test.csproj")
    # then 
    assert save_path.exists()  
    assert save_path == save_dir / "test.csproj.csv"


def test_find_save_file_should_create_file_if_not_exist(save_directory):
    # when
    save_path = find_save_file(save_directory, "test.csproj")
    # then
    assert save_path.exists()
    assert save_path == save_directory / "test.csproj.csv"


def test_load_project_challenge_info_from_empty_folder_should_raise_exception(
    save_directory,
):
    # then
    with pytest.raises(SavedDataForProjectNotFound):
        # when
        load_project_challenge_info("test.csproj.csv", save_directory)

def test_load_project_challenge_info_from_file_should_return_the_expected_df(save_directory_with_a_written_file, simple_tc_df):
    # given 
    save_dir = save_directory_with_a_written_file(simple_tc_df)
    expected = simple_tc_df
    # when
    loaded_df = load_project_challenge_info("test.csproj", save_dir)
    # then
    assert loaded_df.equals(expected)

