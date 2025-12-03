from dash import html, dcc, callback, Input, Output, State, callback_context, ALL, no_update
import plotly.graph_objs as go
import pandas as pd
from datetime import datetime, timedelta
import os
import calendar
import json

CSV_FILE = "dados.csv"
CONFIG_FILE = "config.json"

def ler_dados():
    if not os.path.exists(CSV_FILE):
        return pd.DataFrame()

    try:
        df = pd.read_csv(CSV_FILE)
        if "timestamp" not in df.columns:
            df["timestamp"] = pd.to_datetime(df["data"] + " " + df["hora"], format="%d/%m/%Y %H:%M:%S", errors="coerce")
        return df
    except:
        return pd.DataFrame()

def carregar_config():
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
                if "preco_kwh" not in config:
                    config["preco_kwh"] = 0.75
                return config
    except Exception as e:
        print(f"Erro ao carregar configurações: {e}")
    
    return {"preco_kwh": 0.75}

cores = {
    "fundo": "#0f1226",
    "painel": "#171827",
    "accent": "#8e44ad",
    "accent2": "#2ea3f2",
    "texto": "#e6e6ee",
    "sub": "#9aa0b4",
    "warning": "#ff6b6b"
}

paleta_cores = ["#8e44ad", "#2ea3f2", "#e74c3c", "#f39c12", "#27ae60", "#9b59b6"]

def criar_rodape():
    return html.Footer([
        html.Div([
            html.Div([
                html.H4("Monitor de consumo", style={
                    "color": cores["accent"], 
                    "marginBottom": "10px",
                    "fontSize": "18px"
                }),
                html.P("Sistema Inteligente de Monitoramento de Energia", style={
                    "color": cores["sub"], 
                    "fontSize": "14px",
                    "marginBottom": "8px"
                }),
                html.P("Desenvolvido com muita preça S2 dechamos pra cima da hora como sempre ;)", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "0"
                })
            ], style={"flex": "1", "paddingRight": "20px"}),
            
            html.Div([
                html.H4("Contato", style={
                    "color": cores["accent"], 
                    "marginBottom": "10px",
                    "fontSize": "18px"
                }),
                html.P("kaio.siqueira.18.6@gmail.com", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "5px"
                }),
                html.P("(31) 97249-0962", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "5px"
                }),
                html.P("https://github.com/Kaio237", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "0"
                })
            ], style={"flex": "1", "paddingRight": "20px"}),
            
            html.Div([
                html.H4("Tecnologias", style={
                    "color": cores["accent"], 
                    "marginBottom": "10px",
                    "fontSize": "18px"
                }),
                html.P("• Python & Dash", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "3px"
                }),
                html.P("• Plotly & Pandas", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "3px"
                }),
                html.P("• Sensores IoT", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "3px"
                }),
                html.P("• Análise em Tempo Real", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "0"
                })
            ], style={"flex": "1", "paddingRight": "20px"}),
            
            html.Div([
                html.H4("Suporte", style={
                    "color": cores["accent"], 
                    "marginBottom": "10px",
                    "fontSize": "18px"
                }),
                html.P("Documentação, não tem pai", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "5px",
                    "cursor": "pointer"
                }),
                html.P("Não Reportar Bug", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "5px", 
                    "cursor": "pointer"
                }),
                html.P("Por fim, não Sugerir Melhoria S2", style={
                    "color": cores["sub"], 
                    "fontSize": "12px",
                    "marginBottom": "0",
                    "cursor": "pointer"
                })
            ], style={"flex": "1"})
        ], style={
            "display": "flex",
            "justifyContent": "space-between",
            "flexWrap": "wrap",
            "gap": "20px",
            "marginBottom": "20px"
        }),
        
        html.Hr(style={
            "borderColor": cores["accent"] + "20", 
            "margin": "20px 0",
            "width": "100%"
        }),
        
        html.Div([
            html.P("© 2025 Kaio S. Silva. Todos os direitos reservados.", style={
                "color": cores["sub"], 
                "fontSize": "12px",
                "margin": "0"
            }),
            html.P("Versão 2.21.0 | Creaede by S. Silva", style={
                "color": cores["sub"], 
                "fontSize": "12px", 
                "margin": "0"
            })
        ], style={
            "display": "flex",
            "justifyContent": "space-between",
            "alignItems": "center",
            "width": "100%",
            "flexWrap": "wrap",
            "gap": "10px"
        })
    ], style={
        "backgroundColor": cores["painel"],
        "padding": "30px",
        "marginTop": "50px",
        "borderTop": f"1px solid {cores['accent']}20",
        "width": "100%"
    })

