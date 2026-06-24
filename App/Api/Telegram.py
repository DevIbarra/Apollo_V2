import os
import traceback

import requests
from fastapi import FastAPI, Request
from dotenv import load_dotenv

from App.Chat.main import responder_apollo

load_dotenv()

app = FastAPI()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

def send_message(chat_id: int, text: str):
    url = f"{TELEGRAM_API}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text
    }
    response = requests.post(url, json=payload)
    return response.json()

def pegar_mensagem_telegram(dados: dict):
    return dados.get("message", {}).get("text")

def pegar_chat_id(dados: dict):
    return dados.get("message", {}).get("chat", {}).get("id")

def processar_mensagem(chat_id: int, mensagem: str):
    try:
        print(f"Processando mensagem do chat {chat_id}: {mensagem}")

        resposta = responder_apollo(
            chat_id=chat_id,
            texto=mensagem,
        )

        if not resposta:
            resposta = "Não consegui gerar uma resposta."

        resultado_telegram = send_message(
            chat_id=chat_id,
            text=str(resposta),
        )

        print("Resposta enviada ao Telegram:", resultado_telegram)

    except Exception as erro:
        print(f"Erro ao processar mensagem: {erro}")
        traceback.print_exc()

        try:
            send_message(
                chat_id=chat_id,
                text="Ocorreu um erro ao processar sua mensagem.",
            )
        except Exception:
            traceback.print_exc()

@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):
    dados = await request.json()

    mensagem = pegar_mensagem_telegram(dados)
    chat_id = pegar_chat_id(dados)

    print("Mensagem recebida:", mensagem)
    print("Chat ID:", chat_id)

    processar_mensagem(chat_id, mensagem)

    return {"ok": True}


@app.post("/")
async def telegram_webhook_root(request: Request):
    return await telegram_webhook(request)