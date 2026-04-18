from langgraph.graph import StateGraph, END
from state import AgentState
import duckdb

# Import the real, LLM-powered nodes we built
from nodes import write_sql, execute_sql, optimize_sql, generate_final_answer

# ==========================================
# SCHEMA EXTRACTION (The Fix!)
# ==========================================

def get_database_schema(db_path="clinical_trials.db") -> str:
    """Dynamically pulls the exact table and column names from DuckDB."""
    try:
        conn = duckdb.connect(db_path)
        tables_df = conn.execute("SHOW TABLES").df()
        
        schema_str = "Database Schema:\n"
        for table_name in tables_df['name']:
            columns_df = conn.execute(f"DESCRIBE {table_name}").df()
            col_details = [f"{row['column_name']} ({row['column_type']})" for _, row in columns_df.iterrows()]
            schema_str += f"- Table: {table_name} | Columns: {', '.join(col_details)}\n"
            
        conn.close()
        return schema_str
    except Exception as e:
        return f"Error reading schema: {e}"

# ==========================================
# EDGE ROUTING LOGIC
# ==========================================

def route_after_execution(state: AgentState) -> str:
    """Decides where to go after DuckDB attempts to run the query."""
    error = state.get("execution_error")
    iterations = state.get("iteration_count", 0)
    
    if error and iterations < 3:
        return "optimize_sql"  # Route to reflection node
    elif error and iterations >= 3:
        print("Max iterations reached. Failing gracefully.")
        return END             # Stop infinite loops
    
    return "generate_final_answer" # Route to success

# ==========================================
# GRAPH COMPILATION
# ==========================================

workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("write_sql", write_sql)
workflow.add_node("execute_sql", execute_sql)
workflow.add_node("optimize_sql", optimize_sql)
workflow.add_node("generate_final_answer", generate_final_answer)

# Add Edges
workflow.set_entry_point("write_sql")
workflow.add_edge("write_sql", "execute_sql")
workflow.add_conditional_edges("execute_sql", route_after_execution)
workflow.add_edge("optimize_sql", "execute_sql") # The Reflection Loop
workflow.add_edge("generate_final_answer", END)

# Compile
app = workflow.compile()

if __name__ == "__main__":
    print("--- Extracting Schema from DuckDB ---")
    actual_schema = get_database_schema()
    print(actual_schema) # Print it so you can see what the LLM sees!
    
    print("\n--- Starting LangGraph Execution ---")
    initial_state = {
        "user_question": "Which 3 countries have the highest rate of 'Severe' adverse events per patient in our Phase 3 trials?",
        "db_schema": actual_schema,  # Injecting the real schema here!
        "iteration_count": 0
    }
    app.invoke(initial_state)