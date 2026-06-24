
import json
import os
from datetime import datetime, timezone
from dotenv import load_dotenv

from App.Data.querys import salvar_token_google_calendar, pegar_token_google_calendar

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request


load_dotenv()


SCOPES = [
    "https://www.googleapis.com/auth/calendar"
]

CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH")


def _carregar_configuracao_google() -> dict:
    if not CREDENTIALS_PATH:
        raise RuntimeError(
            "GOOGLE_CREDENTIALS_PATH não foi configurado no .env"
        )

    if not os.path.exists(CREDENTIALS_PATH):
        raise FileNotFoundError(
            f"Arquivo de credenciais não encontrado: {CREDENTIALS_PATH}"
        )

    with open(
        CREDENTIALS_PATH,
        "r",
        encoding="utf-8",
    ) as arquivo:
        dados = json.load(arquivo)

    if "installed" not in dados:
        raise ValueError(
            "O credentials.json precisa ser do tipo "
            "'Aplicativo para computador'."
        )

    return dados["installed"]

def _load_credentials_from_db(chat_id: int,) -> Credentials | None:
    dados_token_usuario = pegar_token_google_calendar(chat_id)

    if not dados_token_usuario:
        return None

    config_google = _carregar_configuracao_google()

    scopes_banco = dados_token_usuario.get("scopes")

    if isinstance(scopes_banco, str):
        try:
            scopes = json.loads(scopes_banco)
        except json.JSONDecodeError:
            scopes = scopes_banco.split()
    else:
        scopes = scopes_banco or SCOPES

    credentials = Credentials(
        token=dados_token_usuario.get("access_token"),
        refresh_token=dados_token_usuario.get("refresh_token"),
        token_uri=config_google.get(
            "token_uri",
            "https://oauth2.googleapis.com/token",
        ),
        client_id=config_google["client_id"],
        client_secret=config_google["client_secret"],
        scopes=scopes,
    )

    token_expiry = dados_token_usuario.get(
        "token_expiry"
    )

    if token_expiry:
        if isinstance(token_expiry, str):
            token_expiry = datetime.fromisoformat(
                token_expiry.replace("Z", "+00:00")
            )

        if token_expiry.tzinfo is not None:
            token_expiry = (
                token_expiry
                .astimezone(timezone.utc)
                .replace(tzinfo=None)
            )

        credentials.expiry = token_expiry

    return credentials

def _salvar_credentials(chat_id: int,credentials: Credentials| None = None,) -> None:
    salvar_token_google_calendar(
        chat_id=chat_id,
        access_token=credentials.token,
        refresh_token=credentials.refresh_token,
        token_expiry=credentials.expiry,
        scopes=json.dumps(
            list(credentials.scopes or SCOPES)
        ),
        
    )

def conectar_google_calendar(
    chat_id: int,
) -> Credentials:
    credentials = _load_credentials_from_db(chat_id)

    if credentials and credentials.valid:
        return credentials

    if (
        credentials
        and credentials.expired
        and credentials.refresh_token
    ):
        credentials.refresh(Request())

        _salvar_credentials(
            chat_id=chat_id,
            credentials=credentials,
        )

        return credentials

    flow = InstalledAppFlow.from_client_secrets_file(
        CREDENTIALS_PATH,
        SCOPES,
    )

    credentials = flow.run_local_server(
        port=0,
        access_type="offline",
        prompt="consent",
    )

    _salvar_credentials(
        chat_id=chat_id,
        credentials=credentials,
    )

    return credentials

def obter_servico_google_calendar(chat_id: int):
    credentials = conectar_google_calendar(chat_id)

    return build(
        "calendar",
        "v3",
        credentials=credentials,
    )

def listar_eventos(chat_id: int):
    service = obter_servico_google_calendar(chat_id)

    eventos = (
        service.events()
        .list(
            calendarId="primary",
            maxResults=10,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )

    return eventos.get("items", [])

if __name__ == "__main__":
    chat_id = 1928375952

    try:
        eventos = listar_eventos(chat_id)

        if not eventos:
            print("Nenhum evento encontrado.")

        for evento in eventos:
            inicio = evento["start"].get(
                "dateTime",
                evento["start"].get("date"),
            )

            print(
                inicio,
                "-",
                evento.get("summary", "Sem título"),
            )

    except Exception as erro:
        print(f"Erro ao acessar Google Calendar: {erro}")