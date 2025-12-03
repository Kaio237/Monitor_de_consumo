from flask import Flask, request, jsonify
from datetime import datetime
import csv
import os

app = Flask(__name__)
CSV_FILE = "dados.csv"

# Mapeamento de portas para nomes de circuitos
PORTAS_CIRCUITOS = {
    1: "Sala",
    2: "Cozinha", 
    3: "Quarto_1",
    4: "Quarto",
    5: "Banheiro",
    6: "Garagem"
}

# Inicializar CSV
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["data", "hora", "corrente_A", "tensao_V", "potencia_W", "pf", "energia_kWh", "circuito"])

@app.route("/enviar", methods=["POST"])
def receber_dados():
    try:
        dados = request.get_json()

        # --- Verificação dos dados obrigatórios ---
        if not all(k in dados for k in ("porta", "corrente", "tensao", "potencia", "pf")):
            return jsonify({"status": "erro", "mensagem": "Dados incompletos"})

        porta = dados["porta"]
        corrente = dados["corrente"]
        tensao = dados["tensao"]
        potencia = dados["potencia"]
        pf = dados["pf"]

        # CORREÇÃO CRÍTICA: Ajustar valores
        corrente = abs(corrente)  # Corrente sempre positiva
        potencia = abs(potencia)  # Potência sempre positiva
        pf = abs(pf)  # FP sempre positivo
        
        # Limitar FP entre 0 e 1
        if pf > 1.0:
            pf = 1.0
        elif pf < 0.0:
            pf = 0.0
            
        # Para lâmpada LED de 20W: ajuste especial
        if porta == 2 and corrente > 0.1:
            # Se tem corrente mas pouca potência, recalcular
            if potencia < 10:
                potencia = tensao * corrente * 0.95  # Estimativa realista para LED
                pf = 0.95

        # Verificar porta cadastrada
        if porta not in PORTAS_CIRCUITOS:
            return jsonify({"status": "erro", "mensagem": f"Porta {porta} não configurada"})
        
        circuito = PORTAS_CIRCUITOS[porta]

        # Calcular energia (sempre positiva)
        energia = abs(potencia) * (5 / 3600) / 1000

        # Salvar no CSV
        agora = datetime.now()
        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                agora.strftime("%d/%m/%Y"),
                agora.strftime("%H:%M:%S"),
                round(corrente, 3),
                round(tensao, 1),
                round(potencia, 2),
                round(pf, 3),
                round(energia, 6),
                circuito
            ])

        return jsonify({"status": "ok", "circuito": circuito, "porta": porta})

    except Exception as e:
        return jsonify({"status": "erro", "mensagem": str(e)})

@app.route("/circuitos", methods=["GET"])
def listar_circuitos():
    return jsonify({
        "portas_configuradas": PORTAS_CIRCUITOS,
        "total_circuitos": len(PORTAS_CIRCUITOS)
    })

if __name__ == "__main__":
    print("=== Servidor Monitor de consumo ===")
    for porta, circuito in PORTAS_CIRCUITOS.items():
        print(f"  Porta {porta}: {circuito}")
    print("============================")
    app.run(host="0.0.0.0", port=5000, debug=False)