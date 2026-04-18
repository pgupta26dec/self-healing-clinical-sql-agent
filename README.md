# Self-Healing Clinical SQL Agent 🏥🤖

An autonomous, self-correcting Text-to-SQL agent built with **LangGraph**, **DuckDB**, and **Ollama (Llama 3.1)** to analyze clinical trial operations.

## 📌 Project Overview
Healthcare and clinical trial data are complex and highly relational. When querying this data using LLMs, zero-shot Text-to-SQL generation frequently fails due to syntax errors, hallucinated columns, or incorrect table joins. 

This project implements an **Evaluator-Optimizer (Reflection) Pattern** using LangGraph. Instead of returning a failed query, the agent intercepts the database error, reflects on its mistake, and rewrites the SQL autonomously until it executes successfully. 

**This version runs 100% locally for maximum data privacy and zero API costs.**

## 🏗️ Architecture: The Reflection Loop
This agent utilizes a stateful Directed Acyclic Graph (DAG) to manage execution and error handling:

1. **Draft (`write_sql`):** Generates initial SQL based on the user's prompt and the dynamic database schema.
2. **Execute (`execute_sql`):** Runs the query against a local DuckDB instance.
3. **Optimize (`optimize_sql`):** If DuckDB throws an error, the local LLM (Llama 3.1) reads the traceback, corrects the SQL, and loops back to execution.
4. **Respond (`generate_final_answer`):** Translates the resulting dataframe into a human-readable insight.

## 🛠️ Tech Stack
* **Orchestration:** LangGraph, LangChain
* **LLM Engine:** Ollama (Llama 3.1)
* **Database:** DuckDB
* **Language:** Python 3.10+
* **Domain Data:** Synthetic Clinical Trial Operations

## 🚀 Quick Start

**1. Install Ollama and the Model:**
Download Ollama and pull the model:
`ollama pull llama3.1`

**2. Clone the repository and install dependencies:**
`git clone https://github.com/yourusername/self-healing-clinical-sql-agent.git`
`cd self-healing-clinical-sql-agent`
`pip install -r requirements.txt`

**3. Initialize the DuckDB Schema:**
`python database/init_db.py`

**4. Run the LangGraph Agent:**
`python main.py`

## 🧪 Self-Healing in Action
In testing, the agent frequently encounters "hallucinated" column names (e.g., assuming `sites.id` exists when the schema uses `sites.site_id`). 

**The Loop Logic:**
* **Initial Attempt:** Fails with `Binder Error: Table "sites" does not have a column named "id"`
* **Reflection:** Llama 3.1 identifies the correct join key from the provided schema.
* **Final Result:** Successfully executes the corrected query and provides the analyst with a summary.