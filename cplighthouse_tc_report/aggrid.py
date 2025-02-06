from st_aggrid import AgGrid
from st_aggrid.grid_options_builder import GridOptionsBuilder
from st_aggrid.shared import GridUpdateMode, JsCode

# TODO alterar o nome dos componentes js

QTD_DISPLAY = JsCode(
    """
        class QtdDisplay {
            init(params) {
                this.eGui = document.createElement('span');
                this.eGui.style.border = '2px solid gray';
                this.eGui.style.borderRadius = '5px';
                this.eGui.style.padding = '6px';
                this.eGui.style.display = 'flex';
                this.eGui.style.alignItems = 'center';
                this.eGui.style.justifyContent = 'center';
                this.eGui.style.textAlign = 'center';
                this.eGui.style.height = '22px';
                this.eGui.innerHTML = params.value;
                
                
                this.eGui.addEventListener('mouseover', () => {
                    this.eGui.style.borderColor = 'blue';
                    this.eGui.style.color = 'blue';
                });
                this.eGui.addEventListener('mouseout', () => {
                    this.eGui.style.borderColor = 'gray';
                    this.eGui.style.color = 'black';
                });
            }
            
            getGui() {
                return this.eGui;
            }
        }
    """
)

CATEGORIA_DISPLAY = JsCode(
    """
        class CategoriaDisplay {
            init(params) {
                this.eGui = document.createElement('span');
                this.eGui.style.border = '2px solid gray';
                this.eGui.style.borderRadius = '5px';
                this.eGui.style.padding = '6px';
                this.eGui.style.display = 'flex';
                this.eGui.style.alignItems = 'center';
                this.eGui.style.justifyContent = 'center';
                this.eGui.style.textAlign = 'center';
                this.eGui.style.height = '22px';
                this.eGui.style.minWidth = '128px';
                this.eGui.innerHTML = params.value;
            }
            
            getGui() {
                return this.eGui;
            }
        }
    """
)


full_width_renderer = JsCode(
    """
  function(params) {
    const div = document.createElement('div');
    div.style.padding = '10px';
    div.style.backgroundColor = '#f0f0f0';
    div.style.textAlign = 'center';
    div.style.fontWeight = 'bold';
    div.style.backgroundColor = 'green';
    div.innerText = params.value;
    return div;
  }
"""
)

is_full_width_row = JsCode(
    """
  function(params) {
    return params.data["id"] === "full_width_row";
  }
"""
)


def draw_grid(df, filters):

    df = apply_filters(df, filters)

    gb = GridOptionsBuilder().from_dataframe(df)
    gb.configure_default_column(
        suppressHeaderMenuButton=True,
        suppressHeaderFilterButton=True,
        filterable=False,
        sorteable=False,
        resizable=False,
        groupable=False,
        editable=False,
        wrapText=False,
        autoHeight=False,
    )

    gb.configure_column(
        "severidade",
        headerName="Severidade",
        cellRenderer=set_color_scheme(
            {
                "Crítica": "#FF0029",
                "Alta": "#FF963B",
                "Média": "#FEE465",
                "Baixa": "#00F18E",
            }
        ),
        cellStyle={
            "display": "flex",
            "alignItems": "center",
            "justifyContent": "center",
        },
    )

    gb.configure_column(
        "dificuldade",
        headerName="Dificuldade",
        cellRenderer=set_color_scheme(
            {
                "Alta": "#FF0029",
                "Média": "#FEE465",
                "Baixa": "#00F18E",
            }
        ),
        cellStyle={
            "display": "flex",
            "alignItems": "center",
            "justifyContent": "center",
        },
    )
    clicked_name_cell_func = (
        "function(params) { " "alert(params.node.data.Name); " "};"
    )

    gb.configure_column(
        "qtd",
        headerName="Qtd",
        cellRenderer=QTD_DISPLAY,
        cellStyle={
            "display": "flex",
            "alignItems": "center",
            "justifyContent": "center",
        },
        headerTooltip="Clique para mostrar a localização dos challenges",
        onCellClicked=JsCode(clicked_name_cell_func),
    )

    gb.configure_column(
        "categoria",
        headerName="Categoria",
        cellRenderer=CATEGORIA_DISPLAY,
        cellStyle={
            "display": "flex",
            "alignItems": "center",
            "justifyContent": "center",
        },
    )

    return AgGrid(
        df,
        gridOptions=gb.build(),
        update_mode=GridUpdateMode.VALUE_CHANGED,
        allow_unsafe_jscode=True,
        fit_columns_on_grid_load=True,
        height=min(500, (1 + len(df.index)) * 30),
    )


def set_color_scheme(scheme: dict):
    js_dict = ",\n".join(
        f'"{key}": "{value}"' for key, value in scheme.items()
    )

    js_code = f"""
        class IndicatorColor {{
            init(params) {{
                const colorMap = {{ {js_dict} }};
                this.eGui = document.createElement('span');
                this.eGui.style.backgroundColor = colorMap[params.value];
                this.eGui.style.borderRadius = '5px';
                this.eGui.style.width = "2rem";
                this.eGui.style.height = "1rem";
                this.eGui.style.display = "inline-block";
            }}

            getGui() {{
                return this.eGui;
            }}
        }}
    """

    return JsCode(js_code)


def apply_filters(df, filters):
    for column, value in filters.items():
        if value and value != "Todas":
            df = df[df[column] == value]
    return df
