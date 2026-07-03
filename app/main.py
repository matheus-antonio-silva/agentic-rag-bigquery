# Importando o Agente de IA
from app.graph import build_graph

# Compilando o Grafo

graph = build_graph()

# Funcao para realizar perguntas para o Agente

def ask(question : str):
    # Definindo o estado inicial do Agente
    estado_inicial = {
        "question": question,
        "tables": None,
        "schemas": None,
        "selected_tables": None,
        "sql_query": None,
        "validation_error": None,
        "query_result": None,
        "final_answer": None
    }

    # Setando o Agente
    result = graph.invoke(estado_inicial)

    print(f'\nTabelas selecionadas:')
    print(result["selected_tables"])

    print("\nSQL gerado:")
    print(result["sql_query"])

    print("\nResposta:")
    print(result["final_answer"])

    print("\n" + "-" * 80 + "\n")

# Criando funcao para Chat com o Agente de IA
def chat():
    print("Agente BigQuery iniciado.")
    print("Digite sua pergunta ou 'sair' para encerrar.\n")

    while True:
        question = input("Você: ").strip()

        if question.lower() in ["sair", "exit", "quit"]:
            print("Encerrando o agente.")
            break

        if not question:
            print("Digite uma pergunta válida.\n")
            continue

        try:
            ask(question)
        except Exception as error:
            print("\nErro ao processar a pergunta:")
            print(error)
            print("\n" + "-" * 80 + "\n")


if __name__ == "__main__":
    chat()