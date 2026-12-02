import json
import os
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
RANKING_FILE = 'ranking.json'
MAX_RANKING_SIZE = 1000  # Suporta até 1000 pessoas no ranking

def carregar_ranking():
    if os.path.exists(RANKING_FILE):
        with open(RANKING_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return [
        {"iniciais": "DCD", "pontos": 1000},
        {"iniciais": "NIC", "pontos": 500},
        {"iniciais": "PRO", "pontos": 250}
    ]

def salvar_ranking(ranking):
    with open(RANKING_FILE, 'w', encoding='utf-8') as f:
        json.dump(ranking, f, indent=4, ensure_ascii=False)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ranking', methods=['GET'])
def get_ranking():
    ranking = carregar_ranking()
    # Ordena do maior para o menor e limita a 1000 registros
    ranking_ordenado = sorted(ranking, key=lambda x: x['pontos'], reverse=True)[:MAX_RANKING_SIZE]
    return jsonify(ranking_ordenado)

@app.route('/salvar_pontos', methods=['POST'])
def registrar_pontos():
    dados = request.get_json()
    iniciais = dados.get('iniciais', 'AAA').upper()[:3]
    pontos = int(dados.get('pontos', 0))

    ranking = carregar_ranking()
    
    # Verifica recorde pessoal
    pontuacao_anterior = 0
    for item in ranking:
        if item['iniciais'] == iniciais:
            if item['pontos'] > pontuacao_anterior:
                pontuacao_anterior = item['pontos']

    novo_recorde_pessoal = pontos > pontuacao_anterior

    # Adiciona ao ranking geral e limita a 1000 pessoas
    ranking.append({"iniciais": iniciais, "pontos": pontos})
    ranking_ordenado = sorted(ranking, key=lambda x: x['pontos'], reverse=True)[:MAX_RANKING_SIZE]
    
    salvar_ranking(ranking_ordenado)
    print(f"[ARCADE LOG] Jogador: {iniciais} | Pontos: {pontos} | Novo Recorde: {novo_recorde_pessoal}")
    
    return jsonify({
        "status": "ok", 
        "novo_recorde": novo_recorde_pessoal, 
        "ranking": ranking_ordenado
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)