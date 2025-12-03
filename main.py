import dash
from dash import dcc, html, Input, Output
from datetime import datetime

# Criar app
app = dash.Dash(__name__)
app.title = "Monitor de Consumo"
app.config.suppress_callback_exceptions = True

# Importar páginas !!!!DEPOIS!!!! de criar o app
from pages.overview import layout as overview_layout
from pages.monitoramento import layout as monitoramento_layout
from pages.relatorios import layout as relatorios_layout
from pages.configuracoes import layout as configuracoes_layout

cores = {
    "fundo": "#0f1226",
    "painel": "#171827",
    "accent": "#8e44ad",
    "accent2": "#2ea3f2",
    "texto": "#e6e6ee",
    "sub": "#9aa0b4",
    "warning": "#ff6b6b"
}

# Layout principal com sidebar
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    dcc.Store(id='circuitos-ocultos', data=[]),
    
    # Sidebar lateral
    html.Div([
        # Logo e título
        html.Div([
            html.H2("Monitor de consumo", style={
                'color': cores["accent"], 
                'marginBottom': '5px',
                'textAlign': 'center',
                'fontSize': '24px',
                'fontWeight': 'bold'
            }),
            html.P("Monitoramento Inteligente", style={
                'color': cores["sub"], 
                'fontSize': '14px',
                'textAlign': 'center',
                'marginBottom': '30px'
            })
        ], style={
            'padding': '30px 20px', 
            'borderBottom': '1px solid #111127'
        }),
        
        # Menu de navegação
        html.Div([
            html.Div([
                html.Div("Overview", style={
                    "padding":"10px",
                    "borderRadius":"8px",
                    "backgroundColor":"#11121b",
                    "marginBottom":"8px",
                    "color": cores["sub"],
                    "cursor": "pointer"
                }, id='nav-overview', n_clicks=0),
                
                html.Div("Monitoramento", style={
                    "padding":"10px",
                    "borderRadius":"8px",
                    "marginBottom":"8px", 
                    "color": cores["sub"],
                    "cursor": "pointer"
                }, id='nav-monitoramento', n_clicks=0),
                
                html.Div("Relatórios", style={
                    "padding":"10px",
                    "borderRadius":"8px",
                    "marginBottom":"8px",
                    "color": cores["sub"],
                    "cursor": "pointer"
                }, id='nav-relatorios', n_clicks=0),
                
                html.Div("Configurações", style={
                    "padding":"10px",
                    "borderRadius":"8px",
                    "marginBottom":"8px",
                    "color": cores["sub"],
                    "cursor": "pointer"
                }, id='nav-configuracoes', n_clicks=0)
            ], style={
                "color": cores["sub"], 
                "fontSize":"14px",
                "padding": "0 15px"
            })
        ], style={'flex': '1'}),
        
        # Status e rodapé
        html.Div([
            html.Hr(style={'borderColor': '#10121a', 'marginBottom': '20px'}),
            html.Div("🟢 Sistema Conectado", style={
                'color': '#27ae60', 
                'fontSize': '12px',
                'marginBottom': '5px'
            }),
            html.Div("Dados em tempo real", style={
                'color': cores["accent2"], 
                'fontSize': '12px',
                'marginBottom': '10px'
            }),
            html.Div(id='sidebar-clock', style={
                'color': cores["sub"], 
                'fontSize': '11px'
            }),
            html.Div("By Kaio S. Silva", style={
                'color': cores["accent2"], 
                'fontSize': '12px',
                'marginBottom': '10px'
            }),
        ], style={'padding': '0 20px 20px 20px'})
    ], style={
        'width': '260px',
        'height': '100vh',
        'backgroundColor': '#0c0e1a',
        'borderRight': '1px solid #111127',
        'display': 'flex',
        'flexDirection': 'column',
        'position': 'fixed',
        'left': '0',
        'top': '0',
        'padding': '20px 0'
    }),
    
    # Conteúdo principal
    html.Div([
        # Header
        html.Div([
            html.Div([
                html.H1(id='page-title', children='Overview', style={
                    'margin': '0',
                    'color': cores["texto"],
                    'fontSize': '28px'
                }),
                html.P(id='page-subtitle', children='Visão geral do sistema', style={
                    'margin': '0',
                    'color': cores["sub"],
                    'fontSize': '16px'
                })
            ]),
            html.Div([
                html.Div(id='live-clock', style={
                    'fontFamily': 'monospace',
                    'fontSize': '18px',
                    'color': cores["accent"],
                    'backgroundColor': 'rgba(142, 68, 173, 0.1)',
                    'padding': '10px 20px',
                    'borderRadius': '25px',
                    'border': f'1px solid {cores["accent"]}'
                }),
                html.Div("Atualização automática", style={
                    'color': '#27ae60', 
                    'fontSize': '12px',
                    'textAlign': 'center',
                    'marginTop': '5px'
                })
            ], style={
                'display': 'flex',
                'flexDirection': 'column',
                'alignItems': 'center'
            })
        ], style={
            'display': 'flex',
            'justifyContent': 'space-between',
            'alignItems': 'center',
            'padding': '25px 30px',
            'backgroundColor': cores["fundo"],
            'borderBottom': '1px solid #111127'
        }),
        
        # Conteúdo da página
        html.Div(id='page-content', style={
            'padding': '20px',
            'minHeight': 'calc(100vh - 120px)',
            'backgroundColor': cores["fundo"],
            'overflowY': 'auto'
        })
    ], style={
        'marginLeft': '260px',
        'backgroundColor': cores["fundo"],
        'minHeight': '100vh',
        'color': cores["texto"],
        'fontFamily': 'Inter, sans-serif'
    }),
    
    # Intervalo para atualizar relógio
    dcc.Interval(id='interval-component', interval=1000, n_intervals=0)
])

