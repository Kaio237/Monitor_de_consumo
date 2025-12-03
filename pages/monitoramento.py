from dash import html, dcc, callback, Input, Output, State
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import os
import calendar
import numpy as np
import json

CSV_FILE = "dados.csv"
CONFIG_FILE = "config.json"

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

# CORREÇÃO: Função para obter dados RECENTES de forma padronizada
def obter_dados_recentes_circuito(df, circuito, segundos=15):
    """Obtém dados recentes de um circuito com janela de tempo padronizada"""
    if df.empty:
        return pd.DataFrame()
    
    df_circuito = df[df["circuito"] == circuito]
    if df_circuito.empty:
        return pd.DataFrame()
    
    agora = datetime.now()
    limite = agora - timedelta(seconds=segundos)
    df_recente = df_circuito[df_circuito["timestamp"] >= limite]
    
    return df_recente

cores = {
    "fundo": "#0f1226",
    "painel": "#171827",
    "accent": "#8e44ad",
    "accent2": "#2ea3f2",
    "texto": "#e6e6ee",
    "sub": "#9aa0b4",
    "warning": "#ff6b6b",
    "success": "#27ae60"
}

def hex_to_rgba(hex_color, alpha=0.3):
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return f'rgba({r}, {g}, {b}, {alpha})'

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
    dcc.Store(id="store-dados-processados"),
    
    html.Div([
        html.Div([
            html.Div([
                html.H3("Hoje vs Ontem", style={
                    "color": cores["texto"],
                    "margin": "0 0 15px 0",
                    "fontSize": "16px",
                    "fontWeight": "600"
                }),
                dcc.Graph(
                    id="grafico-hoje-ontem",
                    style={"height": "200px"},
                    config={"displayModeBar": False}
                )
            ])
        ], style={
            "backgroundColor": cores["painel"],
            "padding": "20px",
            "borderRadius": "8px",
            "gridColumn": "span 1"
        }),

        html.Div([
            html.Div([
                html.H3("Esta Semana vs Semana Passada", style={
                    "color": cores["texto"],
                    "margin": "0 0 15px 0",
                    "fontSize": "16px",
                    "fontWeight": "600"
                }),
                dcc.Graph(
                    id="grafico-semana",
                    style={"height": "200px"},
                    config={"displayModeBar": False}
                )
            ])
        ], style={
            "backgroundColor": cores["painel"],
            "padding": "20px",
            "borderRadius": "8px",
            "gridColumn": "span 1"
        }),

        html.Div([
            html.Div([
                html.H3("Este Mês vs Mês Passado", style={
                    "color": cores["texto"],
                    "margin": "0 0 15px 0",
                    "fontSize": "16px",
                    "fontWeight": "600"
                }),
                dcc.Graph(
                    id="grafico-mes",
                    style={"height": "200px"},
                    config={"displayModeBar": False}
                )
            ])
        ], style={
            "backgroundColor": cores["painel"],
            "padding": "20px",
            "borderRadius": "8px",
            "gridColumn": "span 1"
        }),

    ], style={
        "display": "grid",
        "gridTemplateColumns": "repeat(3, 1fr)",
        "gap": "15px",
        "marginBottom": "25px"
    }),

    html.Div([
        html.Div([
            html.H3("Monitoramento em Tempo Real por Circuito", style={
                "color": cores["texto"],
                "margin": "0 0 20px 0",
                "fontSize": "18px",
                "fontWeight": "600"
            }),
            html.Div(id="graficos-circuitos", style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit, minmax(300px, 1fr))",
                "gap": "15px"
            })
        ])
    ], style={
        "backgroundColor": cores["painel"],
        "padding": "25px",
        "borderRadius": "8px"
    }),

    criar_rodape(),

    dcc.Interval(id="interval-component", interval=2000, n_intervals=0)
])

# CALLBACKS

@callback(
    Output("store-dados-processados", "data"),
    [Input("interval-component", "n_intervals")]
)
def atualizar_dados(n):
    df = ler_dados()
    
    if df.empty:
        return {}
    
    dados_processados = processar_dados_comparativos(df)
    
    return dados_processados