layout = html.Div([
    dcc.Store(id="store-ocultos", data=[]),
    dcc.Store(id="store-alertas-confirmados", data=[]),
    dcc.Store(id="store-dicas", data=[]),
    
    html.Div(id="notificacoes-dicas", style={
        "position": "fixed",
        "bottom": "20px",
        "left": "20px",
        "zIndex": "1000",
        "maxWidth": "400px"
    }),
    
    html.Div([
        html.Div([
            html.H3("Consumo em Tempo Real", style={
                "color": cores["accent"],
                "marginBottom": "20px",
                "fontSize": "20px",
                "fontWeight": "600"
            }),
            html.Div(id="circuit-cards", style={
                "display": "flex",
                "gap": "15px",
                "flexWrap": "wrap"
            })
        ], style={
            "backgroundColor": cores["painel"],
            "padding": "25px",
            "borderRadius": "12px",
            "flex": "3",
            "minHeight": "400px",
            "boxShadow": "0 4px 20px rgba(0, 0, 0, 0.3)"
        }),

        html.Div([
            html.H3("Distribuição por Circuito", style={
                "color": cores["accent"],
                "marginBottom": "15px",
                "fontSize": "20px",
                "textAlign": "center",
                "fontWeight": "600"
            }),
            dcc.Graph(id="pie-chart", config={"displayModeBar": False}, style={"height": "250px"}),
            
            html.Div(id="pie-chart-status", children=[
                html.Span("🟢", style={"marginRight": "8px"}),
                html.Span("Atualizando em tempo real", style={
                    "color": "#27ae60",
                    "fontSize": "12px",
                    "fontWeight": "500"
                })
            ], style={
                "display": "flex",
                "alignItems": "center",
                "justifyContent": "center",
                "marginTop": "10px"
            })
        ], style={
            "backgroundColor": cores["painel"],
            "padding": "20px",
            "borderRadius": "12px",
            "flex": "1",
            "minHeight": "400px",
            "display": "flex",
            "flexDirection": "column",
            "boxShadow": "0 4px 20px rgba(0, 0, 0, 0.3)"
        })
    ], style={
        "display": "flex", 
        "gap": "20px", 
        "marginBottom": "30px",
        "alignItems": "stretch"
    }),

    html.Div([
        html.Div([
            html.Div([
                html.H3("Histórico de Consumo Anual", style={
                    "color": cores["texto"],
                    "margin": "0",
                    "fontSize": "20px",
                    "fontWeight": "600"
                }),

                html.Div([
                    html.Span("Clique para mostrar/ocultar no gráfico: ", style={
                        "color": cores["sub"],
                        "fontSize": "14px",
                        "marginRight": "10px"
                    }),

                    html.Div(id="legenda-interativa", style={
                        "display": "flex",
                        "gap": "10px",
                        "flexWrap": "wrap"
                    })
                ], style={
                    "display": "flex", 
                    "alignItems": "center", 
                    "flexWrap": "wrap"
                }),

            ], style={
                "display": "flex",
                "justifyContent": "space-between",
                "alignItems": "center",
                "marginBottom": "20px",
                "flexWrap": "wrap",
                "gap": "15px"
            }),

            dcc.Graph(
                id="historico-chart",
                style={"height": "400px"},
                config={"displayModeBar": False}
            )
        ], style={
            "backgroundColor": cores["painel"],
            "padding": "25px",
            "borderRadius": "12px",
            "width": "100%",
            "boxShadow": "0 4px 20px rgba(0, 0, 0, 0.3)"
        })
    ], style={"marginBottom": "30px"}),

    html.Div([
        html.Div([
            html.H3("Informações dos Circuitos", style={
                "color": cores["accent"],
                "marginBottom": "20px",
                "fontSize": "18px",
                "fontWeight": "600"
            }),
            html.Div(id="circuit-info-cards", style={
                "maxHeight": "300px",
                "overflowY": "auto"
            })
        ], style={
            "backgroundColor": cores["painel"],
            "padding": "25px",
            "borderRadius": "12px",
            "flex": "1",
            "boxShadow": "0 4px 20px rgba(0, 0, 0, 0.3)"
        }),

        html.Div([
            html.H3("Alertas do Sistema", style={
                "color": cores["warning"],
                "marginBottom": "20px",
                "fontSize": "18px",
                "fontWeight": "600"
            }),
            html.Div(id="alertas-sistema", children=[
                html.Div("Analisando dados do sistema...", style={
                    "color": cores["sub"],
                    "padding": "10px",
                    "textAlign": "center",
                    "fontStyle": "italic"
                })
            ])
        ], style={
            "backgroundColor": cores["painel"],
            "padding": "25px",
            "borderRadius": "12px",
            "flex": "1",
            "boxShadow": "0 4px 20px rgba(0, 0, 0, 0.3)"
        })
    ], style={
        "display": "flex",
        "gap": "20px",
        "marginBottom": "30px",
        "alignItems": "stretch"
    }),

    criar_rodape(),

    dcc.Interval(id="interval-component", interval=2000, n_intervals=0),
    dcc.Interval(id="interval-dicas", interval=10000, n_intervals=0)
])

