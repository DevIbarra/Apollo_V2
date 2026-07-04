import os
import traceback

import requests
from fastapi import FastAPI, Request
from dotenv import load_dotenv
from fastapi import Query
from fastapi.responses import HTMLResponse


from App.Api.Google import (GoogleCalendarNaoAutorizado,criar_link_autorizacao_google,concluir_autorizacao_google)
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
        print(
            f"Processando mensagem do chat "
            f"{chat_id}: {mensagem}"
        )

        resposta = responder_apollo(
            chat_id=chat_id,
            texto=mensagem,
        )

        if not resposta:
            resposta = "Não consegui gerar uma resposta."

    except GoogleCalendarNaoAutorizado:
        link = criar_link_autorizacao_google(chat_id)

        resposta = (
            "📅 Para continuar, conecte seu Google Calendar:\n\n"
            f"{link}\n\n"
            "Depois de autorizar, volte ao Telegram e envie "
            "novamente o pedido."
        )

    except Exception as erro:
        import traceback

        print(f"Erro ao processar mensagem: {erro}")
        traceback.print_exc()

        resposta = "Ocorreu um erro ao processar sua mensagem."

    send_message(chat_id, resposta)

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

@app.get("/google/callback", response_class=HTMLResponse)
def google_callback(
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
):
    if error:
        return HTMLResponse(
            content="""
            <html>
                <body>
                    <h2>Autorização cancelada</h2>
                    <p>O acesso ao Google Calendar não foi autorizado.</p>
                </body>
            </html>
            """,
            status_code=400,
        )

    if not code or not state:
        return HTMLResponse(
            content="""
            <html>
                <body>
                    <h2>Autorização inválida</h2>
                    <p>O código ou estado da autorização não foi recebido.</p>
                </body>
            </html>
            """,
            status_code=400,
        )

    try:
        chat_id = concluir_autorizacao_google(
            code=code,
            state=state,
        )

        send_message(
            chat_id,
            "✅ Google Calendar conectado com sucesso!",
            "Agora envie novamente o evento que deseja agendar."
        )

        return HTMLResponse(
            content="""
            <html>
                <body>
                    <h2>Google Calendar conectado!</h2>
                    <p>Você pode fechar esta página e voltar ao Telegram.</p>
                </body>
            </html>
            """,
            status_code=200,
        )

    except Exception as erro:
        import traceback

        print(f"Erro no callback do Google: {erro}")
        traceback.print_exc()

        return HTMLResponse(
            content=f"""
            <html>
                <body>
                    <h2>Erro ao conectar o Google Calendar</h2>
                    <p>{str(erro)}</p>
                </body>
            </html>
            """,
            status_code=400,
        )