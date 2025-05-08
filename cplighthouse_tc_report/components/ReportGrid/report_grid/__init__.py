import os

import streamlit.components.v1 as components

_RELEASE = False


if not _RELEASE:
    _report_grid = components.declare_component(
        "report_grid",
        url="http://localhost:3001",
    )
else:
    parent_dir = os.path.dirname(os.path.abspath(__file__))
    build_dir = os.path.join(parent_dir, "frontend/build")
    _report_grid = components.declare_component("report_grid", path=build_dir)


def report_grid(data, filters, search_query, key=None):
    component_value = _report_grid(
        initialData=data,
        filters=filters,
        search_query=search_query,
        key=key,
        default=None,
    )
    return component_value
