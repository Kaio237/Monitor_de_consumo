# gerador_dados_teste.py
import requests
import time
import random
from datetime import datetime
import json

# Configurações
SERVER_URL = "http://localhost:5000"
INTERVALO_ENVIO = 5  # segundos

# Circuitos disponíveis para teste - CORRIGIDO
CIRCUITOS_TESTE = [
    {"porta": 1, "nome": "Sala", "ativo": True},
    {"porta": 2, "nome": "Cozinha", "ativo": True},
    {"porta": 3, "nome": "Quarto_1", "ativo": False},  # Simula circuito desligado
    {"porta": 4, "nome": "Quarto", "ativo": True},     # Quarto ativo
    {"porta": 5, "nome": "Banheiro", "ativo": True},
    {"porta": 6, "nome": "Garagem", "ativo": False}   # Simula circuito desligado
]

# Perfis de consumo por tipo de circuito - CORRIGIDO
PERFIS_CONSUMO = {
    "Sala": {"min": 0.1, "max": 8.0, "variação": 2.0},
    "Cozinha": {"min": 0.5, "max": 15.0, "variação": 5.0},
    "Quarto_1": {"min": 0.1, "max": 5.0, "variação": 1.5},
    "Quarto": {"min": 0.1, "max": 6.0, "variação": 2.0},  # Perfil para Quarto
    "Banheiro": {"min": 0.1, "max": 12.0, "variação": 3.0},
    "Garagem": {"min": 0.1, "max": 10.0, "variação": 4.0}
}

# Estado atual dos circuitos (para simular comportamento real)
estado_circuitos = {}

def inicializar_estados():
    """Inicializa o estado de consumo de cada circuito"""
    for circuito in CIRCUITOS_TESTE:
        if circuito["ativo"]:
            perfil = PERFIS_CONSUMO[circuito["nome"]]
            # Começa com consumo baixo
            estado_circuitos[circuito["porta"]] = {
                "consumo_atual": perfil["min"],
                "tendencia": random.choice(["subindo", "descendo", "estavel"]),
                "ultima_mudanca": time.time()
            }

def gerar_corrente_realista(porta, nome_circuito):
    """Gera corrente realista baseada no perfil do circuito"""
    if porta not in estado_circuitos:
        return 0.0
    
    perfil = PERFIS_CONSUMO[nome_circuito]
    estado = estado_circuitos[porta]
    
    # Tempo desde última mudança
    tempo_decorrido = time.time() - estado["ultima_mudanca"]
    
    # Mudar tendência aleatoriamente (a cada 10-30 segundos em média)
    if tempo_decorrido > random.randint(10, 30):
        estado["tendencia"] = random.choice(["subindo", "descendo", "estavel"])
        estado["ultima_mudanca"] = time.time()
    
    # Ajustar consumo baseado na tendência
    variacao = perfil["variação"] * 0.1  # 10% da variação máxima
    
    if estado["tendencia"] == "subindo":
        novo_consumo = estado["consumo_atual"] + random.uniform(0, variacao)
    elif estado["tendencia"] == "descendo":
        novo_consumo = estado["consumo_atual"] - random.uniform(0, variacao)
    else:  # estavel
        novo_consumo = estado["consumo_atual"] + random.uniform(-variacao/2, variacao/2)
    
    # Limitar dentro dos valores do perfil
    novo_consumo = max(perfil["min"], min(perfil["max"], novo_consumo))
    
    # Adicionar pequeno ruído
    ruido = random.uniform(-0.05, 0.05)
    novo_consumo += ruido
    
    # Garantir valor positivo
    novo_consumo = max(0.1, novo_consumo)
    
    estado["consumo_atual"] = novo_consumo
    return round(novo_consumo, 3)

def gerar_tensao_realista():
    """Gera tensão realista (110V ou 220V com pequenas variações)"""
    base_tensao = random.choice([110, 127, 220])
    variacao = random.uniform(-2, 2)  # ±2V de variação
    return round(base_tensao + variacao, 1)

def simular_pico_consumo():
    """Simula um pico de consumo aleatório em um circuito"""
    circuito_afetado = random.choice([c for c in CIRCUITOS_TESTE if c["ativo"]])
    porta = circuito_afetado["porta"]
    nome = circuito_afetado["nome"]
    
    perfil = PERFIS_CONSUMO[nome]
    pico_consumo = perfil["max"] * random.uniform(1.2, 1.8)  # 20-80% acima do máximo
    
    print(f"🚨 PICO DE CONSUMO DETECTADO: {nome} - {pico_consumo:.1f}A")
    
    estado_circuitos[porta]["consumo_atual"] = pico_consumo
    estado_circuitos[porta]["tendencia"] = "subindo"

