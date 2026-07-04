from decimal import Decimal
from datetime import datetime, date, time
from typing import Optional
from zoneinfo import ZoneInfo

from datetime import datetime, timedelta, date, time
from App.Api.Google import criar_evento_google
#from App.Log.Logs import ferramentas_logger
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

        return criar_evento_google(
            titulo=titulo,
            inicio=inicio,
            descricao=descricao,
            chat_id=chat_id,
            duracao_minutos=duracao_minutos,
        )

    except Exception as erro:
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



if __name__ == "__main__":
    resultado = criar_evento_google_tool(
        titulo="Evento de teste",
        inicio="2026-06-28T15:00:00-03:00",
        descricao="Teste da integração",
        duracao_minutos=60,
        chat_id=1928375952,
    )

    print(resultado)
