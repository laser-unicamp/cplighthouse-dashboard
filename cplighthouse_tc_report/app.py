import pandas as pd
import streamlit as st
from pathlib import Path
from charts import create_pie_chart, create_distribution_bar_chart
from data_parsers.json_parser import ReportDataFrameAnalyser, ReportJsonParser
from cplighthouse_tc_report.components.ReportGrid.report_grid import (
    report_grid,
)
from cplighthouse_tc_report.data_parsers.data_storage import (
    save_project_challenge_info,
)


logo_path = (
    Path.cwd() / "cplighthouse_tc_report" / "data" / "images" / "logo.png"
)


st.set_page_config(
    page_title="Project Report",
    page_icon=logo_path,
    layout="wide",
)


# Styling block for customizing the page header appearance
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

if "reports" not in st.session_state:
    st.session_state.reports = project_reports
    st.session_state.df = project_reports[selected_project]


report_analyser = ReportDataFrameAnalyser(
    st.session_state.reports[selected_project]
)


with st.container():
    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        with st.container(border=True):
            st.title("Severidade")

            distribution = report_analyser.get_severity_distribution()
            create_pie_chart(
                "severity",
                distribution,
                "count",
            )

    with col2:
        with st.container(border=True):
            st.title("Dificuldade")
            distribution = report_analyser.get_difficulty_distribution()
            create_pie_chart(
                "difficulty",
                distribution,
                "count",
            )

    with col3:
        with st.container(border=True):
            st.title("TCs por categoria")
            distribution_grid = (
                report_analyser.get_normalized_severity_by_category()
            )

            create_distribution_bar_chart(
                distribution_grid,
                size=(6, 2.3),
            )


st.write("")
st.write("")

severidade_options = {
    "Todas": None,
    "Crítica": 4,
    "Alta": 3,
    "Média": 2,
    "Baixa": 1,
}

dificuldade_options = {
    "Todas": None,
    "Alta": 3,
    "Média": 2,
    "Baixa": 1,
}

with st.container():
    filter_inputs = st.columns([1, 1, 1, 2])

    with filter_inputs[0]:
        severidade_label = st.selectbox(
            "Severidade", options=list(severidade_options.keys())
        )
        filter_severidade = severidade_options[severidade_label]
    with filter_inputs[1]:
        dificuldade_label = st.selectbox(
            "Dificuldade", options=list(dificuldade_options.keys())
        )
        filter_dificuldade = dificuldade_options[dificuldade_label]
    # TODO evitar de passar para set e depois para list
    with filter_inputs[2]:
        categorias = sorted(set(report_analyser.report_df.category))
        filter_categoria = st.selectbox("Categoria", ["Todas"] + categorias)
        filter_categoria = (
            None if filter_categoria == "Todas" else filter_categoria
        )
    with filter_inputs[3]:
        search_query = st.text_input(
            "Pesquisar",
            placeholder="Pesquisar...",
            label_visibility="hidden",
        )

filters = {
    "severity": filter_severidade,
    "difficulty": filter_dificuldade,
    "category": filter_categoria,
}


with st.container(border=True):
    st.title(
        "Challenges",
    )
    data = report_grid(
        data=report_analyser.report_df.to_dict(orient="records"),
        filters=filters,
        key="report_grid",
        search_query=search_query,
    )

if data:
    updated_df = pd.DataFrame(data)
    if not st.session_state.df.equals(updated_df):
        st.session_state.df = updated_df
        st.session_state.reports[selected_project] = updated_df
        save_project_challenge_info(
            project_name=selected_project,
            challenge_info=st.session_state.reports[selected_project],
        )
        st.rerun()
