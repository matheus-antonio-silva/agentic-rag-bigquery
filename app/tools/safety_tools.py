# Lista de comandos proibidos, para garantir que o agente realize apenas comandos de leitura
FORBIDDEN_KEYWORDS = [
    "DELETE",
    "UPDATE",
    "INSERT",
    "MERGE",
    "DROP",
    "TRUNCATE",
    "ALTER",
    "CREATE",
    "GRANT",
    "REVOKE"
]


# Criando função segura, para garantir que o agente tenha somente acesso de leitura
def validate_read_only_sql(sql_query: str) -> tuple[bool, str | None]:
    upper_sql = sql_query.upper().strip()

    # Verifica se a query começa com SELECT
    if not (upper_sql.startswith("SELECT") or upper_sql.startswith("WITH")):
        return False, "A query precisa começar com SELECT ou WITH."

    # Verifica se há comandos não permitidos
    for keyword in FORBIDDEN_KEYWORDS:
        if keyword in upper_sql:
            return False, f"A query contém comando não permitido: {keyword}"

    return True, None