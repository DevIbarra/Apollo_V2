
from App.Chat.IA_LLM import chamar_agente_llm

from App.Data.querys import salvar_conversa
from App.Utils.Ferramenta import carrega_Base_de_conhecimento

historicos_por_usuario = {}


def get_history(user_id: str):
    if user_id not in historicos_por_usuario:
        historicos_por_usuario[user_id] = [
            {"role": "system", "content": carrega_Base_de_conhecimento()},
        ]

    return historicos_por_usuario[user_id]


def responder_apollo(chat_id: int, texto: str) -> str:
    user_id = str(chat_id)
    history = get_history(user_id)

    salvar_conversa(
        usuario="usuario",
        chat_id=chat_id,
        conversa=texto,
    )

    resposta = chamar_agente_llm(
        history=history,
        texto_usuario=texto,
        chat_id=user_id,
    )

    salvar_conversa(
        usuario="apollo",
        chat_id=chat_id,
        conversa=resposta,
    )

    return resposta

if __name__ == "__main__":
    user_id = "1234567891"  # ID do usuário para teste

    print("=== Apollo IA iniciado ===")
    print("Digite sua mensagem ou 'sair' para encerrar.\n")

    while True:
        texto = input("Você: ").strip()

        if texto.lower() in ["sair", "exit", "quit"]:
            print("Apollo: Até mais!")
            break

        if not texto:
            continue

        try:
            resposta = responder_apollo(user_id, texto)
            print(f"Apollo: {resposta}\n")

        except Exception as e:
            print(f"Erro ao chamar Apollo: {e}\n")