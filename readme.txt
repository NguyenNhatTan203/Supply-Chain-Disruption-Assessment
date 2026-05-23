# 📦 Supply Chain Disruption Assessment

## 📌 Project Overview
This project is an advanced risk assessment model designed to simulate and analyze bottlenecks and disruptions within a supply chain. By leveraging a Graph Database (Neo4j), the system calculates the cascading probabilities of disruption events (e.g., natural disasters, labor strikes) and maps their multi-tiered impacts on supply chain operations. 

Based on the severity of the initial event, the application provides automated contingency solutions (mitigation strategies) ranked by probability, helping decision-makers respond effectively to supply chain vulnerabilities.

## 🚀 Key Features
* **Graph-Based Impact Analysis:** Uses Neo4j and Cypher queries to traverse complex, multi-tiered supply chain relationships and calculate conditional probabilities of disruptions.
* **Dynamic Risk Simulation:** Allows users to select an initial disruption event and its severity level (Low, Medium, High) to simulate potential downstream impacts (e.g., supplier capacity drop, lead time increase).
* **Contingency Solution Recommendation:** Automatically retrieves and ranks mitigation strategies (e.g., alternative suppliers, advanced purchasing) to address the specific bottlenecks identified.
* **Interactive Web Interface:** A user-friendly web application built with Streamlit for seamless interaction and visualization of analysis results.

## 🛠️ Tech Stack
* **Language:** Python
* **Frontend/UI:** Streamlit
* **Database:** Neo4j (Graph Database)
* **Query Language:** Cypher
* **Workflow & AI:** n8n, AI Agents (Gemini)

## 📂 Project Structure
```text
📦 Supply Chain Disruption Assessment
 ┣ 📂 Graph                 # Contains Neo4j graph data and guides
 ┃ ┣ 📜 neo4j_guide.txt     # Guide for basic Cypher queries and DB setup
 ┃ ┣ 📜 nodes.csv           # Supply chain nodes (events, disruptions, mitigations)
 ┃ ┗ 📜 relationships.csv   # Relationships and probability weights between nodes
 ┣ 📜 disruption_analysis.py # Main Streamlit application script
 ┣ 📜 utilities.py           # Core logic for Cypher execution and probability propagation
 ┗ 📜 readme.txt             # Quick start local setup instructions
⚙️ Installation & Setup
To run this application locally, follow these steps:

1. Neo4j Database Setup:

Install Neo4j Desktop.

Create a new project/database (e.g., SC_DBMS) and set the password to 123456789 (or update the credentials in disruption_analysis.py).

Start the database and open the Neo4j Browser.

Import the graph data using the provided nodes.csv and relationships.csv files from the Graph folder.

2. Application Setup:

Ensure you have Python 3.8+ installed.

Install the required dependencies:

Bash
pip install streamlit neo4j
3. Run the Application:

Navigate to the project's root directory in your terminal.

Execute the Streamlit run command:

Bash
streamlit run disruption_analysis.py
The application will open in your default web browser. Select an event and severity, then click to view the impact analysis and contingency solutions.

👤 Author
Nguyễn Nhật Tân

GitHub: @NguyenNhatTan203
