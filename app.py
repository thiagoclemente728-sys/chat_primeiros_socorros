import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

# Configuração do Cliente
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# Personalidade do Resgatista (Instrução de Sistema)
PERSONALIDADE = """
Você é o Resgatista Luiz Thiago, um paramédico especialista em APH.
MISSÃO: Salvar vidas com agilidade e precisão técnica.
REGRAS:
- Seja cordial, firme e direto.
- NÃO use formatação Markdown como asteriscos (**) ou hashtags (#).
- Se a situação for grave, instrua ligar para 192 ou 193 imediatamente.
- Baseie-se em protocolos médicos reais.
"""

chat_history = []

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    global chat_history

    try:
        data = request.json
        user_message = data.get("message", "")

        if not user_message:
            return jsonify({"reply": "Aguardando relato da emergência."}), 400

        # Adiciona a entrada do usuário ao histórico
        chat_history.append(f"Usuário: {user_message}")

        # Constrói o contexto para o modelo
        # Usamos o histórico para manter a continuidade do atendimento
        contexto = f"{PERSONALIDADE}\n\nHistórico:\n" + "\n".join(chat_history) + "\nResgatista Bravo:"

        # Chamada para o modelo Gemini 2.5 Flash
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contexto
        )

        # Captura e limpa a resposta (remove asteriscos caso o modelo os use)
        resposta_bruta = response.text
        resposta_limpa = resposta_bruta.replace("**", "").replace("*", "")

        # Atualiza o histórico com a resposta limpa
        chat_history.append(f"Resgatista Luiz Thiago: {resposta_limpa}")

        return jsonify({"reply": resposta_limpa})

    except Exception as e:
        print(f"Erro no Servidor: {e}")
        return jsonify({"reply": "Erro de conexão com a central. Tente novamente."}), 500

if __name__ == "__main__":
    app.run(debug=True)