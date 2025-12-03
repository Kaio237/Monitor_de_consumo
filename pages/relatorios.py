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
    dcc.Store(id="store-dados-relatorios"),
    
    # Métricas Principais
    html.Div([
        html.Div([
            html.H3("Métricas Principais", style={
                "color": cores["texto"],
                "margin": "0 0 20px 0",
                "fontSize": "18px",
                "fontWeight": "600"
            }),
            html.Div(id="metricas-principais", style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit, minmax(200px, 1fr))",
                "gap": "15px"
            })
        ])
    ], style={
        "backgroundColor": cores["painel"],
        "padding": "25px",
        "borderRadius": "8px",
        "marginBottom": "25px"
    }),

    # Relatório 1: Consumo por Circuito
    html.Div([
        html.H3("Distribuição por Circuito", style={
            "color": cores["texto"],
            "margin": "0 0 20px 0",
            "fontSize": "18px",
            "fontWeight": "600"
        }),
        html.Div([
            html.Div([
                dcc.Graph(
                    id="grafico-pizza-circuitos",
                    config={"displayModeBar": False},
                    style={"height": "300px"}
                )
            ], style={
                "backgroundColor": "#11121b",
                "padding": "20px",
                "borderRadius": "8px",
                "gridColumn": "span 1"
            }),
            
            html.Div([
                html.H4("Ranking de Consumo", style={"color": cores["texto"], "marginBottom": "15px"}),
                html.Div(id="tabela-ranking-circuitos")
            ], style={
                "backgroundColor": "#11121b",
                "padding": "20px",
                "borderRadius": "8px",
                "gridColumn": "span 1"
            }),
        ], style={
            "display": "grid",
            "gridTemplateColumns": "1fr 1fr",
            "gap": "15px"
        })
    ], style={
        "backgroundColor": cores["painel"],
        "padding": "25px",
        "borderRadius": "8px",
        "marginBottom": "25px"
    }),

    # Relatório 2: Análise de Custos
    html.Div([
        html.H3("Análise de Custos", style={
            "color": cores["texto"],
            "margin": "0 0 20px 0",
            "fontSize": "18px",
            "fontWeight": "600"
        }),
        html.Div(id="analise-custos")
    ], style={
        "backgroundColor": cores["painel"],
        "padding": "25px",
        "borderRadius": "8px",
        "marginBottom": "25px"
    }),

    # Relatório 3: Tendências e Horários de Pico
    html.Div([
        html.H3("Tendências e Horários de Pico", style={
            "color": cores["texto"],
            "margin": "0 0 20px 0",
            "fontSize": "18px",
            "fontWeight": "600"
        }),
        html.Div([
            html.Div([
                dcc.Graph(
                    id="grafico-horario-pico",
                    config={"displayModeBar": False},
                    style={"height": "300px"}
                )
            ], style={
                "backgroundColor": "#11121b",
                "padding": "20px",
                "borderRadius": "8px",
                "gridColumn": "span 1"
            }),
            
            html.Div([
                html.H4("Resumo de Picos", style={"color": cores["texto"], "marginBottom": "15px"}),
                html.Div(id="resumo-picos")
            ], style={
                "backgroundColor": "#11121b",
                "padding": "20px",
                "borderRadius": "8px",
                "gridColumn": "span 1"
            }),
        ], style={
            "display": "grid",
            "gridTemplateColumns": "1fr 1fr",
            "gap": "15px"
        })
    ], style={
        "backgroundColor": cores["painel"],
        "padding": "25px",
        "borderRadius": "8px",
        "marginBottom": "25px"
    }),

    # Relatório 4: Comparativo Semanal
    html.Div([
        html.H3("Comparativo Semanal", style={
            "color": cores["texto"],
            "margin": "0 0 20px 0",
            "fontSize": "18px",
            "fontWeight": "600"
        }),
        html.Div([
            html.Div([
                dcc.Graph(
                    id="grafico-comparativo-semanal",
                    config={"displayModeBar": False},
                    style={"height": "300px"}
                )
            ], style={
                "backgroundColor": "#11121b",
                "padding": "20px",
                "borderRadius": "8px",
                "gridColumn": "span 1"
            }),
            
            html.Div([
                html.H4("Análise Semanal", style={"color": cores["texto"], "marginBottom": "15px"}),
                html.Div(id="analise-semanal")
            ], style={
                "backgroundColor": "#11121b",
                "padding": "20px",
                "borderRadius": "8px",
                "gridColumn": "span 1"
            }),
        ], style={
            "display": "grid",
            "gridTemplateColumns": "1fr 1fr",
            "gap": "15px"
        })
    ], style={
        "backgroundColor": cores["painel"],
        "padding": "25px",
        "borderRadius": "8px",
        "marginBottom": "25px"
    }),

    # Relatório 5: Eficiência e Economia
    html.Div([
        html.H3("Eficiência e Economia", style={
            "color": cores["texto"],
            "margin": "0 0 20px 0",
            "fontSize": "18px",
            "fontWeight": "600"
        }),
        html.Div(id="eficiencia-economia")
    ], style={
        "backgroundColor": cores["painel"],
        "padding": "25px",
        "borderRadius": "8px"
    }),

    criar_rodape(),

    # CORREÇÃO: Intervalo consistente (10 segundos)
    dcc.Interval(id="interval-relatorios", interval=10000, n_intervals=0)
])

