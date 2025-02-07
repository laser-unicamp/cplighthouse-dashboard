import json


category_display = """
    function(cell, formatterParams) {{
        var value = cell.getValue();
        var span = document.createElement('span');
        span.style.border = '2px solid gray';
        span.style.borderRadius = '5px';
        span.style.display = 'inline-flex';
        span.style.alignItems = 'center';
        span.style.justifyContent = 'center';
        span.style.textAlign = 'center';
        span.style.minWidth = '72px';
        span.style.width = '152px';
        span.innerHTML = value;
        return span
    }}
"""


qtd_display = """
    function(cell, formatterParams) {{
        var value = cell.getValue();
        var span = document.createElement('span');
        span.style.border = '2px solid gray';
        span.style.paddingInline = '6px';
        span.style.borderRadius = '5px';
        span.style.display = 'inline-flex';
        span.style.alignItems = 'center';
        span.style.justifyContent = 'center';
        span.style.textAlign = 'center';
        span.style.height = '22px';
        span.innerHTML = value;
        
        span.addEventListener('mouseover', () => {
            span.style.borderColor = 'blue';
            span.style.color = 'blue';
        });
        span.addEventListener('mouseout', () => {
            span.style.borderColor = 'gray';
            span.style.color = 'black';
        });
                
        return span
    }}
"""


def set_color_scheme(scheme: dict) -> str:
    js_dict = json.dumps(scheme)

    # Retorna o formatter diretamente como uma string JavaScript
    color_formatter = f"""
        function(cell, formatterParams) {{
            const colorMap = {js_dict};
            var value = cell.getValue();
            var span = document.createElement('span');
            span.style.backgroundColor = colorMap[value] || '#FFFFFF';
            span.style.borderRadius = '5px';
            span.style.width = '2rem';
            span.style.height = '1rem';
            span.style.display = 'inline-block';
            return span;
        }}
    """
    return color_formatter


def apply_filters(df, filters):
    for column, value in filters.items():
        if value and value != "Todas":
            df = df[df[column] == value]
    return df


hide_and_show_description_script = """
    function(cell, formatterParams) {{
                var button = document.createElement("button");
                button.style.backgroundColor = '#fff';
                button.style.border = 'none';
                button.style.fontSize = '16px';
                button.innerHTML = "+";
                button.addEventListener("click", function() {{
                    var row = cell.getRow();
                    var data = row.getData();
                    var detailsRow = row.getElement().nextElementSibling;
                    
                    if (detailsRow && detailsRow.classList.contains("details-row")) {{
                        detailsRow.remove();
                        button.innerHTML = "+";
                    }} else {{
                        var holderEl = document.createElement("div");
                        holderEl.className = "details-row";
                        holderEl.style.boxSizing = "border-box";
                        holderEl.style.padding = "10px";
                        holderEl.style.borderBottom = "1px solid #333";
                        holderEl.style.background = "#f9f9f9";
                        holderEl.innerHTML = data.description;
                        row.getElement().after(holderEl);
                        button.innerHTML = "-";
                    }}
                }});
                return button;
            }}
    """


def create_grid(data, filters):
    df = apply_filters(data, filters)
    data = df.to_dict(orient="records")

    html_table = f"""
    <link href="https://unpkg.com/tabulator-tables@5.4.3/dist/css/tabulator.min.css" rel="stylesheet">
    <script type="text/javascript" src="https://unpkg.com/tabulator-tables@5.4.3/dist/js/tabulator.min.js"></script>
    
    <style>
        .tabulator .tabulator-tableholder {{ border: none;}}
        .tabulator .tabulator-row {{ background-color: white; border-bottom: 1px solid #ddd; }}
        .tabulator .tabulator-cell {{ border: none; }}
    </style>
    
    <div id="tc-report-table"></div>
    <script>
    
    var tableData = {data};
    
    var table = new Tabulator("#tc-report-table", {{
        data: tableData,
        layout: "fitColumns",
        columnDefaults: {{
            headerSort: false, 
        }},
        columns: [
            {{"title": "SEVERIDADE", "field": "severidade", "formatter": {
                set_color_scheme({
                    "Alta": "#FF0029",
                    "Média": "#FEE465",
                    "Baixa": "#00F18E",
                })
                }, "widthGrow": 12, hozAlign:"center", vertAlign:"middle"}},
            {{"title": "DIFICULDADE", "field": "dificuldade", "formatter": {
                set_color_scheme({
                    "Crítica": "#FF0029",
                    "Alta": "#FF963B",
                    "Média": "#FEE465",
                    "Baixa": "#00F18E",
                })
                }, "widthGrow": 12, hozAlign:"center", vertAlign:"middle"}},
            {{"title": "TECHNICAL CHALLENGE", "field": "technical_challenge", "widthGrow": 50}},
            {{"title": "CATEGORIA", "field": "categoria", "formatter": {
                    category_display
                }, "widthGrow": 20, hozAlign:"center"}},
            {{"title": "QTD", "field": "qtd", "formatter": {
                qtd_display
                }, "widthGrow": 10, hozAlign:"center"}},
            {{"title": "", "field": "toggle", "formatter": {
                    hide_and_show_description_script
                },
                "widthGrow": 5, hozAlign:"center"
            }},
            {{"title": "", "field": "edit", "widthGrow": 5}},
        ]
    }});
    </script>
    """

    return html_table
