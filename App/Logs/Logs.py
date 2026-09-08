import logging
import os
import traceback as traceback_module
import threading

from datetime import datetime
from App.Data.data import db


_log_local = threading.local()
_fallback_lock = threading.Lock()


def write_fallback_log(categoria, status, mensagem, erro=None):
    data_atual = datetime.now()
    data_pasta = data_atual.strftime("%Y-%m-%d")
    timestamp = data_atual.strftime("%Y-%m-%d %H:%M:%S")
    categoria_segura = str(categoria).replace("/", "_").replace("\\", "_")
    pasta_base = os.path.join(os.path.dirname(__file__), data_pasta)

    pasta_log = os.path.join(
        pasta_base,
        categoria_segura,
    )

    arquivo_log = os.path.join(pasta_log, f"{categoria_segura}_db_fallback.log")
    arquivo_geral = os.path.join(pasta_base, "db_fallback.log")
    erro_texto = f"\nERRO BANCO: {erro}" if erro else ""
    conteudo = (
        f"{timestamp} | {status} | {categoria}\n"
        f"{mensagem}"
        f"{erro_texto}\n"
        f"{'-' * 80}\n"
    )

    with _fallback_lock:
        try:
            os.makedirs(pasta_log, exist_ok=True)
            with open(arquivo_log, "a", encoding="utf-8") as arquivo:
                arquivo.write(conteudo)
        except Exception as erro_arquivo_categoria:
            os.makedirs(pasta_base, exist_ok=True)
            conteudo_geral = (
                f"{conteudo}"
                f"ERRO AO GRAVAR ARQUIVO DA CATEGORIA: {erro_arquivo_categoria}\n"
                f"{'-' * 80}\n"
            )
            with open(arquivo_geral, "a", encoding="utf-8") as arquivo:
                arquivo.write(conteudo_geral)


class DBLogger(logging.Handler):

    def __init__(self, categoria: str):
        super().__init__()
        self.categoria = categoria

    def emit(self, record):

        if getattr(_log_local, "gravando_log", False):
            return

        try:
            _log_local.gravando_log = True

            from App.Data.querys import salvar_log

            mensagem = record.getMessage()

            if record.exc_info:
                traceback_text = "".join(
                    traceback_module.format_exception(*record.exc_info)
                )

                mensagem = f"{mensagem}\n\n{traceback_text}"

            salvar_log(
                categoria=self.categoria,
                status=record.levelname,
                mensagem=mensagem,
            )

        except Exception as erro:

            print(f"❌ Erro ao salvar log no banco: {erro}")

            write_fallback_log(
                categoria=self.categoria,
                status="ERROR",
                mensagem=record.getMessage(),
                erro=str(erro),
            )

        finally:
            _log_local.gravando_log = False


def create_logger(
    name: str,
    grupo: str,
    level=logging.INFO,
    console: bool = False,
):
    logger_key = f"{grupo}_{name}"
    logger = logging.getLogger(logger_key)

    if getattr(logger, "_is_configured", False):
        return logger

    logger.handlers.clear()
    logger.setLevel(logging.DEBUG)

    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")

    db_handler = DBLogger(categoria=grupo)
    db_handler.setLevel(level)
    db_handler.setFormatter(fmt)
    logger.addHandler(db_handler)

    if console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(fmt)
        logger.addHandler(console_handler)

    logger.propagate = False
    logger._is_configured = True

    return logger


# ============================ LOGGERS ============================ #
db_logger = create_logger("DataBase", "DataBase", level=logging.INFO, console=False)

ferramentas_logger = create_logger("Ferramentas", "Ferramentas", level=logging.INFO, console=False)

Query_logger = create_logger("Query", "Query", level=logging.INFO, console=False)

Google_api = create_logger("Google_API", "Google_API", level=logging.INFO, console=False)