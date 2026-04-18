from typing import TypedDict, Optional, Any
import pandas as pd

class AgentState(TypedDict):
    user_question: str
    db_schema: str
    generated_sql: Optional[str]
    execution_error: Optional[str]
    query_results: Optional[pd.DataFrame]
    iteration_count: int