# 1) CALLBACK QUE ATUALIZA A LEGENDA INTERATIVA

@callback(
    Output("legenda-interativa", "children"),
    Input("store-ocultos", "data")
)
def atualizar_legenda(ocultos):
    df = ler_dados()
    if df.empty:
        return [html.Div("Aguardando dados...", style={"color": cores["sub"]})]

    circuitos = sorted(df["circuito"].unique())
    legenda_items = []

    for i, circuito in enumerate(circuitos):
        cor = paleta_cores[i % len(paleta_cores)]
        esta_oculto = circuito in ocultos

        item = html.Div([
            html.Span(
                "●" if not esta_oculto else "○",
                style={
                    "color": cor if not esta_oculto else "#666",
                    "fontSize": "16px",
                    "marginRight": "5px"
                }
            ),
            html.Span(
                circuito,
                id={"type": "toggle-circuito", "index": circuito},
                n_clicks=0,
                style={
                    "color": cores["texto"] if not esta_oculto else "#666",
                    "backgroundColor": f"{cor}20" if not esta_oculto else "#2a2a3a",
                    "padding": "6px 12px",
                    "borderRadius": "15px",
                    "fontSize": "13px",
                    "cursor": "pointer",
                    "border": f"1px solid {cor}" if not esta_oculto else "1px solid #444",
                    "opacity": "1" if not esta_oculto else "0.5",
                    "transition": "all 0.3s ease",
                    "fontWeight": "500"
                }
            )
        ], style={"display": "flex", "alignItems": "center"})

        legenda_items.append(item)

    return legenda_items

# 2) CALLBACK PARA TOGGLE MANUAL

@callback(
    Output("store-ocultos", "data"),
    Input({"type": "toggle-circuito", "index": ALL}, "n_clicks"),
    State("store-ocultos", "data"),
    prevent_initial_call=True
)
def toggle_circuito(n_clicks, ocultos):
    if not callback_context.triggered:
        return no_update

    triggered = callback_context.triggered[0]
    trigger_id = triggered["prop_id"].split(".")[0]

    try:
        circuito = json.loads(trigger_id)["index"]
    except:
        return no_update

    idx = [i for i, c in enumerate(callback_context.inputs_list[0]) 
           if c["id"]["index"] == circuito][0]

    if n_clicks[idx] == 0:
        return no_update

    if circuito in ocultos:
        ocultos.remove(circuito)
        print(f"{circuito} MOSTRADO no gráfico histórico")
    else:
        ocultos.append(circuito)
        print(f"{circuito} OCULTO no gráfico histórico")

    return ocultos

# 3) CALLBACK PRINCIPAL - DETECÇÃO RÁPIDA DE DESLIGAMENTO (5 SEGUNDOS)