# CALLBACKS - VOLTAR PARA O ORIGINAL

@callback(
    Output("store-dados-relatorios", "data"),
    [Input("interval-relatorios", "n_intervals")]
)
def atualizar_dados_relatorios(n):
    df = ler_dados()
    
    if df.empty:
        return {}
    
    dados_processados = processar_dados_relatorios(df)
    return dados_processados

@callback(
    [Output("metricas-principais", "children"),
     Output("grafico-pizza-circuitos", "figure"),
     Output("tabela-ranking-circuitos", "children"),
     Output("analise-custos", "children"),
     Output("grafico-horario-pico", "figure"),
     Output("resumo-picos", "children"),
     Output("grafico-comparativo-semanal", "figure"),
     Output("analise-semanal", "children"),
     Output("eficiencia-economia", "children")],
    [Input("store-dados-relatorios", "data")]
)
def atualizar_relatorios(dados_processados):
    if not dados_processados:
        # Retornar valores vazios se não há dados
        empty_metrics = [
            criar_card_metrica("Consumo Total", "0 kWh", "---", cores["sub"]),
            criar_card_metrica("Custo Total", "R$ 0,00", "---", cores["sub"]),
            criar_card_metrica("Eficiência", "0%", "---", cores["sub"]),
            criar_card_metrica("Economia", "R$ 0,00", "---", cores["sub"])
        ]
        empty_fig = criar_grafico_vazio()
        empty_content = html.Div("Aguardando dados...", style={"color": cores["sub"], "textAlign": "center", "padding": "20px"})
        
        return [empty_metrics, empty_fig, empty_content, empty_content, empty_fig, 
                empty_content, empty_fig, empty_content, empty_content]
    
    try:
        # Métricas principais
        metricas = criar_metricas_principais(dados_processados)
        
        # Gráfico de pizza
        figura_pizza = criar_grafico_pizza_consumo(dados_processados)
        
        # Tabela de ranking
        tabela_ranking = criar_tabela_ranking(dados_processados)
        
        # Análise de custos
        analise_custos = criar_analise_custos(dados_processados)
        
        # Gráfico de horário de pico
        figura_horario = criar_grafico_horario_pico(dados_processados)
        
        # Resumo de picos
        resumo_picos = criar_resumo_picos(dados_processados)
        
        # Gráfico comparativo semanal
        figura_comparativo = criar_grafico_comparativo_semanal(dados_processados)
        
        # Análise semanal
        analise_semanal = criar_analise_semanal(dados_processados)
        
        # Eficiência e economia
        eficiencia_economia = criar_eficiencia_economia(dados_processados)
        
        return [metricas, figura_pizza, tabela_ranking, analise_custos, figura_horario, 
                resumo_picos, figura_comparativo, analise_semanal, eficiencia_economia]
    
    except Exception as e:
        print(f"Erro ao processar relatórios: {e}")
        # Retornar valores vazios em caso de erro
        empty_metrics = [
            criar_card_metrica("Erro", "---", "Recarregue a página", cores["warning"]),
            criar_card_metrica("Erro", "---", "Recarregue a página", cores["warning"]),
            criar_card_metrica("Erro", "---", "Recarregue a página", cores["warning"]),
            criar_card_metrica("Erro", "---", "Recarregue a página", cores["warning"])
        ]
        empty_fig = criar_grafico_vazio("Erro ao carregar dados")
        empty_content = html.Div("Erro ao processar dados. Recarregue a página.", 
                               style={"color": cores["warning"], "textAlign": "center", "padding": "20px"})
        
        return [empty_metrics, empty_fig, empty_content, empty_content, empty_fig, 
                empty_content, empty_fig, empty_content, empty_content]

