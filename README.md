# AI SQL Assistant

AI SQL Assistant is a modern, high-performance web application that translates natural language prompts into optimized SQL queries, validates them against your database schema, performs impact analysis, and executes them against configured MySQL or PostgreSQL databases.

---

## 🚀 Key Features

*   **Dynamic Dashboard**: Live monitoring of database metrics including total query counts, execution rates, average response times, query execution logs, and daily query activity.
*   **AI SQL Query Generator**: Convert natural language queries to database-specific SQL instantly using a local Ollama LLM.
*   **Query Explainer & Impact Analyzer**: Understand generated queries and forecast resource cost/affected rows without execution (via database `EXPLAIN` analysis).
*   **SQL Validation**: Automatically check queries for security constraints (e.g. SELECT-only limits) and syntax correctness before execution.
*   **Interactive Schema Explorer**: Visualize database tables, column names, data types, and primary/foreign key mappings.
*   **Persistent Query History**: Log generated queries, execution times, success rates, and errors.

---

## 🛠️ Architecture

*   **Frontend**: React (19), Vite (8), Recharts for data visualizations, and TailwindCSS (4) for premium styling.
*   **Backend**: FastAPI (Python 3), SQLAlchemy ORM for database connections.
*   **LLM Interface**: Local Ollama instance running optimized models (like `llama3`).

---

## ⚙️ Setup and Installation

### 1. Prerequisites
Ensure you have the following installed on your machine:
*   [Node.js](https://nodejs.org/) (v18+)
*   [Python](https://www.python.org/) (v3.10+)
*   [Ollama](https://ollama.com/) (installed and running locally)
*   [MySQL](https://www.mysql.com/) (active database server)

### 2. LLM Setup
Run the following command to download the default LLM:
```bash
ollama pull llama3
```

### 3. Backend Setup
1.  Navigate to the `backend/` directory or run from the root:
    ```bash
    # Create virtual environment
    python -m venv venv
    
    # Activate virtual environment
    # Windows:
    venv\Scripts\activate
    # macOS/Linux:
    source venv/bin/activate
    
    # Install dependencies
    pip install -r backend/requirements.txt
    ```

2.  Configure your environment variables. Create a `backend/.env` file with the following keys:
    ```env
    # Database Connection Strings
    MYSQL_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/college
    POSTGRES_URL=postgresql://username:password@localhost:5432/mydb
    
    # LLM Settings
    OLLAMA_API_URL=http://localhost:11434/api/generate
    OLLAMA_MODEL=llama3
    
    # Security Configurations
    ALLOW_EXECUTION=true
    MAX_ROWS_RETURNED=100
    ```

3.  Run the backend server:
    ```bash
    uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
    ```

### 4. Frontend Setup
1.  Install the Node packages from the root directory:
    ```bash
    npm install
    ```

2.  Start the local development server:
    ```bash
    npm run dev
    ```

3.  Open [http://localhost:5173](http://localhost:5173) in your web browser.

---

## ⚡ Performance Optimizations

To target **sub-second inference times** during SQL generation on local hardware:
*   **JSON Format Mode**: The backend configures Ollama in `"format": "json"` mode to utilize grammar constraints, eliminating natural language formatting overhead.
*   **Early Termination**: Restricts output predictions (`num_predict: 200`) to enforce concise JSON structures.
*   **System Prompt Compression**: The prompt size is minimized to a compact instruct statement, reducing prompt evaluation time.
