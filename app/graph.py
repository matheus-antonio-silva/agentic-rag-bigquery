"""Importacao das Libs"""
from langgraph.graph import StateGraph,END
from langchain_openai import ChatOpenAI

"""Importacao das Funcoes criada no código"""
from app.state import AgentState
from app.config.settings import settings
from app.tools.bigquery_tools import list_tables,get_table_schemas,run_query
from app.tools.safety_tools import validate_read_only_sql

"""Importacao dos Prompts"""
from app.prompts.planner_prompt import PLANNER_PROMPT
from app.prompts.sql_generator_prompt import SQL_GENERATOR_PROMPT
from app.prompts.answer_prompt import ANSWER_PROMPT

# Definicao do LLM
llm = ChatOpenAI(
    model = 'gpt-4.1-mini',
    temperature = 0
)

# Criacao da funcao do agente para listar as tabelas

def load_tables_node(state : AgentState) -> AgentState:

    # Carregando tabelas
    tables = list_tables()
    # Definindo as tabelas no estado do agente
    state['tables'] = tables
    # Retorno do estado do Agente
    return state

# Criacao da funcao para selecionar as tabelas do BigQuery
def select_tables_node(state: AgentState) -> AgentState:

    # Definindo o Prompt
    prompt = PLANNER_PROMPT.format(
        question=state["question"],
        tables="\n".join(state["tables"])
    )

    # Criando a invocacao do LLM
    response = llm.invoke(prompt)

    # Retorando as tabelas
    selected_tables = [
        table.strip()
        for table in response.content.split(",")
        if table.strip()
    ]

    # Retornando o estado dos agentes com a tabela selecionada
    state["selected_tables"] = selected_tables
    return state


# Criando funcao para carregar o Schema das tabelas
def load_schemas_node(state: AgentState) -> AgentState:
    # Gerando o Schema das tabelas
    schemas = get_table_schemas(state["selected_tables"])
    # Armazenando o Schema das tabelas dentro do estado do Agente
    state["schemas"] = schemas
    # Retornando o estado do Agente
    return state


# Criando funcao para gerar a query SQL
def generate_sql_node(state: AgentState) -> AgentState:
    
    # Definindo o Prompt
    prompt = SQL_GENERATOR_PROMPT.format(
        project_id=settings.GCP_PROJECT_ID,
        dataset=settings.BIGQUERY_DATASET,
        question=state["question"],
        schemas=state["schemas"]
    )

    # Enviando informacoes para LLM
    response = llm.invoke(prompt)

    # Coletando a query respondida pelo agente
    sql_query = response.content.strip()
    sql_query = sql_query.replace("```sql", "").replace("```", "").strip()

    # Coletando a query gerado pelo agente
    state["sql_query"] = sql_query
    # Retornando o estado do Agente
    return state


# Criando funcao para validar que somente querys com Select será construida
def validate_sql_node(state: AgentState) -> AgentState:
    
    # Funcao para validar se há apenas Select dentro da query
    is_valid, error = validate_read_only_sql(state["sql_query"])

    # Se houver valores diferente de Select
    if not is_valid:
        # Retorna erro
        state["validation_error"] = error
    # Se somente houver valor de Select
    else:
        # Nao retorna erro
        state["validation_error"] = None
    # Retornando o estado do Agente
    return state


# Criando funcao para verificar se o processo deve seguir para executar a query
def should_execute_query(state: AgentState) -> str:
    # Verifica se o estado do agente é de erro de acordo com a validacao da query
    if state["validation_error"]:
        # se for erro, retorna erro
        return "error"
    # Se nao contiver erro, retorna o estado de execucao
    return "execute"


# Cria funcao para executar a query
def execute_sql_node(state: AgentState) -> AgentState:
    # Retorna o resultado da query
    result = run_query(state["sql_query"])
    # Armazena o resultado no estado do agente
    state["query_result"] = result
    # Retornando o estado do Agente
    return state


# criando funcao para definir o erro da consulta
def error_node(state: AgentState) -> AgentState:
    # Caso nao seja possível realizar a consulta, gerara o erro
    state["final_answer"] = f"Não consegui executar a consulta. Motivo: {state['validation_error']}"
    # Retorna o estado atual do Agente 
    return state


# Criando funcao para responder o usuário
def answer_node(state: AgentState) -> AgentState:
    # definiccao do Promtp
    prompt = ANSWER_PROMPT.format(
        question=state["question"],
        sql_query=state["sql_query"],
        query_result=state["query_result"]
    )

    # Invocando o LLM
    response = llm.invoke(prompt)
    # Retornando a resposta
    state["final_answer"] = response.content
    # Definindo o estado do agente
    return state


# Costruindo o Worflow do Agente

def build_graph():

    # Criando o Workflow com o estado do Agente
    workflow = StateGraph(AgentState)


    # Definindo os nós do Agente com as funcoes definidas
    workflow.add_node("load_tables", load_tables_node)
    workflow.add_node("select_tables", select_tables_node)
    workflow.add_node("load_schemas", load_schemas_node)
    workflow.add_node("generate_sql", generate_sql_node)
    workflow.add_node("validate_sql", validate_sql_node)
    workflow.add_node("execute_sql", execute_sql_node)
    workflow.add_node("error", error_node)
    workflow.add_node("answer", answer_node)

    # Definindo o ponto inicial do Workflow
    workflow.set_entry_point("load_tables")

    # Definindo os fluxos entre os nós
    workflow.add_edge("load_tables", "select_tables")
    workflow.add_edge("select_tables", "load_schemas")
    workflow.add_edge("load_schemas", "generate_sql")
    workflow.add_edge("generate_sql", "validate_sql")

    # Definindo a condicao do validate SQL, se houver erro, nao execute
    workflow.add_conditional_edges(
        "validate_sql",
        should_execute_query,
        {
            "execute": "execute_sql",
            "error": "error"
        }
    )

    # Definindo o fluxo final entre os no
    workflow.add_edge("execute_sql", "answer")
    workflow.add_edge("answer", END)
    workflow.add_edge("error", END)

    # Compilando o Agente
    return workflow.compile()