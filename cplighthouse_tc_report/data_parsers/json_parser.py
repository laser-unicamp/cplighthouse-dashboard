from pathlib import Path
import pandas as pd
from cplighthouse_tc_report.data_parsers.csv_parser import CSVParser
import json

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
            challenges_df = self.get_report_challenges_as_dataframe(report)
            project_reports[project_name] = challenges_df
        return project_reports

    def get_report_challenges_as_dataframe(self, report):
        data = []
        for challenge_entry in report["challenges"]:
            challenge = challenge_entry["challenge"]
            location = challenge_entry["location"]
            challenge_info = self.csv_parser.fetch_row_by_key(
                "TC_ID", challenge["id"]
            )
            data.append(
                {
                    "category": challenge["category"]["title"],
                    "technical_challenge": challenge["title"],
                    "difficulty": challenge_info["TC_Difficulty_Level"],
                    "severity": challenge_info["TC_Severity"],
                    "location": {
                        "path": location["path"],
                        "line": location["line"],
                        "column": location["column"],
                    },
                    "requirement": challenge_info["REQ_Description"],
                    "recommendation": challenge_info[
                        "REC_Description_Portuguese"
                    ],
                }
            )
        return pd.DataFrame(data)


class ReportDataFrameAnalyser:
    def __init__(self, report_df):
        self.report_df = report_df
        self.grouped_report_df = self.group_report_dataframe_by_tc()

    def group_report_dataframe_by_tc(self) -> pd.DataFrame:
        grouped_df = (
            self.report_df.groupby(
                [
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

    def get_distribution_in_column(
        self,
        column_name: str,
    ) -> pd.DataFrame:
        distribution = self.grouped_report_df.groupby([column_name]).agg(
            count=("quantity", "sum")
        )
        count = distribution["count"].tolist()
        value = distribution.index.tolist()
        return count, value

    def get_severity_distribution(self):
        count, severity = self.get_distribution_in_column("severity")
        return count, severity

    def get_difficulty_distribution(self):
        count, difficulty = self.get_distribution_in_column("difficulty")

        return count, difficulty

    def get_severity_by_category(self) -> pd.DataFrame:
        severity_levels = ["1", "2", "3", "4"]
        distribution_grid = pd.crosstab(
            index=self.report_df["category"],
            columns=self.report_df["severity"],
        ).reindex(columns=severity_levels, fill_value=0)

        return distribution_grid

    def get_normalized_severity_by_category(self) -> pd.DataFrame:
        distribution_grid = self.get_severity_by_category()
        normalized_distribution = (
            distribution_grid.div(distribution_grid.sum(axis=1), axis=0) * 100
        )
        return normalized_distribution
