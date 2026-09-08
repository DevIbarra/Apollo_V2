from decimal import Decimal
from datetime import datetime, date, time
from typing import Optional
from zoneinfo import ZoneInfo
from functools import lru_cache

from datetime import datetime, timedelta, date, time
from App.Api.Google import criar_evento_google
from App.Logs.Logs import ferramentas_logger
from App.Data.querys import *
from App.Api.Google import criar_link_autorizacao_google


def criar_evento_google_tool(titulo: str, inicio: str, descricao: str = "", duracao_minutos: int = 60, chat_id: int | None = None,):
    try:
        if chat_id is None:
            return {
                "sucesso": False,
                "mensagem": "Não foi possível identificar o usuário.",
            }

        token_google = pegar_token_google_calendar(chat_id)

        access_token = (
            token_google.get("access_token")
            if token_google
            else None
        )

        if not access_token:
            link = criar_link_autorizacao_google(chat_id)

            return {
                "sucesso": False,
                "requer_autorizacao": True,
                "mensagem": (
                    "Google Calendar ainda não está conectado. "
                    f"Conecte seu Google Calendar pelo link: {link}"
                ),
            }

        ferramentas_logger.info(f"Evento criado com sucesso no Google Calendario, chat_id: {chat_id}")

        return criar_evento_google(
            titulo=titulo,
            inicio=inicio,
            descricao=descricao,
            chat_id=chat_id,
            duracao_minutos=duracao_minutos,
        )

    except Exception as erro:

        ferramentas_logger.exception(f"Erro ao criar evento no Google Calendar, chat_id: {chat_id}")

        return {
            "sucesso": False,
            "mensagem": f"Erro ao criar evento no Google Calendar: {erro}",
        }
    
# Vê que dia e horario é ✅
def data_atual_tool():
    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    return {
        "data": agora.date().isoformat(),      # "YYYY-MM-DD"
        "hora": agora.strftime("%H:%M"),       # "HH:MM"
        "datetime": agora.isoformat()          # completo
    }

@lru_cache(maxsize=1)
def carrega_Base_de_conhecimento():
    try:
        with open("Base_Conhecimento.md", "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read()
            ferramentas_logger.info("Base de conhecimento carregada com sucesso.")
            return conteudo
    except Exception as e:
        ferramentas_logger.exception(f"Erro ao carregar a base de conhecimento: {e}")


if __name__ == "__main__":

    GUIA = carrega_Base_de_conhecimento()
    print(GUIA)
