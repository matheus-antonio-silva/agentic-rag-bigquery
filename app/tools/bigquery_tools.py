""" Importando libs para utilizar o bigquery"""

from google.cloud import bigquery
from app.config.settings import settings

# Definindo o client do bigquery

client = bigquery.Client(project=settings.GCP_PROJECT_ID)

# Criando funcao para listar as tabelas

def list_tables() -> list[str]:
    
    # Query para listar as tabelas dentro do Schema
    query = f"""
    SELECT
        table_name
    FROM `{settings.dataset_full_name}.INFORMATION_SCHEMA.TABLES`
    ORDER BY table_name
    """

    # Resultado da query
    result = client.query(query).result()

    # Retornando a lista dos resultados das tabelas

    return [row.table_name for row in result]


# Criando funcao para ler o schema das tabelas

def get_table_schemas(table_names: list[str] | None = None) -> str:
    # Se receber lista de tabelas, cria filtro WHERE
    filter_clause = ""

    if table_names:
        tables_formatted = ", ".join([f"'{table}'" for table in table_names])
        filter_clause = f"WHERE table_name IN ({tables_formatted})"

    # Query para buscar colunas e tipos das tabelas
    query = f"""
    SELECT
        table_name,
        column_name,
        data_type
    FROM `{settings.dataset_full_name}.INFORMATION_SCHEMA.COLUMNS`
    {filter_clause}
    ORDER BY table_name, ordinal_position
    """

    # Resultado da query
    result = client.query(query).result()

    # Organizando o schema por tabela
    schemas = {}

    for row in result:
        schemas.setdefault(row.table_name, [])
        schemas[row.table_name].append(f"{row.column_name} {row.data_type}")

    # Transformando em texto para o agente entender depois
    text_schema = ""

    for table, columns in schemas.items():
        text_schema += f"\nTabela: {table}\n"
        text_schema += "\n".join([f"- {column}" for column in columns])
        text_schema += "\n"

    return text_schema

# Criando funcao para executar query dentro do Bigquery

def run_query(sql_query : str) -> list[dict]:

    # Configuração para limitar custo da consulta
    job_config =bigquery.QueryJobConfig(
        maximum_bytes_billed = 100_000_000
    )

    # Executando a query
    query_job = client.query(sql_query,job_config=job_config)

    # Coletando o resultado da query
    result = query_job.result()

    # Convertendo o result em uma list de dicionário
    return [dict(row.items()) for row in result]