@callback(
    [Output("grafico-hoje-ontem", "figure"),
     Output("grafico-semana", "figure"),
     Output("grafico-mes", "figure")],
    [Input("store-dados-processados", "data")]
)
def atualizar_graficos_comparativos(dados_processados):
    if not dados_processados:
        empty_fig = criar_grafico_comparativo_vazio()
        return empty_fig, empty_fig, empty_fig
    
    comparativos = dados_processados.get('comparativos', {})
    
    fig_hoje_ontem = criar_grafico_comparativo_com_percentual(
        ["Hoje", "Ontem"],
        [comparativos.get('hoje', 0), comparativos.get('ontem', 0)],
        comparativos.get('variacao_hoje', 0),
        [cores["accent"], cores["accent2"]],
        custos_reais=[comparativos.get('custo_hoje', 0), comparativos.get('custo_ontem', 0)]
    )
    
    fig_semana = criar_grafico_comparativo_com_percentual(
        ["Esta Semana", "Semana Passada"],
        [comparativos.get('semana_atual', 0), comparativos.get('semana_passada', 0)],
        comparativos.get('variacao_semana', 0),
        [cores["accent"], cores["accent2"]],
        custos_reais=[comparativos.get('custo_semana_atual', 0), comparativos.get('custo_semana_passada', 0)]
    )
    
    fig_mes = criar_grafico_comparativo_com_percentual(
        ["Este Mês", "Mês Passado"],
        [comparativos.get('mes_atual', 0), comparativos.get('mes_passado', 0)],
        comparativos.get('variacao_mes', 0),
        [cores["accent"], cores["accent2"]],
        custos_reais=[comparativos.get('custo_mes_atual', 0), comparativos.get('custo_mes_passado', 0)]
    )
    
    return fig_hoje_ontem, fig_semana, fig_mes

