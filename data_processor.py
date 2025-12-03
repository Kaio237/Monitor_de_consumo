import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class EnergyDataProcessor:
    def __init__(self, csv_file="dados.csv"):
        self.csv_file = csv_file
    
    def read_live_data(self):
        # Lê dados do CSV em tempo real
        try:
            df = pd.read_csv(self.csv_file)
            if "timestamp" not in df.columns:
                df["timestamp"] = pd.to_datetime(df["data"] + " " + df["hora"], format="%d/%m/%Y %H:%M:%S", errors="coerce")
            return df
        except Exception as e:
            print(f"Erro ao ler dados: {e}")
            return pd.DataFrame()
    
    def detect_anomalies(self, df, threshold_std=2):
        # Detecta anomalias nos dados de consumo
        anomalies = []
        
        for circuito in df["circuito"].unique():
            df_circuito = df[df["circuito"] == circuito]
            potencia_media = df_circuito["potencia_W"].mean()
            potencia_std = df_circuito["potencia_W"].std()
            
            # Última medição
            ultima_medicao = df_circuito.iloc[-1]
            potencia_atual = ultima_medicao["potencia_W"]
            
            # Verificar se é uma anomalia
            if abs(potencia_atual - potencia_media) > threshold_std * potencia_std:
                anomalies.append({
                    "circuito": circuito,
                    "timestamp": ultima_medicao["timestamp"],
                    "potencia_atual": potencia_atual,
                    "potencia_media": potencia_media,
                    "severity": "ALTA" if abs(potencia_atual - potencia_media) > 3 * potencia_std else "MEDIA"
                })
        
        return anomalies
    
    def calculate_energy_savings(self, df):
        # Calcula economia de energia comparando com período anterior
        savings = {}
        
        # Agrupar por circuito e mês
        df["mes"] = df["timestamp"].dt.month
        df["ano"] = df["timestamp"].dt.year
        
        for circuito in df["circuito"].unique():
            df_circuito = df[df["circuito"] == circuito]
            
            # Consumo do mês atual
            mes_atual = df["timestamp"].dt.month.max()
            consumo_atual = df_circuito[df_circuito["mes"] == mes_atual]["energia_kWh"].sum()
            
            # Consumo do mês anterior
            mes_anterior = mes_atual - 1 if mes_atual > 1 else 12
            ano_anterior = df["timestamp"].dt.year.max() if mes_atual > 1 else df["timestamp"].dt.year.max() - 1
            
            consumo_anterior = df_circuito[
                (df_circuito["mes"] == mes_anterior) & 
                (df_circuito["ano"] == ano_anterior)
            ]["energia_kWh"].sum()
            
            if consumo_anterior > 0:
                economia = ((consumo_anterior - consumo_atual) / consumo_anterior) * 100
                savings[circuito] = {
                    "economia_percent": economia,
                    "consumo_atual": consumo_atual,
                    "consumo_anterior": consumo_anterior
                }
        
        return savings
    
    def get_energy_tips(self, df):
        # Gera dicas de economia baseadas nos padrões de consumo
        tips = []
        
        # Analisar padrões de consumo
        consumo_total = df["energia_kWh"].sum()
        consumo_por_circuito = df.groupby("circuito")["energia_kWh"].sum()
        
        # Identificar maiores consumidores
        maior_consumidor = consumo_por_circuito.idxmax()
        maior_consumo = consumo_por_circuito.max()
        
        if maior_consumo > consumo_total * 0.4:  # Se um circuito consome mais de 40%
            tips.append(f"**{maior_consumidor}** está consumindo {maior_consumo/consumo_total*100:.1f}% da energia total. Considere otimizar este circuito.")
        
        # Verificar consumo em horários de pico
        df["hora"] = df["timestamp"].dt.hour
        consumo_por_hora = df.groupby("hora")["potencia_W"].mean()
        
        if consumo_por_hora.max() > consumo_por_hora.mean() * 1.5:
            hora_pico = consumo_por_hora.idxmax()
            tips.append(f"Pico de consumo detectado às {hora_pico:02d}:00h. Considere redistribuir o uso de energia.")
        
        # Dicas gerais
        tips.append("Desligue aparelhos em standby para economizar até 10% da energia")
        tips.append("Troque lâmpadas incandescentes por LED para economizar até 80%")
        tips.append("Ajuste o ar condicionado em 1°C para economizar até 8%")
        
        return tips