@callback(
    [Output("circuit-cards", "children"),
     Output("pie-chart", "figure"),
     Output("pie-chart-status", "children"),
     Output("historico-chart", "figure")],
    [Input("interval-component", "n_intervals"),
     Input("store-ocultos", "data")]
)
def update_graficos(n, ocultos):
    df = ler_dados()
    config = carregar_config()
    preco_kwh = config.get("preco_kwh", 0.75)

    if df.empty:
        empty_fig = go.Figure()
        empty_fig.update_layout(
            plot_bgcolor=cores["painel"],
            paper_bgcolor=cores["painel"],
            font_color=cores["texto"],
            annotations=[{
                "text": "Aguardando dados...",
                "xref": "paper",
                "yref": "paper",
                "showarrow": False,
                "font": {"size": 16, "color": cores["sub"]}
            }],
            xaxis=dict(showgrid=False, showticklabels=False, showline=False),
            yaxis=dict(showgrid=False, showticklabels=False, showline=False),
        )
        
        empty_card = html.Div("Aguardando dados...", style={
            "color": cores["sub"],
            "textAlign": "center",
            "width": "100%",
            "padding": "40px"
        })
        
        status_pie = [
            html.Span("🟡", style={"marginRight": "8px"}),
            html.Span("Aguardando dados...", style={
                "color": "#f39c12",
                "fontSize": "12px",
                "fontWeight": "500"
            })
        ]
        
        return empty_card, empty_fig, status_pie, empty_fig

    # CARDS - DETECÇÃO RÁPIDA (5 SEGUNDOS)
    circuitos = sorted(df["circuito"].unique())
    cards = []
    
    for circuito in circuitos:
        df_c = df[df["circuito"] == circuito]
        if df_c.empty:
            continue

        # DETECÇÃO RÁPIDA: Verificar se há dados nos últimos 5 segundos
        agora = datetime.now()
        limite_rapido = agora - timedelta(seconds=15)
        df_recente_rapido = df_c[df_c["timestamp"] >= limite_rapido]
        
        if df_recente_rapido.empty:
            # CIRCUITO DESLIGADO (sem dados nos últimos 5 segundos)
            cor_borda = "#666666"
            status = "⚫ Desligado"
            potencia_w = 0
        else:
            # Circuito ativo - usar último dado
            ultimo_dado = df_recente_rapido.iloc[-1]
            potencia_w = ultimo_dado.get("potencia_W", 0)
            
            # Definir status baseado na potência atual
            if potencia_w < 5:
                cor_borda = "#666666"
                status = "⚫ Desligado"
            elif potencia_w < 500:
                cor_borda = "#27ae60"
                status = "🟢 Ligado"
            elif potencia_w < 2000:
                cor_borda = "#f39c12"
                status = "🟡 Moderado"
            else:
                cor_borda = "#e74c3c"
                status = "🔴 Alto"

        # Cálculos de custo
        df_circuito_total = df[df["circuito"] == circuito]
        energia_total = df_circuito_total["energia_kWh"].sum()
        custo_total = energia_total * preco_kwh
        custo_hora = (potencia_w / 1000) * preco_kwh
        potencia_kw = potencia_w / 1000

        card = html.Div([
            html.Div([
                html.Div([
                    html.Span("⚡", style={"fontSize": "20px", "marginRight": "8px"}),
                    html.Span(circuito, style={
                        "fontSize": "16px",
                        "fontWeight": "bold",
                        "color": cores["texto"]
                    })
                ], style={"display": "flex", "alignItems": "center"}),
                html.Div(status, style={
                    "backgroundColor": f"{cor_borda}20",
                    "color": cor_borda,
                    "padding": "4px 10px",
                    "borderRadius": "12px",
                    "fontSize": "11px",
                    "fontWeight": "bold",
                    "border": f"1px solid {cor_borda}"
                })
            ], style={
                "display": "flex", 
                "justifyContent": "space-between", 
                "alignItems": "center",
                "marginBottom": "15px"
            }),
            
            html.Div([
                html.Div(f"{potencia_kw:.2f}", style={
                    "fontSize": "28px", 
                    "fontWeight": "bold", 
                    "color": cores["texto"],
                    "lineHeight": "1"
                }),
                html.Div("kW", style={
                    "fontSize": "14px", 
                    "color": cores["sub"], 
                    "marginLeft": "5px"
                })
            ], style={
                "display": "flex", 
                "alignItems": "baseline", 
                "marginBottom": "10px"
            }),
            
            html.Div([
                html.Div([
                    html.Div(f"R$ {custo_total:.2f}", style={
                        "fontSize": "12px", 
                        "color": "#f39c12",
                        "fontWeight": "500"
                    }),
                    html.Div("Custo Total", style={
                        "fontSize": "10px", 
                        "color": cores["sub"], 
                        "opacity": "0.7"
                    })
                ]),
                html.Div([
                    html.Div(f"R$ {custo_hora:.2f}/h", style={
                        "fontSize": "12px", 
                        "color": cores["sub"],
                        "fontWeight": "500"
                    }),
                    html.Div("Custo Hora", style={
                        "fontSize": "10px", 
                        "color": cores["sub"], 
                        "opacity": "0.7"
                    })
                ])
            ], style={
                "display": "grid", 
                "gridTemplateColumns": "1fr 1fr", 
                "gap": "10px",
                "marginTop": "15px"
            }),
            
            html.Div([
                html.Div(style={
                    "width": f"{min(potencia_kw * 20, 100)}%", 
                    "height": "4px", 
                    "backgroundColor": cor_borda, 
                    "borderRadius": "2px"
                })
            ], style={
                "width": "100%", 
                "height": "4px", 
                "backgroundColor": "#2a2a3a", 
                "borderRadius": "2px", 
                "marginTop": "15px", 
                "overflow": "hidden"
            })
        ], style={
            "backgroundColor": "#11121b", 
            "padding": "20px", 
            "borderRadius": "10px", 
            "border": f"2px solid {cor_borda}",
            "minWidth": "250px",
            "flex": "1",
            "minHeight": "180px",
            "display": "flex",
            "flexDirection": "column",
            "justifyContent": "space-between",
            "boxShadow": "0 4px 12px rgba(0, 0, 0, 0.2)",
            "transition": "all 0.3s ease"
        })

        cards.append(card)

    cards_div = html.Div(cards, style={"display": "flex", "gap": "15px", "flexWrap": "wrap"})

    # GRÁFICO PIZZA - MANTÉM 5 MINUTOS (CONSERVA DADOS POR MAIS TEMPO)
    agora = datetime.now()
    limite_tempo_pizza = agora - timedelta(minutes=5)  # 5 MINUTOS para pizza
    
    df_recente_pizza = df[df["timestamp"] >= limite_tempo_pizza] if not df.empty else pd.DataFrame()
    
    if not df_recente_pizza.empty:
        totais = {}
        for circuito in circuitos:
            df_c = df_recente_pizza[df_recente_pizza["circuito"] == circuito]
            if not df_c.empty:
                totais[circuito] = df_c["potencia_W"].mean()
            else:
                totais[circuito] = 0
        
        consumo_total = sum(totais.values())
        
        if consumo_total > 0.1:
            labels = list(totais.keys())
            values = list(totais.values())
            
            pie_fig = go.Figure(data=[go.Pie(
                labels=labels, 
                values=values, 
                hole=0.6,
                marker=dict(colors=[paleta_cores[i % len(paleta_cores)] for i in range(len(labels))]),
                textinfo='percent+label',
                textposition='inside',
                textfont=dict(
                    color=cores["texto"], 
                    size=11,
                    family="Arial"
                ),
                hovertemplate='<b>%{label}</b><br>%{value:.1f}W (%{percent})<extra></extra>',
                pull=[0.02] * len(labels),
                rotation=0,
                direction='clockwise',
                sort=False
            )])
            
            pie_fig.update_layout(
                margin=dict(t=20, b=20, l=20, r=20),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color=cores["texto"],
                showlegend=False,
                height=250,
                annotations=[dict(
                    text=f'<b>Tempo Real</b><br>{sum(values):.1f}W', 
                    x=0.5, 
                    y=0.5, 
                    font_size=12, 
                    showarrow=False,
                    font=dict(color=cores["texto"])
                )],
                uniformtext=dict(
                    minsize=10,
                    mode='hide'
                )
            )
            
            status_pie = [
                html.Span("🟢", style={"marginRight": "8px"}),
                html.Span("Atualizando em tempo real", style={
                    "color": "#27ae60",
                    "fontSize": "12px",
                    "fontWeight": "500"
                })
            ]
        else:
            pie_fig = go.Figure()
            pie_fig.update_layout(
                plot_bgcolor=cores["painel"],
                paper_bgcolor=cores["painel"],
                font_color=cores["texto"],
                annotations=[{
                    "text": "Sem consumo ativo\n(últimos 5 minutos)",
                    "xref": "paper",
                    "yref": "paper",
                    "showarrow": False,
                    "font": {"size": 14, "color": cores["sub"]}
                }],
                xaxis=dict(showgrid=False, showticklabels=False, showline=False),
                yaxis=dict(showgrid=False, showticklabels=False, showline=False),
                height=250
            )
            
            status_pie = [
                html.Span("🟡", style={"marginRight": "8px"}),
                html.Span("Aguardando consumo ativo", style={
                    "color": "#f39c12",
                    "fontSize": "12px",
                    "fontWeight": "500"
                })
            ]
    else:
        pie_fig = go.Figure()
        pie_fig.update_layout(
            plot_bgcolor=cores["painel"],
            paper_bgcolor=cores["painel"],
            font_color=cores["texto"],
            annotations=[{
                "text": "Sem dados recentes\n(últimos 5 minutos)",
                "xref": "paper",
                "yref": "paper",
                "showarrow": False,
                "font": {"size": 14, "color": cores["sub"]}
            }],
            xaxis=dict(showgrid=False, showticklabels=False, showline=False),
            yaxis=dict(showgrid=False, showticklabels=False, showline=False),
            height=250
        )
        
        status_pie = [
            html.Span("🔴", style={"marginRight": "8px"}),
            html.Span("Sem dados recentes", style={
                "color": "#e74c3c",
                "fontSize": "12px",
                "fontWeight": "500"
            })
        ]

    # GRÁFICO HISTÓRICO
    historico_fig = go.Figure()
    ano = df["timestamp"].dt.year.max()
    df_ano = df[df["timestamp"].dt.year == ano]

    meses = [calendar.month_abbr[i] for i in range(1, 13)]

    circuitos_visiveis = [c for c in circuitos if c not in ocultos]
    
    if not circuitos_visiveis:
        historico_fig.update_layout(
            plot_bgcolor=cores["painel"],
            paper_bgcolor=cores["painel"],
            font_color=cores["texto"],
            annotations=[{
                "text": "Todos os circuitos estão ocultos",
                "xref": "paper",
                "yref": "paper",
                "showarrow": False,
                "font": {"size": 16, "color": cores["sub"]}
            }],
            xaxis=dict(showgrid=False, showticklabels=False, showline=False),
            yaxis=dict(showgrid=False, showticklabels=False, showline=False),
            height=400
        )
    else:
        for circuito in circuitos_visiveis:
            df_c = df_ano[df_ano["circuito"] == circuito]
            if df_c.empty:
                continue

            df_m = df_c.groupby(df_c["timestamp"].dt.month)["potencia_W"].mean() / 1000
            valores = [df_m.get(i, 0) for i in range(1, 13)]

            cor = paleta_cores[circuitos.index(circuito) % len(paleta_cores)]

            historico_fig.add_trace(go.Scatter(
                x=meses,
                y=valores,
                mode="lines+markers",
                line=dict(color=cor, width=3, shape='spline'),
                marker=dict(size=6, color=cor),
                name=circuito,
                fill='tozeroy',
                fillcolor=f'rgba({int(cor[1:3], 16)}, {int(cor[3:5], 16)}, {int(cor[5:7], 16)}, 0.1)',
                hovertemplate=f'<b>{circuito}</b><br>%{{x}}<br>%{{y:.2f}} kWh<extra></extra>'
            ))

        historico_fig.update_layout(
            plot_bgcolor=cores["painel"],
            paper_bgcolor=cores["painel"],
            font_color=cores["texto"],
            margin=dict(t=40, b=60, l=60, r=40),
            hovermode='x unified',
            xaxis=dict(
                showgrid=True,
                gridcolor="#2a2a3a",
                gridwidth=1,
                showline=True,
                linecolor=cores["sub"],
                linewidth=1,
                title="",
                tickfont=dict(color=cores["texto"], size=11)
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor="#2a2a3a",
                gridwidth=1,
                showline=True,
                linecolor=cores["sub"],
                linewidth=1,
                title="Consumo Médio (kWh)",
                title_font=dict(color=cores["sub"], size=12),
                tickformat=".1f",
                rangemode="tozero",
                tickfont=dict(color=cores["texto"], size=11)
            ),
            showlegend=False,
            height=400
        )

    return cards_div, pie_fig, status_pie, historico_fig

