import numpy as np
import pandas as pd
import streamlit as st

decoding = {
    "difficulty": {
        3: "Alta",
        2: "Média",
        1: "Baixa",
    },
    "severity": {
        4: "Crítica",
        3: "Alta",
        2: "Média",
        1: "Baixa",
    },
}

color_scheme = {
    "severity": {
        4: "#FF0029",
        3: "#FF963B",
        2: "#FEE465",
        1: "#00F18E",
    },
    "difficulty": {
        3: "#FF0029",
        2: "#FEE465",
        1: "#00F18E",
    },
}


def translate_labels(data, category):
    label_decoding = decoding[category]
    translated_labels = [label_decoding.get(value, value) for value in data]
    return translated_labels


def get_color_from_label(labels, category):
    colors = [color_scheme[category].get(label, "#CCCCCC") for label in labels]
    return colors


def create_pie_chart(categorcategory, df: pd.DataFrame, y, size: tuple = ()):
    translated_labels = translate_labels(df[y].index.tolist(), categorcategory)
    color_scheme = get_color_from_label(df[y].index.tolist(), categorcategory)

    ax = df.plot(
        kind="pie",
        y=y,
        labels=df[y],
        figsize=size,
        colors=color_scheme,
        wedgeprops={"width": 0.5},
        labeldistance=0.7,
        textprops={
            "fontsize": 18,
            "fontweight": "bold",
            "color": "white",
        },
        ylabel="",
        legend=False,
    ).figure

    ax.legend(
        translated_labels,
        loc="center right",
        fontsize=14,
        frameon=False,
    )

    st.pyplot(ax)


def create_distribution_bar_chart(df, category="severity", size: tuple = None):
    color_scheme = get_color_from_label(df.columns.tolist(), category)

    ax = df.plot(
        kind="barh",
        stacked=True,
        color=color_scheme,
        ylabel="",
        legend=False,
        figsize=size,
    )
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    xticks = np.arange(0, 100.1, 25)
    xlabels = [f"{x:1.0f}%" for x in xticks]
    ax.set_xticks(xticks, labels=xlabels)

    st.pyplot(ax.figure)