# FUNÇÕES DE PROCESSAMENTO - CORRIGIR APENAS O PREÇO

def processar_dados_relatorios(df):
    # Processa dados para relatórios
    if df.empty:
        return {}
    
    # Fazer uma cópia explícita para evitar o warning
    df_processed = df.copy()
    df_processed['timestamp'] = pd.to_datetime(df_processed['timestamp'])
    
    # CARREGAR CONFIGURAÇÕES - SEMPRE do arquivo
    config = carregar_config()
    preco_kwh = config.get("preco_kwh", 0.75)
    
    # Período dos últimos 30 dias
    data_inicio = datetime.now() - timedelta(days=30)
    df_periodo = df_processed[df_processed['timestamp'] >= data_inicio].copy()
    
    if df_periodo.empty:
        return {}
    
    # Métricas básicas
    consumo_total = df_periodo['energia_kWh'].sum()
    custo_total = consumo_total * preco_kwh  # USAR PREÇO CONFIGURADO
    
    # Consumo por circuito
    consumo_por_circuito_dict = df_periodo.groupby('circuito')['energia_kWh'].sum().to_dict()
    
    # Horários de pico
    df_periodo.loc[:, 'hora'] = df_periodo['timestamp'].dt.hour
    consumo_por_hora_series = df_periodo.groupby('hora')['potencia_W'].mean()
    consumo_por_hora_list = [consumo_por_hora_series.get(h, 0) for h in range(24)]
    
    # Calcular variação (última semana vs semana anterior)
    uma_semana_atras = datetime.now() - timedelta(days=7)
    duas_semanas_atras = datetime.now() - timedelta(days=14)
    
    df_semana_atual = df_periodo[df_periodo['timestamp'] >= uma_semana_atras]
    df_semana_anterior = df_periodo[
        (df_periodo['timestamp'] >= duas_semanas_atras) & 
        (df_periodo['timestamp'] < uma_semana_atras)
    ]
    
    consumo_semana_atual = df_semana_atual['energia_kWh'].sum()
    consumo_semana_anterior = df_semana_anterior['energia_kWh'].sum() if not df_semana_anterior.empty else consumo_semana_atual
    
    variacao_semanal = ((consumo_semana_atual - consumo_semana_anterior) / consumo_semana_anterior * 100) if consumo_semana_anterior > 0 else 0
    
    # Dados semanais para comparativo
    dias_semana = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']
    
    consumo_por_dia_semana_atual = []
    consumo_por_dia_semana_anterior = []
    
    for dia in range(7):
        consumo_dia_atual = df_semana_atual[df_semana_atual['timestamp'].dt.dayofweek == dia]['energia_kWh'].sum()
        consumo_por_dia_semana_atual.append(consumo_dia_atual)
        
        if not df_semana_anterior.empty:
            consumo_dia_anterior = df_semana_anterior[df_semana_anterior['timestamp'].dt.dayofweek == dia]['energia_kWh'].sum()
        else:
            consumo_dia_anterior = 0
        consumo_por_dia_semana_anterior.append(consumo_dia_anterior)
    
    return {
        'consumo_total': consumo_total,
        'custo_total': custo_total,
        'preco_kwh': preco_kwh,  # ADICIONAR preço usado
        'consumo_por_circuito': consumo_por_circuito_dict,
        'consumo_por_hora': consumo_por_hora_list,
        'variacao_semanal': variacao_semanal,
        'consumo_semana_atual': consumo_semana_atual,
        'consumo_semana_anterior': consumo_semana_anterior,
        'consumo_por_dia_semana_atual': consumo_por_dia_semana_atual,
        'consumo_por_dia_semana_anterior': consumo_por_dia_semana_anterior,
        'dias_semana': dias_semana,
        'data_inicio': data_inicio.isoformat(),
        'data_fim': datetime.now().isoformat()
    }