# 4) CALLBACKS PARA INFORMAÇÕES DOS CIRCUITOS - DETECÇÃO RÁPIDA (5 SEGUNDOS)

@callback(
    Output("circuit-info-cards", "children"),
    Input("interval-component", "n_intervals")
)
def update_info_circuitos(n):
    df = ler_dados()
    config = carregar_config()
    preco_kwh = config.get("preco_kwh", 0.75)
    
    if df.empty:
        return [html.Div("Aguardando dados...", style={"color": cores["sub"]})]

    circuitos = sorted(df["circuito"].unique())
    info_cards = []
    
    for circuito in circuitos:
        df_circuito = df[df["circuito"] == circuito]
        
        if df_circuito.empty:
            continue
            
        # DETECÇÃO RÁPIDA: Verificar dados dos últimos 5 segundos
        agora = datetime.now()
        limite_rapido = agora - timedelta(seconds=15)
        df_recente_rapido = df_circuito[df_circuito["timestamp"] >= limite_rapido]
        
        if df_recente_rapido.empty:
            # Circuito desligado (sem dados nos últimos 5 segundos)
            status = "⚫ Desligado"
            status_cor = "#666666"
            potencia_atual = 0
        else:
            # Circuito ativo
            potencia_atual = df_recente_rapido["potencia_W"].iloc[-1]
            if potencia_atual < 5:
                status = "⚫ Desligado"
                status_cor = "#666666"
            elif potencia_atual < 500:
                status = "🟢 Ligado"
                status_cor = "#27ae60"
            else:
                status = "🟡 Alto"
                status_cor = "#f39c12"
        
        # Cálculos de custo
        consumo_total = df_circuito["energia_kWh"].sum()
        custo_total = consumo_total * preco_kwh
        custo_mensal_estimado = (potencia_atual * 720 * preco_kwh / 1000)
        
        info_card = html.Div([
            html.Div([
                html.Span("⚡", style={"fontSize": "16px", "marginRight": "8px"}),
                html.Span(circuito, style={
                    "fontSize": "14px",
                    "fontWeight": "bold",
                    "color": cores["texto"]
                })
            ], style={"display": "flex", "alignItems": "center", "marginBottom": "8px"}),
            
            html.Div([
                html.Div([
                    html.Span(f"R$ {custo_total:.2f}", style={"fontSize": "12px", "color": "#f39c12", "fontWeight": "bold"}),
                    html.Span(" total", style={"fontSize": "10px", "color": cores["sub"], "marginLeft": "4px"})
                ], style={"marginBottom": "5px"}),
                html.Div([
                    html.Span(f"R$ {custo_mensal_estimado:.2f}", style={"fontSize": "12px", "color": cores["sub"]}),
                    html.Span("/mês est.", style={"fontSize": "10px", "color": cores["sub"], "marginLeft": "4px"})
                ], style={"marginBottom": "5px"}),
                html.Div([
                    html.Span(status, style={"fontSize": "12px", "color": status_cor, "fontWeight": "bold"})
                ])
            ])
        ], style={
            "backgroundColor": "#11121b",
            "padding": "15px",
            "borderRadius": "8px",
            "marginBottom": "10px",
            "border": f"1px solid {cores['accent']}20"
        })
        
        info_cards.append(info_card)

    return info_cards

