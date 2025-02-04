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

    def parse_json_into_dataframe(self) -> pd.DataFrame:
        data = []
        for report in self.report_data["reports"]:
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
                        "description": {
                            "requirement": challenge_info["REQ_Description"],
                            "recommendation": challenge_info[
                                "REC_Description_Portuguese"
                            ],
                        },
                    }
                )
        df = pd.DataFrame(data)
        return df


class ReportDataFrameAnalyser:
    def __init__(self, report_df):
        self.report_df = report_df

    def group_report_dataframe_by_tc(self) -> pd.DataFrame:
        grouped_df = (
            self.report_df.groupby(
                [
                    "technical_challenge",
                    "category",
                    "severity",
                    "difficulty",
                ]
            )
            .agg(
                quantity=("technical_challenge", "count"),
                location=("location", list),
            )
            .reset_index()
        )
        return grouped_df


##################################################################


def take_challenges_by_category(json):
    category_dict = dict()

    for report in json["reports"]:
        for challenge in report["challenges"]:
            category = challenge["challenge"]["category"]["title"]
            if category not in category_dict:
                category_dict[category] = [challenge]
            else:
                category_dict[category].append(challenge)

    return category_dict


def get_distribution_in_column(
    df: pd.DataFrame,
    column_name: str,
) -> pd.DataFrame:
    distribution = df[column_name].value_counts()
    return distribution


def get_severity_distribution(df):
    distribution = get_distribution_in_column(df, "severity")
    count, severity = distribution, distribution.index
    return count, severity


def get_difficulty_distribution(df):
    distribution = get_distribution_in_column(df, "difficulty")
    count, difficulty = distribution, distribution.index
    return count, difficulty
