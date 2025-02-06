from st_aggrid import GridOptionsBuilder, JsCode, AgGrid
import streamlit as st
from pathlib import Path
from charts import create_pie_chart, create_distribution_bar_chart
from aggrid import draw_grid
import pandas as pd
from data_parsers.json_parser import (
    parse_json_into_dataframe,
    get_severity_distribution,
    get_difficulty_distribution,
)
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


st.set_page_config(
    page_title="Project Report",
    page_icon=Path.cwd() / "images" / "logo.png",
    layout="wide",
)


# TODO this is just an example to test the script
json_path = Path.cwd() / "data" / "data.json"
report_data = read_report_json(json_path)
df = parse_json_into_dataframe(report_data)


severidades = ["CRÍTICA", "ALTA", "MÉDIA", "BAIXA"]

with st.container():
    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        with st.container(border=True):
            st.title("Severidade")
            # TODO as cores nos graficos não estão sendo atribuidas corretamente
            count, severity = get_severity_distribution(df)
            fig, _ = create_pie_chart(
                data=count,
                labels=severity,
                colors=["#FF0029", "#FF963B", "#FEE465", "#00F18E"],
            )
            st.pyplot(fig)

    with col2:
        with st.container(border=True):
            st.title("Dificuldade")
            count, difficulty = get_difficulty_distribution(df)
            fig, _ = create_pie_chart(
                data=count,
                labels=difficulty,
                colors=["#FF0029", "#FEE465", "#00F18E"],
            )
            st.pyplot(fig)

    with col3:
        with st.container(border=True):
            st.title("TCs por categoria")
            fig, _ = create_distribution_bar_chart(
                data=[
                    [30, 50, 20],
                    [40, 50, 10],
                    [20, 30, 50],
                    [20, 30, 50],
                    [40, 50, 10],
                ],
                labels=[
                    "Categoria 1",
                    "Categoria 2",
                    "Categoria 3",
                    "Categoria 4",
                    "Categoria 5",
                ],
                colors=["#FF0029", "#FEE465", "#00F18E"],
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
        st.text_input("", placeholder="Pesquisar...")

filters = {
    "severidade": filter_severidade,
    "dificuldade": filter_dificuldade,
    "categoria": filter_categoria,
}

data = [
    {
        "severidade": "Alta",
        "dificuldade": "Baixa",
        "technical_challenge": "God Class",
        "categoria": "Code",
        "qtd": 1,
    },
    {
        "description": """
            Requirement: The pipeline must have automated unit tests
            Recommendation: Ensure to use ...
        """,
    },
    {
        "severidade": "Média",
        "dificuldade": "Média",
        "technical_challenge": "Dependency fuzzy version",
        "categoria": "Building",
        "qtd": 5,
    },
    {
        "description": """
            Requirement: The pipeline must have automated unit tests
            Recommendation: Ensure to use ...
        """,
    },
    {
        "severidade": "Baixa",
        "dificuldade": "Alta",
        "technical_challenge": "Lack of automated tests in the pipeline",
        "categoria": "Testing",
        "qtd": 3,
    },
    {
        "id": "full_width_row",
        "description": """
            Requirement: The pipeline must have automated unit tests
            Recommendation: Ensure to use ...
        """,
    },
]

df = pd.DataFrame(data)


with st.container(border=True):
    st.title(
        "Challenges",
    )
    draw_grid(df, filters)


# Dados de exemplo
sample_data = [
    {"id": 1, "nome": "Lucas", "detalhes": "Gosta de programação e café."},
    {
        "id": 2,
        "nome": "Mariana",
        "detalhes": "Apaixonada por ciência de dados.",
    },
    {"id": 3, "nome": "Carlos", "detalhes": "Engenheiro de software."},
    {
        "id": 4,
        "nome": "Fernanda",
        "detalhes": "Estuda IA e aprendizado de máquina.",
    },
]

# Inicializar session_state para armazenar a visibilidade dos detalhes
if "detalhes_visiveis" not in st.session_state:
    st.session_state.detalhes_visiveis = {
        row["id"]: False for row in sample_data
    }


grid_response = create_grid()