# 5) CALLBACKS PARA ALERTAS - DETECÇÃO RÁPIDA (5 SEGUNDOS)

@callback(
    Output("alertas-sistema", "children"),
    Input("interval-component", "n_intervals")
)
def update_alertas(n):
    df = ler_dados()
    
    if df.empty:
        return [html.Div("Sistema inicializando...", style={"color": cores["sub"]})]

    alertas = []
    agora = datetime.now()
    
    # Verificar circuitos desligados (5 SEGUNDOS)
    for circuito in df["circuito"].unique():
        df_circuito = df[df["circuito"] == circuito]
        
        if df_circuito.empty:
            continue
            
        # Verificar se há dados nos últimos 5 segundos
        limite_rapido = agora - timedelta(seconds=15)
        df_recente = df_circuito[df_circuito["timestamp"] >= limite_rapido]
        
        if df_recente.empty:
            # Circuito desligado há mais de 5 segundos
            alerta_texto = f"{circuito} desconectado/desligado"
            alertas.append(html.Div([
                html.Span("", style={"marginRight": "8px"}),
                html.Span(alerta_texto, style={"fontWeight": "bold"})
            ], style={
                "color": "#666666",
                "padding": "8px",
                "borderLeft": "3px solid #666666",
                "backgroundColor": "#66666620",
                "marginBottom": "8px",
                "borderRadius": "4px"
            }))
    
    # Verificar picos de consumo apenas em circuitos ativos
    for circuito in df["circuito"].unique():
        df_circuito = df[df["circuito"] == circuito]
        
        if len(df_circuito) < 10:
            continue
            
        # Verificar se circuito está ativo (dados nos últimos 5 segundos)
        limite_rapido = agora - timedelta(seconds=20)
        df_recente = df_circuito[df_circuito["timestamp"] >= limite_rapido]
        
        if df_recente.empty:
            continue  # Pular circuitos desligados
            
        potencia_media = df_circuito["potencia_W"].mean()
        potencia_std = df_circuito["potencia_W"].std()
        ultima_potencia = df_recente["potencia_W"].iloc[-1]
        
        # Alerta para picos repentinos
        if ultima_potencia > potencia_media + 2 * potencia_std:
            alerta_texto = f"Pico de consumo em {circuito}: {ultima_potencia:.0f}W (normal: {potencia_media:.0f}W)"
            alertas.append(html.Div([
                html.Span("⚠️", style={"marginRight": "8px"}),
                html.Span(alerta_texto, style={"fontWeight": "bold"})
            ], style={
                "color": cores["warning"],
                "padding": "8px",
                "borderLeft": f"3px solid {cores['warning']}",
                "backgroundColor": f"{cores['warning']}20",
                "marginBottom": "8px",
                "borderRadius": "4px"
            }))
    
    if not alertas:
        alertas = [html.Div("Sistema operando normalmente", style={
            "color": "#27ae60",
            "padding": "8px",
            "borderLeft": "3px solid #27ae60",
            "backgroundColor": "#27ae6020",
            "marginBottom": "8px",
            "borderRadius": "4px"
        })]
    
    return alertas

