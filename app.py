from flask import Flask, render_template, request, jsonify
import requests
import sqlite3
import os
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "nexus.db")

app = Flask(__name__)

@app.after_request
def liberar_conexao_android(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


IA_URL = "http://127.0.0.1:8080/v1/chat/completions"

SYSTEM = """
Você é NEXUS AI, uma assistente virtual inteligente.
Seu idioma principal é português brasileiro.
Seja simpática, inteligente, criativa e natural.
Ajude com tecnologia, programação, estudos e dúvidas gerais.
Responda com clareza e não invente informações.
"""

def conectar():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def preparar_banco():
    with conectar() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS mensagens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversa TEXT NOT NULL,
                autor TEXT NOT NULL,
                texto TEXT NOT NULL,
                data TEXT NOT NULL
            )
        """)

preparar_banco()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/history")
def history():
    conversa = request.args.get("conversation", "")

    if not conversa:
        return jsonify({"messages": []})

    with conectar() as con:
        rows = con.execute(
            """SELECT autor, texto, data FROM mensagens
               WHERE conversa=? ORDER BY id""",
            (conversa,)
        ).fetchall()

    return jsonify({"messages": [
        {
            "author": r["autor"],
            "text": r["texto"],
            "date": r["data"]
        }
        for r in rows
    ]})

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    mensagem = str(data.get("message", "")).strip()
    conversa = str(data.get("conversation", "")).strip()

    if not mensagem:
        return jsonify({"reply": "Digite uma mensagem!"}), 400

    if len(mensagem) > 4000 or not conversa or len(conversa) > 100:
        return jsonify({"reply": "Mensagem ou conversa inválida."}), 400

    with conectar() as con:
        rows = con.execute(
            """SELECT autor, texto FROM mensagens
               WHERE conversa=? ORDER BY id DESC LIMIT 14""",
            (conversa,)
        ).fetchall()

    historico = [
        {
            "role": "assistant" if r["autor"] == "nexus" else "user",
            "content": r["texto"]
        }
        for r in reversed(rows)
    ]

    payload = {
        "model": "qwen-local",
        "messages": [
            {"role": "system", "content": SYSTEM},
            *historico,
            {"role": "user", "content": mensagem}
        ],
        "max_tokens": 300,
        "temperature": 0.7
    }

    try:
        resposta_api = requests.post(
            IA_URL,
            json=payload,
            timeout=180
        )

        resposta_api.raise_for_status()

        resultado = resposta_api.json()
        resposta = resultado["choices"][0]["message"]["content"].strip()

        if not resposta:
            resposta = "Não consegui formular uma resposta."

    except requests.Timeout:
        return jsonify({
            "reply": "A NEXUS demorou para responder. Tente novamente."
        }), 504

    except requests.RequestException as e:
        print("Erro na IA local:", str(e))
        return jsonify({
            "reply": "Não consegui conectar ao motor de IA. Confira se ele está ligado."
        }), 502

    except (KeyError, IndexError, ValueError):
        return jsonify({
            "reply": "Recebi uma resposta inesperada do motor de IA."
        }), 502

    agora = datetime.now().isoformat(timespec="seconds")

    with conectar() as con:
        con.execute(
            """INSERT INTO mensagens
               (conversa, autor, texto, data)
               VALUES (?, ?, ?, ?)""",
            (conversa, "user", mensagem, agora)
        )

        con.execute(
            """INSERT INTO mensagens
               (conversa, autor, texto, data)
               VALUES (?, ?, ?, ?)""",
            (
                conversa,
                "nexus",
                resposta,
                datetime.now().isoformat(timespec="seconds")
            )
        )

    return jsonify({"reply": resposta})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