# ... (resto das funções mantidas IGUAL ao seu código original) ...

def criar_metricas_principais(dados):
    consumo_total = dados.get('consumo_total', 0)
    custo_total = dados.get('custo_total', 0)
    variacao = dados.get('variacao_semanal', 0)
    
    # Calcular economia potencial (15% de redução)
    economia_potencial = custo_total * 0.15
    
    # Calcular eficiência (baseado na variação)
    if variacao < 0:
        eficiencia = min(100, 85 - variacao)  # Melhorou
    else:
        eficiencia = max(0, 85 - variacao)  # Piorou
    
    metricas = [
        criar_card_metrica(
            "Consumo Total", 
            f"{consumo_total:.1f} kWh", 
            f"{variacao:+.1f}% vs semana anterior", 
            cores["success"] if variacao < 0 else cores["warning"]
        ),
        criar_card_metrica(
            "Custo Total", 
            f"R$ {custo_total:.2f}", 
            "Últimos 30 dias", 
            "#f39c12"
        ),
        criar_card_metrica(
            "Eficiência", 
            f"{eficiencia:.1f}%", 
            "Índice de eficiência", 
            cores["success"] if eficiencia > 70 else cores["warning"]
        ),
        criar_card_metrica(
            "Economia Potencial", 
            f"R$ {economia_potencial:.2f}", 
            "Com otimização", 
            "#27ae60"
        )
    ]
    
    return metricas

def criar_grafico_pizza_consumo(dados):
    consumo_por_circuito = dados.get('consumo_por_circuito', {})
    
    if not consumo_por_circuito:
        return criar_grafico_vazio("Sem dados de consumo")
    
    circuitos = list(consumo_por_circuito.keys())
    valores = list(consumo_por_circuito.values())
    
    fig = go.Figure(data=[go.Pie(
        labels=circuitos,
        values=valores,
        hole=0.4,
        marker=dict(colors=paleta_cores),
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>%{value:.1f} kWh (%{percent})<extra></extra>'
    )])
    
    fig.update_layout(
        plot_bgcolor=cores["painel"],
        paper_bgcolor=cores["painel"],
        font_color=cores["texto"],
        showlegend=False,
        height=300,
        margin=dict(t=30, b=30, l=30, r=30)
    )
    
    return fig

def criar_tabela_ranking(dados):
    consumo_por_circuito = dados.get('consumo_por_circuito', {})
    
    if not consumo_por_circuito:
        return html.Div("Sem dados disponíveis", style={"color": cores["sub"]})
    
    # CARREGAR CONFIGURAÇÕES NOVAMENTE para garantir
    config = carregar_config()
    preco_kwh = config.get("preco_kwh", 0.75)
    
    # Ordenar por consumo (maior para menor)
    circuitos_ordenados = sorted(consumo_por_circuito.items(), key=lambda x: x[1], reverse=True)
    
    linhas = []
    for i, (circuito, consumo) in enumerate(circuitos_ordenados):
        custo = consumo * preco_kwh
        total_consumo = sum(consumo_por_circuito.values())
        porcentagem = (consumo / total_consumo * 100) if total_consumo > 0 else 0
        
        linha = html.Div([
            html.Div([
                html.Div(f"{i+1}º", style={
                    "color": cores["accent"],
                    "fontSize": "14px",
                    "fontWeight": "700",
                    "width": "30px"
                }),
                html.Div(circuito, style={
                    "color": cores["texto"],
                    "fontSize": "14px",
                    "flex": "1"
                }),
                html.Div(f"{consumo:.1f} kWh", style={
                    "color": cores["texto"],
                    "fontSize": "14px",
                    "width": "80px",
                    "textAlign": "right"
                }),
                html.Div(f"R$ {custo:.2f}", style={
                    "color": "#f39c12",
                    "fontSize": "12px",
                    "width": "70px",
                    "textAlign": "right",
                    "fontWeight": "600"
                })
            ], style={
                "display": "flex",
                "justifyContent": "space-between",
                "alignItems": "center",
                "padding": "8px 0",
                "borderBottom": f"1px solid {cores['accent']}20"
            })
        ])
        linhas.append(linha)
    
    return html.Div(linhas)

