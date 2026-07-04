from App.Data.data import db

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
        return True
    except Exception as e:
        print(f"Erro ao salvar conversa: {e}")
        db.connection.rollback()
        return False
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
        return True
    except Exception as e:
        print(f"Erro ao salvar token do Google Calendar: {e}")
        db.connection.rollback()
        return False
    finally:
        db_salvar_token.close()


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
            return {
                "access_token": result[0],
                "refresh_token": result[1],
                "token_expiry": result[2],
                "scopes": result[3]
            }
        else:
            return None
    except Exception as e:
        print(f"Erro ao pegar token do Google Calendar: {e}")
        return None
    finally:
        db_pegar_token.close()

if __name__ == "__main__":
    # Teste de salvar e pegar token do Google Calendar
  
    print(pegar_token_google_calendar(1234567890))