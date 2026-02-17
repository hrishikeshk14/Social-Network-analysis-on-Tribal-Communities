# 🌐 Tribal Social Network Analyzer

A GUI-based Social Network Analysis tool developed to study **behavioral interaction patterns in tribal communities** using graph-based modelling.

This system allows visualization, synthetic generation and structural interpretation of real-world tribal interaction networks using survey-based relational data.

---

## 📌 Project Overview

This project focuses on modelling tribal social interaction structures as networks to study:

- Clan bonding strength
- Leadership influence
- Conflict mediation roles
- Information dissemination ability
- Community resilience
- Social subgroup formation

The system converts survey-based interaction data into a **graph representation** and performs:

✔ Network Construction  
✔ Synthetic Network Generation  
✔ Community Detection  
✔ Centrality Analysis  
✔ Social Interpretation  
✔ Interactive 2D Visualization  
✔ Interactive 3D Visualization  
✔ Node-level Behaviour Analytics  

---

## 🧰 Technologies Used

| Technology | Purpose |
|-----------|--------|
| Python | Core implementation |
| Tkinter | GUI Interface |
| NetworkX | Graph modelling |
| Pandas | Excel Data Processing |
| Matplotlib | 2D Visualization |
| Plotly | Interactive 3D Visualization |
| SciPy Algorithms | Community Detection |

---

## 📊 Input Survey Format

The system accepts an Excel file (`.xlsx`) containing:

| Column Name | Description |
|------------|------------|
| Respondent_ID | Unique Node ID |
| Gender | Gender attribute |
| Role | Social role in community |
| Help_Food | Interaction link |
| Help_Health | Interaction link |
| Help_Conflict | Interaction link |