# Callback para atualizar relógio
@app.callback(
    [Output('live-clock', 'children'),
     Output('sidebar-clock', 'children')],
    Input('interval-component', 'n_intervals')
)
def update_clock(n):
    current_time = datetime.now().strftime('%H:%M:%S')
    current_date = datetime.now().strftime('%d/%m/%Y')
    return current_time, f"{current_date} {current_time}"

# Callback para trocar páginas
@app.callback(
    [Output('page-content', 'children'),
     Output('page-title', 'children'),
     Output('page-subtitle', 'children'),
     Output('nav-overview', 'style'),
     Output('nav-monitoramento', 'style'),
     Output('nav-relatorios', 'style'),
     Output('nav-configuracoes', 'style')],
    Input('url', 'pathname')
)
def display_page(pathname):
    # Estilos base para os itens do menu
    base_style = {
        "padding": "10px",
        "borderRadius": "8px",
        "marginBottom": "8px",
        "color": cores["sub"],
        "cursor": "pointer"
    }
    
    active_style = {
        "padding": "10px",
        "borderRadius": "8px",
        "backgroundColor": "#11121b",
        "marginBottom": "8px",
        "color": cores["sub"],
        "cursor": "pointer"
    }
    
    # Definir qual página está ativa
    overview_style = active_style if pathname == '/' else base_style
    monitoramento_style = active_style if pathname == '/monitoramento' else base_style
    relatorios_style = active_style if pathname == '/relatorios' else base_style
    configuracoes_style = active_style if pathname == '/configuracoes' else base_style
    
    # Retornar conteúdo e título da página
    if pathname == '/monitoramento':
        return (monitoramento_layout, "Monitoramento", "Monitoramento em tempo real", 
                overview_style, monitoramento_style, relatorios_style, configuracoes_style)
    elif pathname == '/relatorios':
        return (relatorios_layout, "Relatórios", "Relatórios e análises",
                overview_style, monitoramento_style, relatorios_style, configuracoes_style)
    elif pathname == '/configuracoes':
        return (configuracoes_layout, "Configurações", "Configurações do sistema",
                overview_style, monitoramento_style, relatorios_style, configuracoes_style)
    else:
        return (overview_layout, "Overview", "Visão geral do sistema",
                overview_style, monitoramento_style, relatorios_style, configuracoes_style)

# Callback para navegação pelos botões
@app.callback(
    Output('url', 'pathname'),
    [Input('nav-overview', 'n_clicks_timestamp'),
     Input('nav-monitoramento', 'n_clicks_timestamp'),
     Input('nav-relatorios', 'n_clicks_timestamp'),
     Input('nav-configuracoes', 'n_clicks_timestamp')]
)
def navigate(overview_clicks, monitoramento_clicks, relatorios_clicks, configuracoes_clicks):
    ctx = dash.callback_context
    if not ctx.triggered:
        return '/'
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if button_id == 'nav-overview':
        return '/'
    elif button_id == 'nav-monitoramento':
        return '/monitoramento'
    elif button_id == 'nav-relatorios':
        return '/relatorios'
    elif button_id == 'nav-configuracoes':
        return '/configuracoes'
    
    return '/'

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050)