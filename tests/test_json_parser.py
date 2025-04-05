from pathlib import Path
import pytest
import json
from cplighthouse_tc_report.data_parsers.json_parser import (
    ReportJsonParser,
    ReportDataFrameAnalyser,
)

project_report_path = (
    Path.cwd() / "cplighthouse_tc_report" / "data" / "data.json"
)

simple_report = {
    "reports": [
        {
            "metadata": {
                "project_type": {
                    "name": "aspnet",
                    "version": "^8",
                    "source_file_extensions": [
                        "cs",
                        "css",
                        "htm",
                        "html",
                        "xhtml",
                        "cshtml",
                        "asp",
                        "aspx",
                    ],
                    "metadata_file_extensions": ["csproj"],
                    "metadata_file_names": None,
                },
                "project_data": {
                    "name": "test.csproj",
                    "path": "simple_dotnet_folder/test.csproj",
                    "dependencies": [
                        {"name": "coverlet.collector", "version": "6.0.2"},
                        {
                            "name": "Microsoft.NET.Test.Sdk",
                            "version": "17.12.0",
                        },
                        {"name": "xunit", "version": "2.9.2"},
                        {
                            "name": "xunit.runner.visualstudio",
                            "version": "2.8.2",
                        },
                    ],
                    "source_folders": ["simple_dotnet_folder"],
                    "source_files": ["simple_dotnet_folder/UnitTest1.cs"],
                },
            },
            "challenges": [
                {
                    "challenge": {
                        "id": 7,
                        "title": "Skip failed tests",
                        "category": {
                            "id": 13,
                            "title": "Testing",
                            "type": {
                                "id": 1,
                                "title": "Technical Challenge",
                                "acronym": "TC",
                            },
                        },
                    },
                    "location": {
                        "path": "simple_dotnet_folder/UnitTest1.cs",
                        "line": 4,
                        "column": 4,
                    },
                    "message": "",
                },
                {
                    "challenge": {
                        "id": 69,
                        "title": "Ignored test",
                        "category": {
                            "id": 13,
                            "title": "Testing",
                            "type": {
                                "id": 1,
                                "title": "Technical Challenge",
                                "acronym": "TC",
                            },
                        },
                    },
                    "location": {
                        "path": "simple_dotnet_folder/UnitTest2.cs",
                        "line": 8,
                        "column": 4,
                    },
                    "message": "",
                },
                {
                    "challenge": {
                        "id": 69,
                        "title": "Ignored test",
                        "category": {
                            "id": 13,
                            "title": "Testing",
                            "type": {
                                "id": 1,
                                "title": "Technical Challenge",
                                "acronym": "TC",
                            },
                        },
                    },
                    "location": {
                        "path": "simple_dotnet_folder/UnitTest2.cs",
                        "line": 16,
                        "column": 4,
                    },
                    "message": "",
                },
            ],
        }
    ]
}


@pytest.fixture
def simple_report_file(tmp_path):
    report_path = tmp_path / "simple_report.json"
    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(simple_report, file)
    return report_path


def test_parsed_json_should_contain_one_project_report(simple_report_file):
    print(f"File path: {simple_report_file}")  # Adicione um prin  aqui
    assert simple_report_file.exists()
    # when
    report_parser = ReportJsonParser(simple_report_file)
    report_df = report_parser.parse_reports_to_dataframes_by_project()
    # then
    assert len(report_df) == 1


def test_project_reports_should_contain_example_csproj(simple_report_file):
    # when
    report_parser = ReportJsonParser(simple_report_file)
    report_df = report_parser.parse_reports_to_dataframes_by_project()
    # then
    assert "test.csproj" in report_df


# TODO refatorar os testes para refletir multiplos projetos


def test_parsed_json_dataframe_should_contain_2_rows(simple_report_file):
    # when
    report_parser = ReportJsonParser(simple_report_file)
    report_df = report_parser.parse_reports_to_dataframes_by_project()
    # then
    assert len(report_df["test.csproj"]) == 2


def test_parsed_json_dataframe_should_have_6_columns(simple_report_file):
    # when
    report_parser = ReportJsonParser(simple_report_file)
    report_df = report_parser.parse_reports_to_dataframes_by_project()
    # then
    assert len(report_df["test.csproj"].columns) == 9


def test_group_report_by_tc_should_return_a_dataframe_with_2_row(
    simple_report_file,
):
    # when
    report_parser = ReportJsonParser(simple_report_file)
    report_df = report_parser.parse_reports_to_dataframes_by_project()
    report_analyser = ReportDataFrameAnalyser(report_df["test.csproj"])
    grouped_report = report_analyser.report_df
    # then
    assert len(grouped_report) == 2


def test_grouped_report_by_tc_second_row_qtd_should_equals_2(
    simple_report_file,
):
    # when
    report_parser = ReportJsonParser(simple_report_file)
    report_df = report_parser.parse_reports_to_dataframes_by_project()
    report_analyser = ReportDataFrameAnalyser(report_df["test.csproj"])
    grouped_report = report_analyser.report_df
    first_row_qtd = grouped_report.iloc[1]["quantity"]
    # then
    assert first_row_qtd == 2


def test_grouped_report_by_tc_second_row_should_contain_2_locations(
    simple_report_file,
):
    # given
    expected_location = [
        {
            "path": "simple_dotnet_folder/UnitTest2.cs",
            "line": 8,
            "column": 4,
        },
        {
            "path": "simple_dotnet_folder/UnitTest2.cs",
            "line": 16,
            "column": 4,
        },
    ]

    # when
    report_parser = ReportJsonParser(simple_report_file)
    report_df = report_parser.parse_reports_to_dataframes_by_project()
    report_analyser = ReportDataFrameAnalyser(report_df["test.csproj"])
    grouped_report = report_analyser.report_df
    first_row_loc = grouped_report.iloc[1]["location"]
    # then
    assert len(first_row_loc) == 2
    assert first_row_loc == expected_location


def test_get_difficulty_distribution_on_report_should_return_2_low_levels(
    simple_report_file,
):
    # when
    report_parser = ReportJsonParser(simple_report_file)
    report_df = report_parser.parse_reports_to_dataframes_by_project()
    report_analyser = ReportDataFrameAnalyser(report_df["test.csproj"])
    distribution = report_analyser.get_difficulty_distribution()
    # then
    low_level = 1
    assert distribution.loc[low_level, "count"] == 2


def test_distribution_for_testing_show_1_medium_and_1_low_severities(
    simple_report_file,
):
    report_parser = ReportJsonParser(simple_report_file)
    report_df = report_parser.parse_reports_to_dataframes_by_project()
    report_analyser = ReportDataFrameAnalyser(report_df["test.csproj"])
    severity_by_category = report_analyser.get_severity_by_category()

    assert severity_by_category.loc["Testing"].tolist() == [2, 1, 0, 0]
