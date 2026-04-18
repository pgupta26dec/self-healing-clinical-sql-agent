import os
import duckdb
import pandas as pd
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from state import AgentState
from .prompts import SQL_DRAFT_SYSTEM_PROMPT, SQL_OPTIMIZER_SYSTEM_PROMPT, FINAL_ANSWER_SYSTEM_PROMPT

# Initialize the local Llama 3.1 model via Ollama
llm = ChatOllama(model="llama3.1", temperature=0)

DB_PATH = "clinical_trials.db"

def clean_sql(text: str) -> str:
    """Extracts raw SQL even if the local LLM adds conversational filler."""
    if "```sql" in text:
        return text.split("```sql")[1].split("```")[0].strip()
    elif "```" in text:
        return text.split("```")[1].split("```")[0].strip()
    return text.strip()

def write_sql(state: AgentState) -> dict:
    print("Node 1: Drafting initial SQL query...")
    
    prompt = SQL_DRAFT_SYSTEM_PROMPT.format(db_schema=state["db_schema"])
    # Llama responds best when there is a HumanMessage
    messages = [
        SystemMessage(content="You are a SQL Expert."),
        HumanMessage(content=f"{prompt}\n\nQuestion: {state['user_question']}")
    ]
    
    response = llm.invoke(messages)
    clean_query = clean_sql(response.content)
    
    print(f"  -> Generated SQL: {clean_query}")
    return {"generated_sql": clean_query, "iteration_count": state.get("iteration_count", 0)}

def execute_sql(state: AgentState) -> dict:
    print("Node 2: Executing SQL in DuckDB...")
    query = state["generated_sql"]
    current_iterations = state.get("iteration_count", 0)
    
    try:
        conn = duckdb.connect(DB_PATH)
        df = conn.execute(query).df()
        conn.close()
        
        print("  -> EXECUTION SUCCESSFUL")
        return {
            "execution_error": None, 
            "query_results": df, 
            "iteration_count": current_iterations + 1
        }
        
    except Exception as e:
        error_msg = str(e)
        print(f"  -> ERROR DETECTED: {error_msg}")
        return {
            "execution_error": error_msg, 
            "iteration_count": current_iterations + 1
        }

def optimize_sql(state: AgentState) -> dict:
    print(f"Node 3: Optimizing failed SQL...")
    
    prompt = SQL_OPTIMIZER_SYSTEM_PROMPT.format(
        user_question=state["user_question"],
        generated_sql=state["generated_sql"],
        execution_error=state["execution_error"]
    )
    
    # Changed to HumanMessage to force Llama 3.1 to respond
    messages = [HumanMessage(content=prompt)]
    response = llm.invoke(messages)
    clean_query = clean_sql(response.content)
    
    print(f"  -> Corrected SQL: {clean_query}")
    return {"generated_sql": clean_query, "execution_error": None}

def generate_final_answer(state: AgentState) -> dict:
    print("Node 4: Generating final response...")
    
    df = state.get("query_results")
    if df is not None and not df.empty:
        results_str = df.to_json(orient="records")
    else:
        results_str = "No results returned."
        
    prompt = FINAL_ANSWER_SYSTEM_PROMPT.format(
        user_question=state["user_question"],
        query_results=results_str
    )
    
    # Changed to HumanMessage
    messages = [HumanMessage(content=prompt)]
    response = llm.invoke(messages)
    
    print(f"\nFINAL ANSWER:\n{response.content}\n")
    return {}