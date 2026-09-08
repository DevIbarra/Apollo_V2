from App.Data.data import db
from App.Logs.Logs import db_logger

## ============= Salvar no banco de dados ============= ##

# ============== Salva conversas ============== #
def salvar_conversa(usuario: str, chat_id: int, conversa: str):
    db_salvar_conversa = db.connection.cursor()
    try:
        db_salvar_conversa.execute(
            "INSERT INTO conversa (usuario, chat_id, conversa) VALUES (%s, %s, %s)",
            (usuario, chat_id, conversa)
        )
        db.connection.commit()
        db_logger.info(f"Conversa salva com sucesso no banco de dados, chat_id: {chat_id}")
    except Exception as e:
        db_logger.exception(f"Erro ao salvar conversa: {e}")
        db.connection.rollback()
    finally:
        db_salvar_conversa.close()

# ============ Salva tokens do Google Calendar ============== #

def salvar_token_google_calendar(chat_id: int, access_token: str, refresh_token: str, token_expiry: str, scopes: str):
    db_salvar_token = db.connection.cursor()
    try:
        db_salvar_token.execute(
            "INSERT INTO google_calendar_tokens (chat_id, access_token, refresh_token, token_expiry, scopes) VALUES (%s, %s, %s, %s, %s)",
            (chat_id, access_token, refresh_token, token_expiry, scopes)
        )
        db.connection.commit()
        db_logger.info(f"Token do Google Calendar salvo com sucesso no banco de dados, chat_id: {chat_id}")
        return True
    except Exception as e:
        db_logger.exception(f"Erro ao salvar token do Google Calendar: {e}")
        db.connection.rollback()
        return False
    finally:
        db_salvar_token.close()

# ========= Salva agendamento no banco ========= #

def salvar_agendamento(chat_id: int, descricao: str, horario: str, data: str):
    db_salvar_agendamento = db.connection.cursor()
    try:
        db_salvar_agendamento.execute(
            "INSERT INTO agenda(data, descricao, horario, chat_id) VALUES(%s, %s, %s, %s);",
            (data, descricao, horario, chat_id)
        )
        db.connection.commit()
        db_logger.info(f"Agendamento salvo com sucesso no banco de dados, chat_id: {chat_id}")
    except Exception as e:
        db_logger.exception(f"Erro ao salvar agendamento: {e}")
        db.connection.rollback()
    finally:
        db_salvar_agendamento.close()

# ============= Salva log no banco ============= #

def salvar_log(categoria: str, status: str, mensagem: str):
    cursor = db.connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO Logs (categoria, status, mensagem)
            VALUES (%s, %s, %s)
            """,
            (categoria, status, mensagem)
        )
        db.connection.commit()
    except Exception:
        db.connection.rollback()
        raise
    finally:
        cursor.close()

## ====================================================== ##

## =========== Consultas no banco de dados ============== ##

# ============ pega tokens do Google Calendar ============== #
def pegar_token_google_calendar(chat_id: int):
    db_pegar_token = db.connection.cursor()
    try:
        db_pegar_token.execute(
            "SELECT access_token, refresh_token, token_expiry, scopes FROM google_calendar_tokens WHERE chat_id = %s",
            (chat_id,)
        )
        result = db_pegar_token.fetchone()
        if result:
            db_logger.info(f"Token do Google Calendar encontrado, chat_id: {chat_id}")
            return {
                "access_token": result[0],
                "refresh_token": result[1],
                "token_expiry": result[2],
                "scopes": result[3]
            }
        else:
            db_logger.info(f"Token do Google Calendar não encontrado, chat_id: {chat_id}")
            return None
    except Exception as e:
        db_logger.exception(f"Erro ao pegar token do Google Calendar: {e}")
        return None
    finally:
        db_pegar_token.close()

if __name__ == "__main__":
    # Teste de salvar e pegar token do Google Calendar

    print(salvar_agendamento(1928375952, 'Reunião', '10:00', '10/09/26'))