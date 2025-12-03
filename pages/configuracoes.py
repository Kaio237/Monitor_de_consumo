from dash import html, dcc, callback, Input, Output, State, no_update
import json
import os

CONFIG_FILE = "config.json"

def carregar_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            return {"preco_kwh": 0.75}
    return {"preco_kwh": 0.75}

def salvar_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)

cores = {
    "fundo": "#0f1226",
    "painel": "#171827",
    "accent": "#8e44ad",
    "accent2": "#2ea3f2",
    "texto": "#e6e6ee",
    "sub": "#9aa0b4"
}

def criar_rodape():
    return html.Footer([
        html.Div([
            # Coluna 1: Sobre o Monitor de consumo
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
            
            # Coluna 2: Contato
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
            
            # Coluna 3: Tecnologias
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
            
            # Coluna 4: Suporte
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
        
        # Linha divisória
        html.Hr(style={
            "borderColor": cores["accent"] + "20", 
            "margin": "20px 0",
            "width": "100%"
        }),
        
        # Rodapé inferior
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
    dcc.Store(id='config-store', data=carregar_config()),
    
    html.Div([
        html.Div([
            html.H3("⚡ Configurações de Energia", style={
                "color": cores["accent"],
                "marginBottom": "20px",
                "fontSize": "18px",
                "fontWeight": "600"
            }),
            
            html.Div([
                html.Label("Preço do kWh (R$)", style={
                    "color": cores["texto"],
                    "fontSize": "14px",
                    "fontWeight": "500",
                    "marginBottom": "8px",
                    "display": "block"
                }),
                dcc.Input(
                    id="input-preco-kwh",
                    type="number",
                    step="0.01",
                    min="0",
                    value=carregar_config().get("preco_kwh", 0.75),
                    style={
                        "width": "100%",
                        "padding": "12px",
                        "backgroundColor": "#11121b",
                        "border": f"1px solid {cores['accent']}30",
                        "borderRadius": "8px",
                        "color": cores["texto"],
                        "fontSize": "14px"
                    }
                ),
                html.Small("Preço do kWh na sua região", style={
                    "color": cores["sub"],
                    "fontSize": "12px",
                    "marginTop": "5px",
                    "display": "block"
                })
            ], style={"marginBottom": "20px"}),
            
            html.Div([
                html.Label("Alerta de Consumo Alto (W)", style={
                    "color": cores["texto"],
                    "fontSize": "14px",
                    "fontWeight": "500",
                    "marginBottom": "8px",
                    "display": "block"
                }),
                dcc.Input(
                    id="input-alerta-consumo",
                    type="number",
                    step="100",
                    min="0",
                    value=carregar_config().get("alerta_consumo_alto", 2000),
                    style={
                        "width": "100%",
                        "padding": "12px",
                        "backgroundColor": "#11121b",
                        "border": f"1px solid {cores['accent']}30",
                        "borderRadius": "8px",
                        "color": cores["texto"],
                        "fontSize": "14px"
                    }
                )
            ], style={"marginBottom": "20px"})
            
        ], style={
            "backgroundColor": cores["painel"],
            "padding": "25px",
            "borderRadius": "8px"
        })
    ], style={
        "marginBottom": "25px"
    }),

    html.Div([
        html.Button("Salvar Configurações", 
            id="btn-salvar-config",
            style={
                "backgroundColor": cores["accent"],
                "color": "white",
                "border": "none",
                "padding": "12px 30px",
                "borderRadius": "8px",
                "cursor": "pointer",
                "fontSize": "14px",
                "fontWeight": "600"
            }
        )
    ], style={
        "textAlign": "center",
        "paddingTop": "20px",
        "borderTop": f"1px solid {cores['accent']}20"
    }),

    criar_rodape(),
    
])

@callback(
    Output("config-store", "data"),
    Input("btn-salvar-config", "n_clicks"),
    [State("input-preco-kwh", "value"),
     State("input-alerta-consumo", "value")],
    prevent_initial_call=True
)
def salvar_configuracoes(n_clicks, preco_kwh, alerta_consumo):
    if n_clicks is None:
        return no_update
    
    config = {
        "preco_kwh": preco_kwh or 0.75,
        "alerta_consumo_alto": alerta_consumo or 2000
    }
    
    salvar_config(config)
    print(f"Configurações salvas: kWh = R$ {preco_kwh}, Alerta = {alerta_consumo}W")
    return config