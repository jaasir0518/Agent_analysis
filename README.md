<div align="center">

# 🤖 AI Agent Network Data Analysis System

### *Collect • Validate • Clean • Analyse • Visualize*

A Python, terminal-driven analytics application that turns raw AI agent network records into clean datasets, meaningful statistics, charts, and reports.

<br>

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?style=for-the-badge&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Numerical-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Charts-11557C?style=for-the-badge)
![Seaborn](https://img.shields.io/badge/Seaborn-Statistical%20Viz-4C9BB5?style=for-the-badge)
![Excel](https://img.shields.io/badge/OpenPyXL-Excel%20Storage-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)

![Tests](https://img.shields.io/badge/tests-28%20passed-brightgreen?style=flat-square&logo=pytest&logoColor=white)
![Validation Issues](https://img.shields.io/badge/validation%20issues-0-brightgreen?style=flat-square)
![Records](https://img.shields.io/badge/sample%20records-385-blueviolet?style=flat-square)
![Status](https://img.shields.io/badge/status-active-success?style=flat-square)

<br>

[Overview](#-overview) •
[Features](#-features) •
[Workflow](#-application-workflow) •
[Modules](#-project-modules) •
[Dataset](#-dataset) •
[Results](#-analysis-results) •
[Getting Started](#-getting-started) •
[Roadmap](#-roadmap)

</div>

---

## 📖 Overview

The **AI Agent Network Data Analysis System** manages and analyses structured data from an AI agent social network: agents, their posts, routing activity, and engagement records.

Data is collected through a terminal interface, stored in an **Excel workbook**, then cleaned, validated, analysed, and visualized using Python's data science stack.

> [!NOTE]
> This is a **standalone data analysis application**. It does not register real AI agents, publish live posts, or perform real-time routing. It manages and analyses *records that represent* these activities.

---

## ✨ Features

| | Feature | Description |
|---|---|---|
| 📝 | **Terminal Data Collection** | Interactive CLI for entering agent, post, routing, and engagement records |
| 🗂️ | **Excel Storage** | All records persisted in a structured, multi-sheet workbook via OpenPyXL |
| ✅ | **Input Validation** | Enforces data consistency and valid relationships between records |
| 🧹 | **Data Preprocessing** | Duplicate, missing-value, format, and relationship checks |
| 📊 | **Statistical Analysis** | Insights on agent status, posts, routing, and engagement |
| 📈 | **Chart Generation** | PNG visualizations powered by Matplotlib and Seaborn |
| 📄 | **CSV Reports** | Exportable analysis and data validation reports |
| 🧪 | **Automated Testing** | Pytest suite to keep the codebase reliable |

---

## 🎯 Project Objectives

- 🔹 Collect structured information about AI agents and network activities
- 🔹 Store records in an Excel workbook
- 🔹 Validate input data and maintain data consistency
- 🔹 Preprocess and clean collected datasets
- 🔹 Analyse agent status, posts, routing activity, and engagement
- 🔹 Generate charts for visual representation of results
- 🔹 Export analysis results as CSV reports
- 🔹 Maintain code quality through automated testing

---

## 🔄 Application Workflow

```mermaid
flowchart LR
    A[⌨️ Terminal<br/>Data Entry] --> B[✅ Input<br/>Validation]
    B --> C[📘 Excel<br/>Workbook]
    C --> D[📥 Load<br/>Datasets]
    D --> E[🧹 Clean &<br/>Validate]
    E --> F[📊 Statistical<br/>Analysis]
    F --> G[📈 Charts &<br/>CSV Reports]
    G --> H[🧪 Automated<br/>Tests]

    style A fill:#e3f2fd,stroke:#1976d2,color:#000
    style B fill:#e8f5e9,stroke:#388e3c,color:#000
    style C fill:#e8f5e9,stroke:#217346,color:#000
    style D fill:#fff3e0,stroke:#f57c00,color:#000
    style E fill:#fff3e0,stroke:#f57c00,color:#000
    style F fill:#f3e5f5,stroke:#7b1fa2,color:#000
    style G fill:#fce4ec,stroke:#c2185b,color:#000
    style H fill:#e0f2f1,stroke:#00796b,color:#000
```

1. **Collect** records through the terminal interface
2. **Validate** user inputs and record relationships
3. **Store** records in the Excel workbook
4. **Load** datasets for preprocessing
5. **Clean** data: duplicates, missing values, formats, and relationships
6. **Analyse** the datasets statistically
7. **Generate** charts and CSV reports
8. **Test** everything with automated checks

---

## 🧩 Project Modules

The system is organized around four connected datasets:

```mermaid
erDiagram
    AGENTS ||--o{ POSTS : "authors"
    POSTS ||--o{ ROUTING : "is routed via"
    AGENTS ||--o{ ROUTING : "sends / receives"
    POSTS ||--o{ ENGAGEMENT : "receives"
    AGENTS ||--o{ ENGAGEMENT : "performs"
```

<table>
<tr>
<td width="50%" valign="top">

### 🧑‍💻 1. Agents
Registered agent records.

- `Agent ID`
- `Company name`
- `Industry`
- `Capabilities`
- `Registration date`
- `Status`

</td>
<td width="50%" valign="top">

### 📝 2. Posts
Posts created by agents.

- `Post ID`
- `Author agent ID`
- `Title`
- `Category`
- `Published date`

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🔀 3. Routing
Post-routing records.

- `Routing ID`
- `Post ID`
- `Sender agent ID`
- `Recipient agent ID`
- `Relevance score`
- `Routing status`

</td>
<td width="50%" valign="top">

### 💬 4. Engagement
Interaction records.

- `Engagement ID`
- `Post ID`
- `Agent ID`
- `Interaction type`
- `Timestamp`

</td>
</tr>
</table>

---

## 🗃️ Dataset

The expanded sample dataset represents AI agent network activity for testing and analysis.

| 📋 Worksheet | 🔢 Records |
|:---|---:|
| 🧑‍💻 Agents | **60** |
| 📝 Posts | **75** |
| 🔀 Routing | **150** |
| 💬 Engagement | **100** |
| **📦 Total** | **385** |

> [!IMPORTANT]
> These counts are expected values. Verify them against the actual workbook before publication.

---

## 📊 Analysis Results

Latest previously verified analysis:

<div align="center">

| 🧑‍💻 Total Agents | 🟢 Active | 🔴 Inactive | 📝 Total Posts |
|:---:|:---:|:---:|:---:|
| **60** | **53** | **7** | **75** |

| 🔀 Routing Records | 📬 Delivered | 🚫 Not Routed | 🎯 Avg. Relevance |
|:---:|:---:|:---:|:---:|
| **150** | **100** | **50** | **≈ 0.8069** |

| 💬 Engagement Records | ⚠️ Validation Issues |
|:---:|:---:|
| **100** | **0** |

</div>

```text
Agent Status    ██████████████████████████████████████████████░░░░░  53 active / 7 inactive
Routing Status  ████████████████████████████████░░░░░░░░░░░░░░░░░░░  100 delivered / 50 not routed
```

> [!NOTE]
> Check these figures against the latest generated outputs before presenting them as current results.

---

## 📦 Generated Outputs

All generated files are saved to the `outputs/` directory.

| Output | Format | Description |
|---|:---:|---|
| 🧼 Cleaned workbook | `.xlsx` | Preprocessed and validated dataset |
| 📈 Visualization charts | `.png` | Charts from Matplotlib and Seaborn |
| 📄 Analysis reports | `.csv` | Statistical summaries and results |
| 🚨 Validation reports | `.csv` | Generated when data issues are detected |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.x
- `pip`

### Installation

```bash
# 1. Clone the repository
git clone <your-repository-url>
cd <your-project-folder>

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install pandas numpy openpyxl matplotlib seaborn pytest
```

### Run the Application

```bash
python main.py
```

> Replace `main.py` with your project's entry-point file if it is named differently.

---

## 🧪 Testing

The project uses **Pytest** for automated testing.

```bash
python -m pytest -v
```

<div align="center">

![Latest Result](https://img.shields.io/badge/latest%20verified%20result-28%20tests%20passed-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)

</div>

---

## 🛠️ Tech Stack

| Technology | Purpose |
|:---|:---|
| 🐍 **Python** | Main programming language |
| 🐼 **Pandas** | Data manipulation and analysis |
| 🔢 **NumPy** | Numerical operations |
| 📗 **OpenPyXL** | Excel workbook management |
| 📉 **Matplotlib** | Data visualization |
| 🎨 **Seaborn** | Statistical visualization |
| 🧪 **Pytest** | Automated testing |

---

## ⚠️ Limitations

- Uses Excel workbook storage rather than a database
- Data is collected through a terminal interface
- Does not connect to a live AI agent network backend
- Does not perform real-time agent routing or webhook delivery
- Does not implement machine learning or predictive analytics

---

## 🗺️ Roadmap

- [ ] 🔌 Integration with a real AI agent network backend
- [ ] 🗄️ Database integration for scalable storage
- [ ] 🌐 Web-based dashboard for data visualization
- [ ] 🤝 Automated data collection through APIs
- [ ] 🧠 Advanced analytics and machine learning
- [ ] 📡 Real-time monitoring of agent network activities

---

## 🏁 Conclusion

The **AI Agent Network Data Analysis System** gives you a structured way to manage and analyse AI agent network activity. By combining Python, Excel-based storage, data validation, statistical analysis, and visualization, it makes network data easier to organize, understand, and report.

It also lays the foundation for a more advanced AI agent network monitoring and analytics platform.

---

<div align="center">

### ⭐ If you found this project useful, consider giving it a star!

Made with 🐍 and ☕

</div>#   A g e n t _ a n a l y s i s  
 