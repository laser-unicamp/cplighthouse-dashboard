from pathlib import Path
import logging
import pandas as pd
from cplighthouse_tc_report.data_parsers.csv_parser import CSVParser, KeyNotFound
import json
from cplighthouse_tc_report.data_parsers.data_storage import (
    load_project_challenge_info,
    SavedDataForProjectNotFound,
)


logger= logging.getLogger(__name__)

class InvalidReportFile(Exception):
    pass


class NotRecordedTC(Exception):
    pass


gap_analysis_path = (
    Path.cwd()
    / "cplighthouse_tc_report"
    / "data"
    / "Requisitos-Gap_Analysis - CSV-Modelo.csv"
)


class ReportJsonParser:
    def __init__(self, report_path: Path):
        self.report_data = self.read_json_content(report_path)
        self.csv_parser = CSVParser(gap_analysis_path)

    def read_json_content(self, json_path):
        with open(json_path, "r") as file:
            report_data = json.load(file)
        return report_data

    def parse_reports_to_dataframes_by_project(self) -> dict:
        project_reports = {}
        for report in self.report_data["reports"]:
            project_name = report["metadata"]["project_data"]["name"]
            challenges_df = self.get_report_challenges_as_dataframe(
                report, project_name
            )
            challenges_df = self.group_report_dataframe_by_tc(challenges_df)
            project_reports[project_name] = challenges_df
        return project_reports

    def try_parse_report_or_raise_exception(self):
        try:
            project_reports = self.parse_reports_to_dataframes_by_project()
            return project_reports
        except KeyError as error:
            raise InvalidReportFile(
                f"The project report is missing a required field ({error}), which prevents dashboard creation."
                "Check if the report json is valid"
            )

    def fetch_value_in_dataframe(
        self, saved_data, default_data, category, default_header
    ) -> int:
        value = (
            saved_data[category].iloc[0]
            if not saved_data.empty and category in saved_data
            else default_data[default_header]
        )
        return int(value)

    def check_challenge_saved_data(
        self, challenge_id: int, saved_project_data, challenge_default_info
    ):
        saved_challenge_data = saved_project_data.loc[
            saved_project_data["tc_id"] == challenge_id
        ]
        difficulty = self.fetch_value_in_dataframe(
            saved_challenge_data,
            challenge_default_info,
            category="difficulty",
            default_header="TC_Difficulty_Level",
        )
        severity = self.fetch_value_in_dataframe(
            saved_challenge_data,
            challenge_default_info,
            category="severity",
            default_header="TC_Severity",
        )
        return severity, difficulty

    def recover_saved_data(self, project_name: str):
        try:
            saved_project_data = load_project_challenge_info(project_name)
        except SavedDataForProjectNotFound:
            saved_project_data = pd.DataFrame(
                ["tc_id", "severity", "difficulty"]
            )
        return saved_project_data

    def get_report_challenges_as_dataframe(self, report, project_name):

        data = []
        for challenge_entry in report["challenges"]:
            challenge = challenge_entry["challenge"]
            location = challenge_entry["location"]
            try:
                challenge_info = self.csv_parser.fetch_row_by_key(
                    "TC_ID", challenge["id"]
                )
                severity, difficulty = self.check_challenge_saved_data(
                    challenge["id"],
                    saved_project_data=self.recover_saved_data(project_name),
                    challenge_default_info=challenge_info,
                )
                data.append(
                    {
                        "tc_id": challenge["id"],
                        "category": challenge["category"]["title"],
                        "technical_challenge": challenge["title"],
                        "difficulty": difficulty,
                        "severity": severity,
                        "location": {
                            "path": location["path"],
                            "line": location["line"],
                            "column": location["column"],
                        },
                        "requirement": challenge_info["REQ_Description"],
                        "recommendation": challenge_info[
                            "REC_Description_English"
                        ],
                    }
                )
            except KeyNotFound as exc:
                error_message="Failed to recover data from (%s) for tc with id=%s. %s"
                logger.error(error_message, gap_analysis_path, challenge["id"], exc)
        return pd.DataFrame(data)

    def group_report_dataframe_by_tc(self, report_df) -> pd.DataFrame:
        grouped_df = (
            report_df.groupby(
                [
                    "tc_id",
                    "technical_challenge",
                    "category",
                    "severity",
                    "difficulty",
                    "requirement",
                    "recommendation",
                ]
            )
            .agg(
                quantity=("technical_challenge", "count"),
                location=("location", list),
            )
            .reset_index()
        )
        return grouped_df


class ReportDataFrameAnalyser:
    def __init__(self, report_df):
        self.report_df = report_df

    def get_distribution_in_column(
        self,
        column_name: str,
    ) -> pd.DataFrame:
        distribution = self.report_df.groupby([column_name]).agg(
            count=("quantity", "sum")
        )
        return distribution

    def get_severity_distribution(self):
        distribution = self.get_distribution_in_column("severity")
        return distribution

    def get_difficulty_distribution(self):
        distribution = self.get_distribution_in_column("difficulty")
        return distribution

    def get_severity_by_category(self) -> pd.DataFrame:
        severity_levels = [1, 2, 3, 4]
        distribution_grid = pd.crosstab(
            index=self.report_df["category"],
            columns=self.report_df["severity"],
            values=self.report_df["quantity"],
            aggfunc="sum",
            dropna=False,
        ).fillna(0)

        distribution_grid = distribution_grid.reindex(
            columns=severity_levels, fill_value=0
        )

        return distribution_grid

    def get_normalized_severity_by_category(self) -> pd.DataFrame:
        distribution_grid = self.get_severity_by_category()
        normalized_distribution = (
            distribution_grid.div(distribution_grid.sum(axis=1), axis=0) * 100
        )
        return normalized_distribution