@callback(
    Output("graficos-circuitos", "children"),
    [Input("interval-component", "n_intervals")]
)
def atualizar_graficos_circuitos(n):
    df = ler_dados()
    config = carregar_config()
    preco_kwh = config.get("preco_kwh", 0.75)
    
    if df.empty:
        return html.Div("Carregando dados dos circuitos...", style={"color": cores["sub"]})
    
    circuitos = sorted(df["circuito"].unique())
    graficos = []
    
    for i, circuito in enumerate(circuitos):
        cor = paleta_cores[i % len(paleta_cores)]
        cor_rgba = hex_to_rgba(cor, 0.3)
        
        df_recente = obter_dados_recentes_circuito(df, circuito, segundos=15)
        
        consumo_medio = 0
        custo_hora_medio = 0
        status = "⚫ Desligado"
        cor_status = cores["sub"]
        fig = go.Figure()
        
        if df_recente.empty:
            # Circuito desligado
            fig.update_layout(
                plot_bgcolor=cores["painel"],
                paper_bgcolor=cores["painel"],
                font_color=cores["texto"],
                margin=dict(t=30, b=30, l=40, r=20),
                height=150,
                showlegend=False,
                annotations=[{
                    "text": "Sem dados recentes",
                    "xref": "paper",
                    "yref": "paper",
                    "showarrow": False,
                    "font": {"size": 12, "color": cores["sub"]}
                }],
                xaxis=dict(showgrid=False, showticklabels=False, showline=False),
                yaxis=dict(showgrid=False, showticklabels=False, showline=False),
            )
        else:
            # Dados ativos - manter todo o código do gráfico original
            agora = datetime.now()
            inicio_2h = agora - timedelta(hours=2)
            df_historico = df[(df["circuito"] == circuito) & (df["timestamp"] >= inicio_2h)]
            
            if not df_historico.empty:
                df_historico['minuto_agrupado'] = df_historico['timestamp'].dt.floor('5min')
                consumo_por_tempo = df_historico.groupby('minuto_agrupado')['potencia_W'].mean()
                
                minutos = []
                consumo = []
                custos = []
                
                for minuto in range(0, 121, 5):
                    tempo_alvo = agora - timedelta(minutes=minuto)
                    tempo_alvo = tempo_alvo.replace(second=0, microsecond=0)
                    tempo_alvo = tempo_alvo - timedelta(minutes=tempo_alvo.minute % 5)
                    minutos.append(tempo_alvo.strftime('%H:%M'))
                    
                    consumo_w = consumo_por_tempo.get(tempo_alvo, 0)
                    consumo.append(consumo_w)
                    custo_por_hora = (consumo_w / 1000) * preco_kwh
                    custos.append(custo_por_hora)
                
                minutos = minutos[::-1]
                consumo = consumo[::-1]
                custos = custos[::-1]
                
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=minutos,
                    y=consumo,
                    mode='lines',
                    line=dict(color=cor, width=2),
                    fill='tozeroy',
                    fillcolor=cor_rgba,
                    name="Consumo (W)",
                    yaxis="y1"
                ))
                
                fig.add_trace(go.Scatter(
                    x=minutos,
                    y=custos,
                    mode='lines',
                    line=dict(color="#f39c12", width=1.5, dash='dot'),
                    name="Custo (R$/h)",
                    yaxis="y2"
                ))
                
                fig.update_layout(
                    plot_bgcolor=cores["painel"],
                    paper_bgcolor=cores["painel"],
                    font_color=cores["texto"],
                    margin=dict(t=30, b=30, l=40, r=40),
                    height=150,
                    showlegend=False,
                    xaxis=dict(
                        showgrid=False,
                        showline=False,
                        tickfont=dict(size=9, color=cores["sub"]),
                        tickangle=45,
                        tickmode='array',
                        tickvals=minutos[::4]
                    ),
                    yaxis=dict(
                        title="W",
                        title_font=dict(color=cor, size=10),
                        showgrid=False,
                        showline=False,
                        tickfont=dict(size=9, color=cor),
                        rangemode="tozero",
                        side="left"
                    ),
                    yaxis2=dict(
                        title="R$/h",
                        title_font=dict(color="#f39c12", size=10),
                        showgrid=False,
                        showline=False,
                        tickfont=dict(size=9, color="#f39c12"),
                        rangemode="tozero",
                        overlaying="y",
                        side="right",
                        position=1
                    )
                )
                
                consumo_medio = df_recente["potencia_W"].mean()
                custo_hora_medio = (consumo_medio / 1000) * preco_kwh
                
                if consumo_medio < 5:
                    status = "⚫ Desligado"
                    cor_status = "#666666"
                elif consumo_medio < 500:
                    status = "🟢 Ligado"
                    cor_status = cores["success"]
                else:
                    status = "🟡 Alto"
                    cor_status = "#f39c12"
            else:
                consumo_medio = df_recente["potencia_W"].mean()
                custo_hora_medio = (consumo_medio / 1000) * preco_kwh
                
                if consumo_medio < 5:
                    status = "⚫ Desligado"
                    cor_status = "#666666"
                else:
                    status = "🟢 Ligado"
                    cor_status = cores["success"]
                
                fig.update_layout(
                    plot_bgcolor=cores["painel"],
                    paper_bgcolor=cores["painel"],
                    font_color=cores["texto"],
                    margin=dict(t=30, b=30, l=40, r=20),
                    height=150,
                    showlegend=False,
                    annotations=[{
                        "text": "Dados insuficientes\npara histórico",
                        "xref": "paper",
                        "yref": "paper",
                        "showarrow": False,
                        "font": {"size": 10, "color": cores["sub"]}
                    }],
                    xaxis=dict(showgrid=False, showticklabels=False, showline=False),
                    yaxis=dict(showgrid=False, showticklabels=False, showline=False),
                )

        # CORREÇÃO: Layout com gráfico visível e dados lado a lado
        consumo_kw = consumo_medio / 1000
        
        grafico_card = html.Div([
            # Cabeçalho com nome do circuito e status
            html.Div([
                html.Span(circuito, style={
                    "color": cores["texto"],
                    "fontSize": "14px",
                    "fontWeight": "600"
                }),
                html.Span(status, style={
                    "color": cor_status,
                    "fontSize": "11px",
                    "fontWeight": "500"
                })
            ], style={
                "display": "flex", 
                "justifyContent": "space-between", 
                "alignItems": "center",
                "marginBottom": "15px"
            }),
            
            # Gráfico
            html.Div([
                dcc.Graph(
                    figure=fig,
                    config={"displayModeBar": False},
                    style={"height": "150px"}
                )
            ], style={"marginBottom": "15px"}),
            
            # Dados lado a lado
            html.Div([
                # Consumo (esquerda)
                html.Div([
                    html.Div([
                        html.Div([
                            html.Div(f"{consumo_kw:.3f}", style={
                                "color": cor,
                                "fontSize": "16px",
                                "fontWeight": "700"
                            }),
                            html.Div("W", style={  # ⬅️ AGORA NA MESMA LINHA
                                "color": cores["sub"],
                                "fontSize": "11px",
                                "marginLeft": "2px",
                                "alignSelf": "flex-end",
                                "marginBottom": "2px"
                            })
                        ], style={
                            "display": "flex", 
                            "alignItems": "baseline", 
                            "justifyContent": "center"
                        }),
                    ]),
                    html.Div("Consumo", style={
                        "color": cores["sub"],
                        "fontSize": "10px",
                        "textAlign": "center",
                        "marginTop": "5px"
                    })
                ], style={"flex": "1", "textAlign": "center"}),
                
                # Custo (direita)
                html.Div([
                    html.Div([
                        html.Div([
                            html.Div(f"R$ {custo_hora_medio:.2f}", style={
                                "color": "#f39c12",
                                "fontSize": "14px",
                                "fontWeight": "700"
                            }),
                            html.Div("/h", style={  # ⬅️ AGORA NA MESMA LINHA
                                "color": cores["sub"],
                                "fontSize": "10px",
                                "marginLeft": "2px",
                                "alignSelf": "flex-end", 
                                "marginBottom": "1px"
                            })
                        ], style={
                            "display": "flex", 
                            "alignItems": "baseline", 
                            "justifyContent": "center"
                        }),
                    ]),
                    html.Div("Custo", style={
                        "color": cores["sub"],
                        "fontSize": "10px",
                        "textAlign": "center",
                        "marginTop": "5px"
                    })
                ], style={"flex": "1", "textAlign": "center"})
            ], style={
                "display": "flex", 
                "justifyContent": "space-between",
                "alignItems": "flex-start",
                "gap": "10px"
            })
        ], style={
            "backgroundColor": "#11121b",
            "padding": "15px",
            "borderRadius": "8px",
            "border": f"1px solid {cor}30",
            "height": "280px",  # Altura fixa para consistência
            "display": "flex",
            "flexDirection": "column",
            "justifyContent": "space-between"
        })
        
        graficos.append(grafico_card)
    
    return graficos

