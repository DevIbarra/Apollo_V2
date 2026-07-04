TOOLS = [
  {
      "type": "function",
      "function": {
          "name": "criar_evento_google_tool",
          "description": (
              "Cria um evento de 1 hora no Google Calendar "
              "do usuário atual."
          ),
          "parameters": {
              "type": "object",
              "properties": {
                  "titulo": {
                      "type": "string",
                      "description": "Título do evento.",
                  },
                  "descricao": {
                      "type": "string",
                      "description": "Descrição opcional do evento.",
                  },
                  "inicio": {
                      "type": "string",
                      "description": (
                          "Data e hora inicial em ISO 8601. "
                          "Exemplo: 2026-06-25T14:00:00-03:00"
                      ),
                  },
              },
              "required": [
                  "titulo",
                  "inicio",
              ],
          },
      },
  },
    {
      "type": "function",
      "function": {
        "name": "data_atual_tool",
        "description": "Retorna a data e hora atual no fuso America/Sao_Paulo.",
        "parameters": {
          "type": "object",
          "properties": {},
          "required": []
        }
      }
    },
]