def criar_analise_custos(dados):
    custo_total = dados.get('custo_total', 0)
    consumo_total = dados.get('consumo_total', 0)
    
    # CARREGAR CONFIGURAÇÕES para mostrar preço atual
    config = carregar_config()
    preco_kwh = config.get("preco_kwh", 0.75)
    
    custo_diario = custo_total / 30
    custo_mensal_projetado = custo_total
    economia_potencial = custo_total * 0.15
    
    return html.Div([
        html.Div([
            criar_card_custo("Custo Diário Médio", f"R$ {custo_diario:.2f}", "#f39c12"),
            criar_card_custo("Custo Mensal", f"R$ {custo_mensal_projetado:.2f}", "#8e44ad"),
            criar_card_custo("Custo por kWh", f"R$ {preco_kwh:.2f}", "#2ea3f2"),
            criar_card_custo("Economia Potencial", f"R$ {economia_potencial:.2f}", "#27ae60"),
        ], style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)", "gap": "15px", "marginBottom": "20px"}),
        
        html.Div([
            html.H4("Recomendações", style={"color": cores["texto"], "marginBottom": "10px"}),
            html.Ul([
                html.Li("Reduza o consumo no horário de pico (18h-21h)", style={"color": cores["texto"], "marginBottom": "5px"}),
                html.Li("Considere migrar para tarifa branca", style={"color": cores["texto"], "marginBottom": "5px"}),
                html.Li("Verifique equipamentos antigos", style={"color": cores["texto"], "marginBottom": "5px"}),
                html.Li("Implemente automação residencial", style={"color": cores["texto"]})
            ])
        ], style={
            "backgroundColor": "#11121b",
            "padding": "15px",
            "borderRadius": "8px"
        })
    ])

def criar_grafico_horario_pico(dados):
    consumo_por_hora = dados.get('consumo_por_hora', [])
    
    if not consumo_por_hora:
        return criar_grafico_vazio("Sem dados de consumo horário")
    
    horas = [f"{h:02d}:00" for h in range(24)]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=horas,
        y=consumo_por_hora,
        marker_color=cores["accent"],
        name="Consumo Médio"
    ))
    
    # Destacar horário de pico
    if consumo_por_hora:
        horario_pico = consumo_por_hora.index(max(consumo_por_hora))
        fig.add_annotation(
            x=horas[horario_pico],
            y=max(consumo_por_hora),
            text="Pico",
            showarrow=True,
            arrowhead=2,
            bgcolor=cores["warning"],
            font=dict(color=cores["texto"])
        )
    
    fig.update_layout(
        plot_bgcolor=cores["painel"],
        paper_bgcolor=cores["painel"],
        font_color=cores["texto"],
        xaxis=dict(title="Hora do Dia", tickangle=45),
        yaxis=dict(title="Consumo Médio (W)"),
        height=300,
        showlegend=False
    )
    
    return fig