# FUNÇÕES AUXILIARES (mantidas iguais)

def criar_grafico_comparativo_com_percentual(categorias, valores_kwh, percentual, cores_barras, custos_reais=None):
    fig = go.Figure()
    
    categorias_expandidas = []
    for cat in categorias:
        categorias_expandidas.extend([f"{cat}\nkWh", f"{cat}\nR$"])
    
    valores_expandidos = []
    cores_expandidas = []
    
    for i, categoria in enumerate(categorias):
        valores_expandidos.append(valores_kwh[i])
        cores_expandidas.append(cores_barras[i])
        
        if custos_reais and i < len(custos_reais):
            valores_expandidos.append(custos_reais[i])
            cores_expandidas.append("#f39c12")
        else:
            valores_expandidos.append(0)
            cores_expandidas.append("#f39c12")
    
    fig.add_trace(go.Bar(
        name="Comparação",
        x=categorias_expandidas,
        y=valores_expandidos,
        marker_color=cores_expandidas,
        width=0.6,
        text=[f"{val:.1f} kWh" if i % 2 == 0 else f"R$ {val:.2f}" for i, val in enumerate(valores_expandidos)],
        textposition='auto',
        textfont=dict(size=10),
        hovertemplate="<b>%{x}</b><br>%{y:.2f}<extra></extra>"
    ))
    
    if percentual != 0:
        cor_percentual = cores["success"] if percentual > 0 else cores["warning"]
        simbolo = "↑" if percentual > 0 else "↓"
        
        bgcolor_rgba = hex_to_rgba(cor_percentual, 0.2)
        
        fig.add_annotation(
            x=0.5,
            y=0.95,
            xref="paper",
            yref="paper",
            text=f"{simbolo} {abs(percentual):.1f}%",
            showarrow=False,
            font=dict(size=14, color=cor_percentual),
            bgcolor=bgcolor_rgba,
            bordercolor=cor_percentual,
            borderwidth=1,
            borderpad=4
        )
    
    for i in range(len(categorias) - 1):
        pos_divisoria = (i * 2) + 1.5
        fig.add_shape(
            type="line",
            x0=pos_divisoria,
            y0=0,
            x1=pos_divisoria,
            y1=1,
            xref="x",
            yref="paper",
            line=dict(color=cores["sub"], width=1, dash="dot"),
        )
    
    fig.update_layout(
        plot_bgcolor=cores["painel"],
        paper_bgcolor=cores["painel"],
        font_color=cores["texto"],
        margin=dict(t=50, b=30, l=30, r=30),
        showlegend=False,
        height=200,
        xaxis=dict(
            showgrid=False,
            tickfont=dict(size=10, color=cores["texto"]),
            tickangle=0
        ),
        yaxis=dict(
            title="Valores",
            title_font=dict(color=cores["texto"], size=10),
            showgrid=True,
            gridcolor="#2a2a3a",
            tickfont=dict(size=10, color=cores["sub"]),
            rangemode="tozero"
        )
    )
    
    return fig

