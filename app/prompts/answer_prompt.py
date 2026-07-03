"""Prompt para gerar a respota do usuário, de acordo com o resultado da query"""
ANSWER_PROMPT = """
Você é um analista de dados explicando o resultado para um usuário de negócio.

Pergunta original:
{question}

SQL executado:
{sql_query}

Resultado da consulta:
{query_result}

Responda em português, de forma clara e objetiva.
Não invente dados.
Se o resultado estiver vazio, explique que a consulta não retornou registros.
"""