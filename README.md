# Self-Healing Clinical SQL Agent 🏥🤖

An autonomous, self-correcting Text-to-SQL agent built with **LangGraph** and **DuckDB** to analyze clinical trial operations.

## 📌 Project Overview
Healthcare and clinical trial data are notoriously complex and highly relational. When querying this data using Large Language Models (LLMs), zero-shot Text-to-SQL generation frequently fails due to syntax errors, hallucinated columns, or incorrect table joins. 

This project implements an **Evaluator-Optimizer (Reflection) Pattern** using LangGraph. Instead of returning a failed query, the agent intercepts the database error, reflects on its mistake, and rewrites the SQL autonomously until it executes successfully.

## 🏗️ Architecture: The Reflection Loop
This agent utilizes a stateful Directed Acyclic Graph (DAG) to manage execution and error handling:

1. **Draft (`write_sql`):** Generates an initial SQL query based on the user's prompt and the database schema.
2. **Execute (`execute_sql`):** Runs the query against a local DuckDB instance.
3. **Optimize (`optimize_sql`):** If DuckDB throws an execution error, the graph routes here. The LLM reads the exact traceback, corrects the SQL, and loops back to the Execution node.
4. **Respond (`generate_final_answer`):** Once execution is successful, the dataframe is translated into a human-readable insight.

## 🛠️ Tech Stack
* **Orchestration:** LangGraph, LangChain
* **Database / Execution Engine:** DuckDB
* **Language:** Python 3.10+
* **Domain Data:** Synthetic Clinical Trial Operations (Trials, Sites, Patients, Adverse Events)

## 🚀 Quick Start

**1. Clone the repository and install dependencies:**
`bash
git clone https://github.com/yourusername/self-healing-clinical-sql-agent.git
cd self-healing-clinical-sql-agent
pip install -r requirements.txt
`

**2. Initialize the DuckDB Schema:**
`bash
python database/init_db.py
`

**3. Run the LangGraph Agent:**
`bash
python main.py
`

## 🧪 Example "Trap" Prompt
**Prompt:** *"Which 3 countries have the highest rate of 'Severe' adverse events per patient in our Phase 3 trials?"*

*Why this is difficult:* It requires joining four distinct tables and correctly calculating a denominator (unique enrolled patients vs. total events). The agent will typically fail on the first attempt, triggering the self-healing LangGraph loop to correct the denominator logic before returning the final answer.
