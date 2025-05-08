import pytest

from cplighthouse_tc_report.charts import (
    get_color_from_label,
    translate_labels,
)

labels_colors = [
    ([1, 2, 4], "severity", ["#00F18E", "#FEE465", "#FF0029"]),
    ([1, 2, 5], "severity", ["#00F18E", "#FEE465", "#CCCCCC"]),
    ([100], "severity", ["#CCCCCC"]),
    ([1, 2, 3], "difficulty", ["#00F18E", "#FEE465", "#FF0029"]),
    ([], "difficulty", []),
    ([1, 2, 4], "difficulty", ["#00F18E", "#FEE465", "#CCCCCC"]),
    ([1, 2, "invalid_label"], "difficulty", ["#00F18E", "#FEE465", "#CCCCCC"]),
]


@pytest.mark.parametrize("labels, category, expected_colors", labels_colors)
def tests_translate_color_from_label(labels, category, expected_colors):
    # when
    colors = get_color_from_label(labels, category)
    # then
    assert colors == expected_colors


text_labels = [
    ([1, 2, 4], "severity", ["Baixa", "Média", "Crítica"]),
    ([1, 2, 5], "severity", ["Baixa", "Média", 5]),
    ([100], "severity", [100]),
    ([1, 2, 3], "difficulty", ["Baixa", "Média", "Alta"]),
    ([], "difficulty", []),
    ([1, 2, 4], "difficulty", ["Baixa", "Média", 4]),
    (
        [1, 2, "invalid_label"],
        "difficulty",
        ["Baixa", "Média", "invalid_label"],
    ),
]


@pytest.mark.parametrize("labels, category, expected_text_labels", text_labels)
def test_translate_label_to_text(labels, category, expected_text_labels):
    # when
    text_labels = translate_labels(labels, category)
    # then
    assert text_labels == expected_text_labels
