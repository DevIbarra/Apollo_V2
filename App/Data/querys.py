from App.Data.data import db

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