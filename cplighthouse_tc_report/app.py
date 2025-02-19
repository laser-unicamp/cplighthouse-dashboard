import streamlit as st
from pathlib import Path
from charts import create_pie_chart, create_distribution_bar_chart
from aggrid import create_grid
import pandas as pd
from data_parsers.json_parser import ReportDataFrameAnalyser, ReportJsonParser
import json


SEVERITY_COLOR_MAP = {
    "Fácil": "#00F18E",
    "Médio": "#FEE465",
    "Difícil": "#FF963B",
    "Crítico": "#FF0029",
}


def read_report_json(json_path: Path):
    with open(json_path, "r") as file:
        report_data = json.load(file)
    return report_data


logo_path = Path.cwd() / "cplighthouse_tc_report" / "images" / "logo.png"


st.set_page_config(
    page_title="Project Report",
    page_icon=logo_path,
    layout="wide",
)

st.markdown(
    """
        <style>
            header[data-testid="stHeader"] {
                height: 6rem;
                display: flex;
                align-items: center;
                justify-content: center;
                text-align: center;
            }
            div[data-testid="stToolbar"] {
                display: flex;
                flex-direction: row;
                -moz-box-align: center;
                align-items: center;
                top: auto;
            }
            img[data-testid="stLogo"] {
                height: 3.5rem;
            }
        </style>
    """,
    unsafe_allow_html=True,
)


st.logo(logo_path, size="large")

json_path = Path.cwd() / "cplighthouse_tc_report" / "data" / "data.json"
report_tc_parser = ReportJsonParser(json_path)
project_reports = report_tc_parser.parse_reports_to_dataframes_by_project()

with st.container():
    selected_project = st.selectbox(
        "Visualizando report do projeto:",
        options=list(project_reports.keys()),
    )

# TODO this is just an example to test the script

df = project_reports[selected_project]
report_analyser = ReportDataFrameAnalyser(df)


severidades = ["CRÍTICA", "ALTA", "MÉDIA", "BAIXA"]

with st.container():
    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        with st.container(border=True):
            st.title("Severidade")
            count, severity = report_analyser.get_severity_distribution()
            fig, _ = create_pie_chart(
                type="severity",
                data=count,
                labels=severity,
                colors=["#FF0029", "#FF963B", "#FEE465", "#00F18E"],
            )
            st.pyplot(fig)

    with col2:
        with st.container(border=True):
            st.title("Dificuldade")
            count, difficulty = report_analyser.get_difficulty_distribution()
            fig, _ = create_pie_chart(
                type="difficulty",
                data=count,
                labels=difficulty,
                colors=["#FF0029", "#FEE465", "#00F18E"],
            )
            st.pyplot(fig)

    with col3:
        with st.container(border=True):
            st.title("TCs por categoria")
            distribution_grid = (
                report_analyser.get_normalized_severity_by_category()
            )
            fig, _ = create_distribution_bar_chart(
                data=distribution_grid.values.tolist(),
                labels=distribution_grid.index.tolist(),
                colors=["#00F18E", "#FEE465", "#FF963B", "#FF0029"],
                size=(6, 2.07),
            )
            st.pyplot(fig)

# Use cache for reading the json data

st.write("")
st.write("")


with st.container():
    filter_inputs = st.columns([1, 1, 1, 2])

    with filter_inputs[0]:
        filter_severidade = st.selectbox(
            "Severidade",
            options=(
                "Todas",
                "Crítica",
                "Alta",
                "Média",
                "Baixa",
            ),
        )
    with filter_inputs[1]:
        filter_dificuldade = st.selectbox(
            "Dificuldade",
            options=(
                "Todas",
                "Alta",
                "Média",
                "Baixa",
            ),
        )
    with filter_inputs[2]:
        filter_categoria = st.selectbox(
            "Categoria",
            options=(
                "Todas",
                "Architecture",
                "Testing",
                "Building",
                "Code",
                "Technology",
            ),
        )
    with filter_inputs[3]:
        search_query = st.text_input("", placeholder="Pesquisar...")

filters = {
    "severity": filter_severidade,
    "difficulty": filter_dificuldade,
    "category": filter_categoria,
}


df = report_analyser.grouped_report_df
df.to_dict()
with st.container(border=True):
    st.title(
        "Challenges",
    )
    grid_response = create_grid(df, filters, search_query)

    st.components.v1.html(grid_response, scrolling=True, height=600)
    # draw_grid(df, filters)
