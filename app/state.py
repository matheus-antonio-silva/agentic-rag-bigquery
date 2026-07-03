"""Importacao das Libs"""
from typing  import TypedDict,Optional,List,Dict,Any

# Criacao da Classe do agente

class AgentState(TypedDict):
    question : str
    tables : Optional[List[str]]
    schemas : Optional[str]
    selected_tables : Optional[List[str]]
    sql_query : Optional[str]
    validation_error : Optional[str]
    query_result : Optional[List[Dict[str,Any]]]
    final_answer : Optional[str]