def criar_resumo_picos(dados):
    consumo_por_hora = dados.get('consumo_por_hora', [])
    
    if not consumo_por_hora:
        return html.Div("Sem dados disponíveis", style={"color": cores["sub"]})
    
    horario_pico = consumo_por_hora.index(max(consumo_por_hora)) if consumo_por_hora else 0
    consumo_pico = max(consumo_por_hora) if consumo_por_hora else 0
    consumo_medio = sum(consumo_por_hora) / len(consumo_por_hora) if consumo_por_hora else 0
    
    return html.Div([
        html.Div([
            html.Div("Horário de Pico", style={"color": cores["sub"], "fontSize": "14px"}),
            html.Div(f"{horario_pico:02d}:00", style={"color": cores["warning"], "fontSize": "18px", "fontWeight": "700"})
        ], style={"marginBottom": "15px"}),
        
        html.Div([
            html.Div("Consumo no Pico", style={"color": cores["sub"], "fontSize": "14px"}),
            html.Div(f"{consumo_pico:.0f} W", style={"color": cores["texto"], "fontSize": "16px", "fontWeight": "600"})
        ], style={"marginBottom": "15px"}),
        
        html.Div([
            html.Div("Consumo Médio", style={"color": cores["sub"], "fontSize": "14px"}),
            html.Div(f"{consumo_medio:.0f} W", style={"color": cores["texto"], "fontSize": "16px", "fontWeight": "600"})
        ], style={"marginBottom": "15px"}),
        
        html.Div([
            html.Div("Recomendação", style={"color": cores["sub"], "fontSize": "14px"}),
            html.Div("Reduzir consumo entre 18h-21h", style={"color": cores["success"], "fontSize": "14px", "fontWeight": "500"})
        ])
    ])

def criar_grafico_comparativo_semanal(dados):
    consumo_atual = dados.get('consumo_por_dia_semana_atual', [])
    consumo_anterior = dados.get('consumo_por_dia_semana_anterior', [])
    dias_semana = dados.get('dias_semana', ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'])
    
    if not consumo_atual:
        return criar_grafico_vazio("Sem dados semanais")
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Esta Semana',
        x=dias_semana,
        y=consumo_atual,
        marker_color=cores["accent"]
    ))
    
    fig.add_trace(go.Bar(
        name='Semana Anterior',
        x=dias_semana,
        y=consumo_anterior,
        marker_color=cores["accent2"]
    ))
    
    fig.update_layout(
        plot_bgcolor=cores["painel"],
        paper_bgcolor=cores["painel"],
        font_color=cores["texto"],
        xaxis=dict(title="Dia da Semana"),
        yaxis=dict(title="Consumo (kWh)"),
        height=300,
        barmode='group'
    )
    
    return fig

def criar_analise_semanal(dados):
    variacao = dados.get('variacao_semanal', 0)
    consumo_semana_atual = dados.get('consumo_semana_atual', 0)
    consumo_semana_anterior = dados.get('consumo_semana_anterior', 0)
    
    return html.Div([
        html.Div([
            html.Div("Esta Semana", style={"color": cores["sub"], "fontSize": "14px"}),
            html.Div(f"{consumo_semana_atual:.1f} kWh", style={"color": cores["accent"], "fontSize": "16px", "fontWeight": "600"})
        ], style={"marginBottom": "15px"}),
        
        html.Div([
            html.Div("Semana Anterior", style={"color": cores["sub"], "fontSize": "14px"}),
            html.Div(f"{consumo_semana_anterior:.1f} kWh", style={"color": cores["accent2"], "fontSize": "16px", "fontWeight": "600"})
        ], style={"marginBottom": "15px"}),
        
        html.Div([
            html.Div("Variação", style={"color": cores["sub"], "fontSize": "14px"}),
            html.Div(f"{variacao:+.1f}%", style={
                "color": cores["success"] if variacao < 0 else cores["warning"],
                "fontSize": "16px",
                "fontWeight": "600"
            })
        ], style={"marginBottom": "15px"}),
        
        html.Div([
            html.Div("Tendência", style={"color": cores["sub"], "fontSize": "14px"}),
            html.Div(
                "Melhorando" if variacao < 0 else "Precisa de atenção", 
                style={
                    "color": cores["success"] if variacao < 0 else cores["warning"],
                    "fontSize": "14px",
                    "fontWeight": "500"
                }
            )
        ])
    ])

