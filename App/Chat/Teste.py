import sys
import os

# Volta uma pasta (para o diretório 'App') e adiciona ao caminho do Python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from Api.Google import *

def load_eventos(chat_id: int):
    try:
        todos_eventos = listar_eventos(chat_id)
        print(todos_eventos)
    except Exception as erro:
        print(f"Erro ao listar eventos: {erro}")

if __name__ == "__main__":
    chat_id = 1928375952
    load_eventos(chat_id)