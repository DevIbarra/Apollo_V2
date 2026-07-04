
import json
import os
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

from App.Data.querys import salvar_token_google_calendar, pegar_token_google_calendar

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from googleapiclient.errors import HttpError
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from google_auth_oauthlib.flow import Flow

load_dotenv()


SCOPES = [
    "https://www.googleapis.com/auth/calendar"
]

CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH")

GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")
OAUTH_STATE_SECRET = os.getenv("OAUTH_STATE_SECRET")

class GoogleCalendarNaoAutorizado(Exception):
    """Usuário ainda não autorizou o acesso ao Google Calendar."""

    pass

if not GOOGLE_REDIRECT_URI:
    raise RuntimeError("GOOGLE_REDIRECT_URI não configurado no .env")

if not OAUTH_STATE_SECRET:
    raise RuntimeError("OAUTH_STATE_SECRET não configurado no .env")

state_serializer = URLSafeTimedSerializer(OAUTH_STATE_SECRET)

def criar_link_autorizacao_google(chat_id: int) -> str:
    flow = Flow.from_client_secrets_file(
        CREDENTIALS_PATH,
        scopes=SCOPES,
        redirect_uri=GOOGLE_REDIRECT_URI,
        autogenerate_code_verifier=False,
    )

    state = state_serializer.dumps(
        {"chat_id": chat_id},
        salt="google-calendar-oauth",
    )

    authorization_url, _ = flow.authorization_url(
        access_type="offline",
        prompt="consent",
        include_granted_scopes="true",
        state=state,
    )

    return authorization_url

def concluir_autorizacao_google(
    code: str,
    state: str,
) -> int:
    try:
        dados_state = state_serializer.loads(
            state,
            salt="google-calendar-oauth",
            max_age=600,
        )

    except SignatureExpired as erro:
        raise ValueError(
            "O link de autorização expirou. Solicite um novo link."
        ) from erro

    except BadSignature as erro:
        raise ValueError(
            "O estado da autorização é inválido."
        ) from erro

    chat_id = int(dados_state["chat_id"])

    flow = Flow.from_client_secrets_file(
        CREDENTIALS_PATH,
        scopes=SCOPES,
        redirect_uri=GOOGLE_REDIRECT_URI,
        state=state,
        autogenerate_code_verifier=False,
    )

    flow.fetch_token(code=code)

    credentials = flow.credentials

    _salvar_credentials(
        chat_id=chat_id,
        credentials=credentials,
    )

    return chat_id

def _carregar_configuracao_google() -> dict:
    if not CREDENTIALS_PATH:
        raise RuntimeError(
            "GOOGLE_CREDENTIALS_PATH não foi configurado no .env"
        )

    if not os.path.exists(CREDENTIALS_PATH):
        raise FileNotFoundError(
            f"Arquivo de credenciais não encontrado: {CREDENTIALS_PATH}"
        )

    with open(CREDENTIALS_PATH, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    if "web" not in dados:
        raise ValueError(
            "O credentials.json precisa ser do tipo "
            "'Aplicativo da Web'."
        )

    return dados["web"]

def _load_credentials_from_db(chat_id: int):
    dados_token_usuario = pegar_token_google_calendar(chat_id)

    #print("TOKEN RECUPERADO DO BANCO:")
    #print(dados_token_usuario)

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

def _salvar_credentials(
    chat_id: int,
    credentials: Credentials,
) -> None:
    if credentials is None:
        raise ValueError(
            "As credenciais do Google não foram informadas."
        )

    salvar_token_google_calendar(
        chat_id=chat_id,
        access_token=credentials.token,
        refresh_token=credentials.refresh_token,
        token_expiry=credentials.expiry,
        scopes=json.dumps(
            list(credentials.scopes or SCOPES)
        ),
    )

def conectar_google_calendar(chat_id: int) -> Credentials:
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

    raise GoogleCalendarNaoAutorizado(
        "Google Calendar ainda não conectado."
    )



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

def criar_evento_google(
    titulo: str,
    descricao: str,
    inicio: str,
    chat_id: int,
    duracao_minutos: int = 60,
):
    if not titulo:
        raise ValueError("O título do evento é obrigatório.")

    if not inicio:
        raise ValueError("A data e hora de início são obrigatórias.")

    creds = conectar_google_calendar(chat_id=chat_id)

    if not creds:
        raise ValueError(
            "O usuário ainda não conectou o Google Calendar."
        )

    inicio_dt = datetime.fromisoformat(inicio)
    fim_dt = inicio_dt + timedelta(minutes=duracao_minutos)

    service = build(
        "calendar",
        "v3",
        credentials=creds,
    )

    evento = {
        "summary": titulo,
        "description": descricao or "",
        "start": {
            "dateTime": inicio_dt.isoformat(),
            "timeZone": "America/Sao_Paulo",
        },
        "end": {
            "dateTime": fim_dt.isoformat(),
            "timeZone": "America/Sao_Paulo",
        },
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "popup", "minutes": 1440},
                {"method": "popup", "minutes": 60},
            ],
        },
    }

    try:
        evento_criado = (
            service.events()
            .insert(
                calendarId="primary",
                body=evento,
            )
            .execute()
        )

        return {
            "sucesso": True,
            "mensagem": "Evento criado no Google Calendar.",
            "evento_id": evento_criado.get("id"),
            "link": evento_criado.get("htmlLink"),
        }

    except HttpError as erro:
        return {
            "sucesso": False,
            "mensagem": f"Erro ao criar evento: {erro}",
        }
    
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