def enviar_dados_servidor(porta, corrente, tensao):
    """Envia dados para o servidor"""
    try:
        dados = {
            "porta": porta,
            "corrente": corrente,
            "tensao": tensao
        }
        
        response = requests.post(f"{SERVER_URL}/enviar", json=dados, timeout=5)
        
        if response.status_code == 200:
            resultado = response.json()
            if resultado.get("status") == "ok":
                circuito = resultado.get("circuito", "Desconhecido")
                return True, circuito
            else:
                return False, f"Erro: {resultado.get('mensagem', 'Desconhecido')}"
        else:
            return False, f"HTTP {response.status_code}"
            
    except requests.exceptions.ConnectionError:
        return False, "Servidor offline"
    except requests.exceptions.Timeout:
        return False, "Timeout"
    except Exception as e:
        return False, f"Erro: {str(e)}"

def testar_servidor():
    """Testa se o servidor está respondendo"""
    try:
        response = requests.get(f"{SERVER_URL}/circuitos", timeout=5)
        if response.status_code == 200:
            return True, "Servidor online"
        else:
            return False, f"Servidor respondeu com HTTP {response.status_code}"
    except:
        return False, "Servidor offline"

def main():
    print("=== GERADOR DE DADOS VERTEXGUARD ===")
    print("Simulando Arduino + Sensores ACS712 + ZMPT101B")
    print("=====================================")
    
    # Testar conexão com servidor
    sucesso, mensagem = testar_servidor()
    if not sucesso:
        print(f"❌ {mensagem}")
        print("Certifique-se de que o servidor está rodando em localhost:5000")
        return
    
    print(f"✅ {mensagem}")
    print("Inicializando circuitos...")
    
    # Inicializar estados
    inicializar_estados()
    
    # Mostrar circuitos ativos
    circuitos_ativos = [c for c in CIRCUITOS_TESTE if c["ativo"]]
    print(f"Circuitos ativos: {len(circuitos_ativos)}")
    for circuito in circuitos_ativos:
        print(f"  - Porta {circuito['porta']}: {circuito['nome']}")
    
    print(f"\n📊 Enviando dados a cada {INTERVALO_ENVIO} segundos...")
    print("Pressione Ctrl+C para parar\n")
    
    contador = 0
    ultimo_pico = time.time()
    
    try:
        while True:
            contador += 1
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            print(f"\n--- Ciclo {contador} [{timestamp}] ---")
            
            # Simular pico de consumo aleatório (a cada 1-2 minutos)
            if time.time() - ultimo_pico > random.randint(60, 120):
                simular_pico_consumo()
                ultimo_pico = time.time()
            
            # Enviar dados de cada circuito ativo
            for circuito in CIRCUITOS_TESTE:
                if circuito["ativo"]:
                    # Gerar dados realistas
                    corrente = gerar_corrente_realista(circuito["porta"], circuito["nome"])
                    tensao = gerar_tensao_realista()
                    
                    # Calcular potência
                    potencia = corrente * tensao
                    
                    # Enviar para servidor
                    sucesso, mensagem = enviar_dados_servidor(circuito["porta"], corrente, tensao)
                    
                    if sucesso:
                        status = "✅"
                        circuito_nome = mensagem
                    else:
                        status = "❌"
                        circuito_nome = circuito["nome"]
                    
                    print(f"{status} {circuito_nome}: {corrente:.2f}A, {tensao}V, {potencia:.0f}W - {mensagem}")
            
            # Circuitos inativos (mostrar que não estão enviando dados)
            circuitos_inativos = [c for c in CIRCUITOS_TESTE if not c["ativo"]]
            if circuitos_inativos:
                nomes_inativos = [c["nome"] for c in circuitos_inativos]
                print(f"⏸️  Circuitos inativos: {', '.join(nomes_inativos)}")
            
            # Aguardar próximo ciclo
            time.sleep(INTERVALO_ENVIO)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Gerador de dados interrompido")
        print("Dados de teste foram enviados para o servidor")

if __name__ == "__main__":
    main()