def criar_grafico_comparativo_vazio():
    fig = go.Figure()
    fig.update_layout(
        plot_bgcolor=cores["painel"],
        paper_bgcolor=cores["painel"],
        font_color=cores["texto"],
        annotations=[{
            "text": "Aguardando dados...",
            "xref": "paper",
            "yref": "paper",
            "showarrow": False,
            "font": {"size": 14, "color": cores["sub"]}
        }],
        height=200,
        xaxis=dict(showgrid=False, showticklabels=False, showline=False),
        yaxis=dict(showgrid=False, showticklabels=False, showline=False),
    )
    return fig

def processar_dados_comparativos(df):
    if df.empty:
        return {}
    
    config = carregar_config()
    preco_kwh = config.get("preco_kwh", 0.75)
    
    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    hoje = datetime.now().date()
    ontem = hoje - timedelta(days=1)
    
    semana_atual = hoje.isocalendar().week
    semana_passada = semana_atual - 1
    
    mes_atual = hoje.month
    mes_passado = mes_atual - 1 if mes_atual > 1 else 12
    ano_mes_passado = hoje.year if mes_atual > 1 else hoje.year - 1
    
    consumo_hoje = df[df['timestamp'].dt.date == hoje]['energia_kWh'].sum()
    consumo_ontem = df[df['timestamp'].dt.date == ontem]['energia_kWh'].sum()
    consumo_semana_atual = df[df['timestamp'].dt.isocalendar().week == semana_atual]['energia_kWh'].sum()
    consumo_semana_passada = df[df['timestamp'].dt.isocalendar().week == semana_passada]['energia_kWh'].sum()
    consumo_mes_atual = df[
        (df['timestamp'].dt.month == mes_atual) & 
        (df['timestamp'].dt.year == hoje.year)
    ]['energia_kWh'].sum()
    consumo_mes_passado = df[
        (df['timestamp'].dt.month == mes_passado) & 
        (df['timestamp'].dt.year == ano_mes_passado)
    ]['energia_kWh'].sum()
    
    custo_hoje = consumo_hoje * preco_kwh
    custo_ontem = consumo_ontem * preco_kwh
    custo_semana_atual = consumo_semana_atual * preco_kwh
    custo_semana_passada = consumo_semana_passada * preco_kwh
    custo_mes_atual = consumo_mes_atual * preco_kwh
    custo_mes_passado = consumo_mes_passado * preco_kwh
    
    variacao_hoje = calcular_variacao_percentual(consumo_hoje, consumo_ontem)
    variacao_semana = calcular_variacao_percentual(consumo_semana_atual, consumo_semana_passada)
    variacao_mes = calcular_variacao_percentual(consumo_mes_atual, consumo_mes_passado)
    
    return {
        'comparativos': {
            'hoje': consumo_hoje,
            'ontem': consumo_ontem,
            'semana_atual': consumo_semana_atual,
            'semana_passada': consumo_semana_passada,
            'mes_atual': consumo_mes_atual,
            'mes_passado': consumo_mes_passado,
            'custo_hoje': custo_hoje,
            'custo_ontem': custo_ontem,
            'custo_semana_atual': custo_semana_atual,
            'custo_semana_passada': custo_semana_passada,
            'custo_mes_atual': custo_mes_atual,
            'custo_mes_passado': custo_mes_passado,
            'variacao_hoje': variacao_hoje,
            'variacao_semana': variacao_semana,
            'variacao_mes': variacao_mes
        }
    }

def calcular_variacao_percentual(atual, anterior):
    if anterior == 0:
        return 0
    return ((atual - anterior) / anterior) * 100