# 6) CALLBACKS PARA DICAS INTELIGENTES (NOTIFICAÇÕES)

@callback(
    [Output("store-dicas", "data"),
     Output("notificacoes-dicas", "children")],
    [Input("interval-dicas", "n_intervals")],
    [State("store-dicas", "data")]
)
def gerar_e_mostrar_dicas(n_dicas, dicas_anteriores):
    df = ler_dados()
    if df.empty:
        return [], []
    
    config = carregar_config()
    preco_kwh = config.get("preco_kwh", 0.75)
    
    novas_dicas = []
    if n_dicas % 5 == 0:
        novas_dicas = analisar_padroes_consumo(df, preco_kwh)
    
    todas_dicas = (dicas_anteriores or []) + novas_dicas
    if len(todas_dicas) > 2:
        todas_dicas = todas_dicas[-2:]
    
    notificacoes = []
    for i, dica in enumerate(todas_dicas):
        notificacoes.append(criar_notificacao(dica, i))
    
    return todas_dicas, notificacoes

def analisar_padroes_consumo(df, preco_kwh):
    dicas = []
    
    if df.empty:
        return dicas
    
    consumo_por_circuito = df.groupby("circuito")["energia_kWh"].sum()
    if not consumo_por_circuito.empty:
        maior_consumidor = consumo_por_circuito.idxmax()
        maior_consumo = consumo_por_circuito.max()
        consumo_total = consumo_por_circuito.sum()
        percentual = (maior_consumo / consumo_total) * 100
        
        if percentual > 40:
            dicas.append(f"⚡ **{maior_consumidor}** consome {percentual:.1f}% da energia - Otimize este circuito!")
    
    df["hora"] = df["timestamp"].dt.hour
    consumo_por_hora = df.groupby("hora")["potencia_W"].mean()
    
    if not consumo_por_hora.empty:
        hora_pico = consumo_por_hora.idxmax()
        consumo_pico = consumo_por_hora.max()
        consumo_medio = consumo_por_hora.mean()
        
        if consumo_pico > consumo_medio * 1.5 and hora_pico >= 18 and hora_pico <= 21:
            dicas.append(f"**Pico às {hora_pico:02d}:00h** - Considere reduzir consumo neste horário")
    
    agora = datetime.now()
    df_ultima_hora = df[df["timestamp"] >= agora - timedelta(hours=1)]
    consumo_standby = df_ultima_hora[df_ultima_hora["potencia_W"].between(5, 50)]["potencia_W"].sum()
    
    if consumo_standby > 200:
        custo_mensal_standby = (consumo_standby * 24 * 30 * preco_kwh) / 1000
        dicas.append(f"**Alto consumo standby** - Custa R$ {custo_mensal_standby:.2f}/mês")
    
    for circuito in df["circuito"].unique():
        df_circuito = df[df["circuito"] == circuito]
        df_ligado = df_circuito[df_circuito["potencia_W"] > 10]
        
        if not df_ligado.empty:
            tempo_ligado = (agora - df_ligado["timestamp"].min()).total_seconds() / 3600
            if tempo_ligado > 48:
                dicas.append(f"**{circuito} sempre ligado** - Há {tempo_ligado:.0f}h")
                break
    
    return dicas[:2]

def criar_notificacao(mensagem, index):
    return html.Div([
        html.Div([
            html.Div(mensagem, style={
                "color": cores["texto"],
                "fontSize": "14px",
                "padding": "12px",
                "lineHeight": "1.4"
            })
        ], style={
            "backgroundColor": cores["painel"],
            "borderRadius": "8px",
            "border": f"2px solid {cores['accent']}",
            "marginBottom": "10px",
            "boxShadow": "0 4px 12px rgba(0,0,0,0.3)",
            "animation": f"fadeInOut 10s ease-in-out {index * 0.3}s both"
        })
    ])