def criar_eficiencia_economia(dados):
    variacao = dados.get('variacao_semanal', 0)
    economia_potencial = dados.get('custo_total', 0) * 0.15
    
    return html.Div([
        html.Div([
            html.Div([
                html.H4("Desempenho Semanal", style={"color": cores["texto"], "marginBottom": "10px"}),
                html.Div(f"Variação: {variacao:+.1f}%", style={
                    "color": cores["success"] if variacao < 0 else cores["warning"],
                    "fontSize": "16px",
                    "fontWeight": "600",
                    "marginBottom": "15px"
                }),
                html.Div("Comparação com a semana anterior", style={"color": cores["sub"], "fontSize": "14px"})
            ], style={"flex": "1", "paddingRight": "15px"}),
            
            html.Div([
                html.H4("Economia Estimada", style={"color": cores["texto"], "marginBottom": "10px"}),
                html.Div(f"R$ {economia_potencial:.2f}", style={
                    "color": "#27ae60",
                    "fontSize": "16px",
                    "fontWeight": "600",
                    "marginBottom": "15px"
                }),
                html.Div("Com medidas de eficiência", style={"color": cores["sub"], "fontSize": "14px"})
            ], style={"flex": "1", "paddingLeft": "15px"})
        ], style={"display": "flex", "marginBottom": "20px"}),
        
        html.Div([
            html.H4("Dicas de Eficiência", style={"color": cores["texto"], "marginBottom": "10px"}),
            html.Ul([
                html.Li("Use iluminação LED", style={"color": cores["texto"], "marginBottom": "5px"}),
                html.Li("Desligue equipamentos em standby", style={"color": cores["texto"], "marginBottom": "5px"}),
                html.Li("Aproveite a iluminação natural", style={"color": cores["texto"], "marginBottom": "5px"}),
                html.Li("Mantenha equipamentos em bom estado", style={"color": cores["texto"]})
            ])
        ], style={
            "backgroundColor": "#11121b",
            "padding": "15px",
            "borderRadius": "8px"
        })
    ])

# FUNÇÕES AUXILIARES

def criar_grafico_vazio(mensagem="Aguardando dados..."):
    fig = go.Figure()
    fig.update_layout(
        plot_bgcolor=cores["painel"],
        paper_bgcolor=cores["painel"],
        font_color=cores["texto"],
        annotations=[{
            "text": mensagem,
            "xref": "paper",
            "yref": "paper",
            "showarrow": False,
            "font": {"size": 14, "color": cores["sub"]}
        }],
        height=300,
        xaxis=dict(showgrid=False, showticklabels=False, showline=False),
        yaxis=dict(showgrid=False, showticklabels=False, showline=False),
    )
    return fig

def criar_card_metrica(titulo, valor, variacao, cor):
    return html.Div([
        html.Div(titulo, style={
            "color": cores["sub"],
            "fontSize": "14px",
            "marginBottom": "8px",
            "fontWeight": "500"
        }),
        html.Div(valor, style={
            "color": cor,
            "fontSize": "20px",
            "fontWeight": "700",
            "marginBottom": "4px"
        }),
        html.Div(variacao, style={
            "color": cores["sub"],
            "fontSize": "12px"
        })
    ], style={
        "backgroundColor": "#11121b",
        "padding": "20px",
        "borderRadius": "8px",
        "border": f"1px solid {cor}30",
        "textAlign": "center"
    })

def criar_card_custo(titulo, valor, cor):
    return html.Div([
        html.Div(titulo, style={
            "color": cores["sub"],
            "fontSize": "14px",
            "marginBottom": "8px"
        }),
        html.Div(valor, style={
            "color": cor,
            "fontSize": "18px",
            "fontWeight": "700",
            "marginBottom": "4px"
        })
    ], style={
        "backgroundColor": cores["painel"],
        "padding": "15px",
        "borderRadius": "8px",
        "textAlign": "center"
    })