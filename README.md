
# UK Train Rides – Data Analysis & Forecasting

A collaborative **DEPI Graduation Project** focused on analyzing UK railway ticket transactions to understand customer purchasing behavior, ticket pricing, route performance, journey reliability, and demand patterns. The project combines data analysis, data preprocessing, SQL, machine learning, forecasting, and interactive Tableau visualization to transform raw railway data into meaningful insights.

<badge color="success">Project Completed</badge>

---

## Table of Contents

1. [Project Name](#1-project-name)
2. [Project Idea](#2-project-idea)
3. [Team Members](#3-team-members)
4. [Work Plan](#4-work-plan)
5. [Roles & Responsibilities](#5-roles--responsibilities)
6. [KPIs](#6-kpis)
7. [Instructor](#7-instructor)
8. [Project Files](#8-project-files)

---

## 1. Project Name

**UK Train Rides – Railway Data Analysis & Demand Forecasting**

## 2. Project Idea

The main objective of this project is to transform UK railway ticket transaction data into actionable insights that support railway operations, commercial planning, and financial analysis.

The project focuses on answering the following business questions:

- How do ticket prices, ticket classes, Railcards, and purchase channels differ?
- Which routes generate the highest recorded ticket-sales value?
- How do journey outcomes, delays, cancellations, and refund requests vary?
- What are the patterns in daily and monthly ticket purchases?
- How can historical transaction data be used to forecast future ticketed-journey demand and sales value?
- How can data visualization help communicate important business insights?

### Dataset Overview

The main dataset, `railway.csv`, contains **31,653 ticket transaction records and 18 columns**.

| Property | Value |
|---|---|
| Ticket Transactions | 31,653 |
| Number of Columns | 18 |
| Purchase Date Range | 8 December 2023 – 30 April 2024 |
| Journey Date Range | 1 January – 30 April 2024 |
| Unique Transaction IDs | 31,653 |
| Duplicate Full Rows | 0 |

The dataset includes purchase information, ticket types, ticket classes, Railcards, payment methods, ticket prices, stations, journey details, journey outcomes, disruption reasons, and refund requests.

### Project Implementation

The project covers the following technical areas:

- **Data Cleaning & Preprocessing:** Handling missing values, duplicates, outliers, inconsistent data, and feature engineering.
- **Exploratory Data Analysis (EDA):** Understanding ticket sales, passenger purchasing patterns, routes, prices, and journey reliability.
- **SQL & Database:** Organizing data and performing analytical queries.
- **Machine Learning & Forecasting:** Developing and evaluating forecasting models for ticketed-journey demand and sales.
- **Data Visualization:** Building interactive Tableau dashboards to communicate analytical findings.
- **Application & Deployment:** Presenting project outputs through the developed application and visualization solutions.

### Selected EDA Findings

| Metric | Result |
|---|---:|
| Recorded Ticket-Sales Value | 741,921 price units |
| Mean Ticket Price | 23.44 price units |
| Median Ticket Price | 11 price units |
| Highest-Sales Route | London Kings Cross – York |
| Highest Route Sales Value | 183,193 price units |
| On-Time Journeys | 86.82% |
| Delayed Journeys | 7.24% |
| Cancelled Journeys | 5.94% |
| Refund Requests (Delayed) | 23.82% |
| Refund Requests (Cancelled) | 30.43% |

**Note:** Ticket-sales value represents the sum of recorded ticket prices before refund adjustments. The source dataset does not specify a currency, so results are expressed in price units.

---

## 3. Team Members

The project was developed collaboratively by six students.

| # | Team Member |
|---|---|
| 1 | George Ayman |
| 2 | Lamis Amer |
| 3 | Mohamed Waly |
| 4 | Nour El Deen |
| 5 | Omar Diab |
| 6 | Sondos Atef |

---

## 4. Work Plan

The project was completed through the following phases:

| Phase | Activities | Status |
|---|---|---|
| Business Understanding | Define project objectives and business questions | Completed |
| Data Collection | Understand and inspect the railway dataset | Completed |
| Data Cleaning & Preprocessing | Handle missing values, duplicates, outliers, and feature engineering | Completed |
| Exploratory Data Analysis | Analyze ticket sales, routes, prices, and journey performance | Completed |
| Database & SQL | Organize data and perform analytical queries | Completed |
| Machine Learning | Develop and evaluate forecasting models | Completed |
| Data Visualization | Design and develop interactive Tableau dashboards | Completed |
| Application Development | Integrate and present project outputs | Completed |
| Final Delivery | Documentation, presentation, and project demonstration | Completed |

### Project Workflow

1. Business Understanding
2. Data Collection and Understanding
3. Data Cleaning and Preprocessing
4. Exploratory Data Analysis
5. Database Design and SQL Analysis
6. Machine Learning and Forecasting
7. Tableau Dashboard Development
8. Application Development
9. Testing, Evaluation, and Final Documentation

### Tools & Technologies

| Technology | Purpose |
|---|---|
| Python | Data analysis and processing |
| Pandas | Data manipulation |
| NumPy | Numerical operations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Jupyter Notebook | Data analysis and experimentation |
| SQL | Database queries and analytical operations |
| PostgreSQL | Database management |
| Scikit-learn | Machine learning and model evaluation |
| Tableau | Interactive dashboards and data visualization |
| Streamlit | Application development |

---

## 5. Roles & Responsibilities

Each team member contributed to a specific area of the project.

| Team Member | Role | Responsibilities |
|---|---|---|
| George Ayman | Data & Preprocessing & ML Developer | Handling duplicates, feature selection, and missing values |
| Lamis Amer | Data & EDA | Statistical analysis, visualizations, EDA report, and ERD |
| Mohamed Waly | Data & EDA | Statistical analysis, visualizations, EDA report, and ERD |
| Nour El Deen | ML Lead | Machine learning, forecasting, and model evaluation |
| Omar Diab | Dashboard Lead | Tableau dashboard, deployment, project review, and final report |
| Sondos Atef | Data & Preprocessing | Outlier and skewness handling, feature engineering, and scaling |

**Team Collaboration:** All team members participated in business understanding, project discussions, and the overall development process.

---

## 6. KPIs (Key Performance Indicators)

The project uses KPIs to evaluate analytical findings, forecasting performance, and overall project completion.

### Business & Analysis KPIs

| KPI | Result |
|---|---:|
| Recorded Ticket-Sales Value | 741,921 price units |
| Mean Ticket Price | 23.44 price units |
| Median Ticket Price | 11 price units |
| On-Time Journey Percentage | 86.82% |
| Delayed Journey Percentage | 7.24% |
| Cancelled Journey Percentage | 5.94% |
| Refund Request Rate (Delayed) | 23.82% |
| Refund Request Rate (Cancelled) | 30.43% |
| Top Route by Sales Value | London Kings Cross – York |
| Top Route Sales Value | 183,193 price units |

### Forecasting KPIs

- Forecasted ticketed-journey demand.
- Forecasted daily ticket-sales value.
- Forecasted demand by ticket class.
- Model evaluation using MAE and RMSE.
- Comparison of forecasting models against baseline approaches.

### Project Delivery KPIs

- Completion of all project phases.
- Successful data cleaning and preprocessing.
- Completion of exploratory data analysis.
- Database and SQL implementation.
- Development and evaluation of forecasting models.
- Completion of interactive Tableau dashboards.
- Completion of the application and project documentation.
- Successful final project demonstration.

---

## 7. Instructor

**Islam Atef**

---

## 8. Project Files

All project deliverables, including datasets, documentation, notebooks, analysis files, and phase outputs, are available through the following resources.

### Project Resources

- **GitHub Repository:** [UK Train Rides](https://github.com/omardiab9951/UK-Train-Rides)
- **Google Drive – Complete Project Files:** [UK Train Rides Project Drive](https://drive.google.com/drive/folders/16Se_FEQ1GIvIaQPHEHbhDzrtH3sJj-8S?usp=sharing)

### Main Project Components

| Component | Description |
|---|---|
| Dataset | Original railway transaction data and data dictionary |
| EDA Phase | Exploratory data analysis notebooks and visualizations |
| Preprocessing Phase | Data cleaning, transformation, and feature engineering |
| Database Phase | Database design, ERD, and SQL queries |
| Forecasting Phase | Machine learning models, evaluation, and forecasting outputs |
| Dashboard Phase | Tableau dashboards and visualizations |
| Application | Streamlit application |
| Reports | Project documentation, findings, and final deliverables |

### Getting Started

#### 1. Clone the Repository

```bash
git clone https://github.com/omardiab9951/UK-Train-Rides.git

cd UK-Train-Rides
```

#### 2. Create a Python Environment

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
```

Activate the environment on macOS/Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

#### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

#### 4. Access Project Files

Explore the project notebooks, datasets, source code, dashboards, and reports through the repository and Google Drive links above.

---

## Attribution & Licensing

This repository is maintained by the **UK Train Rides DEPI Graduation Project Team**.

The dataset source and applicable redistribution permissions should be acknowledged before redistributing the original data.

No open-source code license or dataset redistribution permission is assumed unless explicitly provided.

---

## Project Completion

This project represents the collaborative work of six students throughout the DEPI graduation journey, combining data analysis, data engineering, machine learning, forecasting, and data visualization.

**UK Train Rides – Turning Railway Data into Meaningful Insights.**
