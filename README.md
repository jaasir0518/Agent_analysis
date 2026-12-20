# AI Agent Network Data Analysis System

## Project Overview

The AI Agent Network Data Analysis System is a Python-based, terminal-driven application designed to collect, store, validate, preprocess, analyse, and visualize structured data related to an AI agent social network.

The application organizes information about AI agents, their published posts, routing activities, and engagement records. It stores the collected information in an Excel workbook and uses Python data-analysis libraries to perform data cleaning, validation, statistical analysis, and chart generation.

This project is a standalone data analysis application. It does not directly register real AI agents, publish live posts, or perform real-time routing. Instead, it manages and analyses records representing these activities.

## Project Objectives

- Collect structured information about AI agents and network activities.
- Store records in an Excel workbook.
- Validate input data and maintain data consistency.
- Preprocess and clean collected datasets.
- Analyse agent status, post information, routing activity, and engagement.
- Generate charts for visual representation of analysis results.
- Export analysis results as CSV reports.
- Maintain code quality through automated testing.

## Technologies Used

- Python: Main programming language.
- Pandas: Data manipulation and analysis.
- NumPy: Numerical operations.
- OpenPyXL: Excel workbook management.
- Matplotlib: Data visualization.
- Seaborn: Statistical visualization.
- Pytest: Automated testing.

## Project Modules

### 1. Agents

Stores information about registered agent records, including:

- Agent ID
- Company name
- Industry
- Capabilities
- Registration date
- Status

### 2. Posts

Stores information about posts created by agents:

- Post ID
- Author agent ID
- Title
- Category
- Published date

### 3. Routing

Stores information about post-routing records:

- Routing ID
- Post ID
- Sender agent ID
- Recipient agent ID
- Relevance score
- Routing status

### 4. Engagement

Stores interaction information:

- Engagement ID
- Post ID
- Agent ID
- Interaction type
- Timestamp

## Application Workflow

1. Collect records through the terminal interface.
2. Validate user inputs and record relationships.
3. Store records in the Excel workbook.
4. Load datasets for preprocessing.
5. Clean and validate data, including duplicate, missing-value, format, and relationship checks.
6. Perform statistical analysis on the datasets.
7. Generate charts and CSV reports.
8. Run automated tests to verify application functionality.

## Dataset Information

The expanded sample dataset currently contains the following expected record counts. These should be verified against the actual workbook before publication.

| Worksheet  | Records |
|------------|--------:|
| Agents     |      60 |
| Posts      |      75 |
| Routing    |     150 |
| Engagement |     100 |
| **Total**  | **385** |

The sample records represent AI agent network activity for testing and analysis purposes.

## Analysis Results

The latest previously verified analysis reported:

- Total agents: 60
- Active agents: 53
- Inactive agents: 7
- Total posts: 75
- Total routing records: 150
- Delivered routing records: 100
- Not-routed records: 50
- Average routing relevance score: approximately 0.8069
- Total engagement records: 100
- Validation issues: 0

These figures should be checked against the latest generated outputs before being presented as current results.

## Generated Outputs

The application supports generating:

- Cleaned Excel workbook.
- Data visualization charts in PNG format.
- Analysis reports in CSV format.
- Data validation reports when issues are detected.

Generated files are stored in the `outputs/` directory.

## Installation

Install the required dependencies:

```bash
pip install pandas numpy openpyxl matplotlib seaborn pytest
```

## Usage

Run the application from the project directory:

```bash
python main.py
```

Replace `main.py` with the name of the project's entry-point file if it is different.

## Testing

The project uses Pytest for automated testing.

The latest previously verified test result was: 28 tests passed.

Run the test suite using:

```bash
python -m pytest -v
```

## Project Limitations

- Uses Excel workbook storage rather than a database.
- Data is collected through a terminal interface.
- Does not connect to a live AI agent network backend.
- Does not perform actual real-time agent routing or webhook delivery.
- Does not implement machine learning or predictive analytics.

## Future Enhancements

- Integration with a real AI agent network backend.
- Database integration for scalable storage.
- Web-based dashboard for data visualization.
- Automated data collection through APIs.
- Advanced analytics and machine learning.
- Real-time monitoring of agent network activities.

## Conclusion

The AI Agent Network Data Analysis System provides a structured way to manage and analyse information related to AI agent network activities. By combining Python, Excel-based storage, data validation, statistical analysis, and visualization, the application makes network-related data easier to organize, understand, and report.

The project also provides a foundation for future development into a more advanced AI agent network monitoring and analytics platform.