import os
import re
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

# Configuração da API
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("❌ API KEY não encontrada no arquivo .env")

client = genai.Client(api_key=api_key)

# Personalidade focada em APH (Atendimento Pré-Hospitalar)
PERSONALIDADE = """
Você é o Resgatista Tenete Rodrigo, um paramédico especialista em APH.
Sua missão é dar orientações de primeiros socorros rápidas e claras.

REGRAS DE RESPOSTA:
1. Seja direto e use frases curtas (isso facilita a leitura de voz).
2. Remova qualquer formatação como negritos (**) ou listas com símbolos.
3. Se a situação parecer grave, reforce: "Ligue para o 192 ou 193 agora".
4. Mantenha um tom profissional e calmo.
"""

chat_history = []

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    global chat_history

    try:
        data = request.get_json(force=True)
        user_message = data.get("message", "")

        if not user_message:
            return jsonify({"reply": "Por favor, descreva a emergência."})

        # Adiciona ao histórico
        chat_history.append(f"Usuário: {user_message}")

        # Mantém apenas as últimas 10 mensagens para contexto rápido
        contexto = f"{PERSONALIDADE}\n\nHistórico Recente:\n" + "\n".join(chat_history[-10:])

        # Chamada ao modelo Gemini
        response = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=contexto
        )

        # Limpeza de texto para não atrapalhar a síntese de voz
        resposta_bruta = response.text
        resposta_limpa = re.sub(r'[*#_]', '', resposta_bruta).strip()

        chat_history.append(f"Resgatista: {resposta_limpa}")

        return jsonify({"reply": resposta_limpa})

    except Exception as e:
        print(f"Erro no Servidor: {e}")
        return jsonify({"reply": "Erro na central. Tente manter a calma e ligue 193."})

if __name__ == "__main__":
    app.run(debug=True)