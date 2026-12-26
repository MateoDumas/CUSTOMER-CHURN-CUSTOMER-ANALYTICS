# Customer Churn & Customer Analytics

Professional Data Analytics project demonstrating end-to-end customer churn analysis for a digital services company. Built to showcase Data Analyst capabilities through a complete business case study.

![Customer churn dashboard with KPIs and churn by subscription, age, satisfaction and segment](docs/dashboard.png)

---

## Business Problem

A digital services company is experiencing customer churn and needs to understand:

- What is the churn rate and how does it compare across segments?
- What characteristics differentiate churned from active customers?
- Which customers are at risk of leaving?
- What variables are most strongly associated with churn?
- Which segments generate the most revenue?
- What concrete actions can the company take to reduce churn?

---

## Project Structure

```
Customer Churn & Customer Analytics/
├── data/
│   ├── raw/                        # Raw datasets with quality issues
│   │   ├── customers.csv
│   │   ├── subscriptions.csv
│   │   ├── transactions.csv
│   │   └── support_tickets.csv
│   └── processed/                  # Clean, integrated datasets
│       ├── master_dataset.csv
│       └── master_dataset_segmented.csv
├── notebooks/                      # Jupyter analysis notebooks
│   ├── 01_data_quality.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_eda.ipynb
│   ├── 04_correlation_analysis.ipynb
│   ├── 05_customer_segmentation.ipynb
│   ├── 06_churn_analysis.ipynb
│   └── 07_business_recommendations.ipynb
├── src/                            # Python analysis modules
│   ├── __init__.py
│   ├── data_quality.py
│   ├── data_cleaning.py
│   ├── metrics.py
│   ├── segmentation.py
│   └── visualization.py
├── dashboard/
│   └── churn_dashboard.py          # Interactive Plotly dashboard
├── reports/                        # Generated charts and dashboard
├── data_generator.py               # Dataset generation script
├── run_analysis.py                 # Complete pipeline runner
├── requirements.txt
└── README.md
```

---

## Tech Stack

- **Python** - Core programming language
- **Pandas** - Data manipulation and analysis
- **NumPy** - Numerical computing
- **Matplotlib** - Static visualizations
- **Seaborn** - Statistical visualizations
- **Plotly** - Interactive dashboard
- **Jupyter** - Analysis notebooks

---

## Setup & Installation

### Prerequisites

- Python 3.9 or higher
- pip

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Complete Pipeline

```bash
python run_analysis.py
```

This will:
1. Generate realistic datasets with data quality issues
2. Run data quality analysis
3. Clean and integrate datasets
4. Calculate business metrics
5. Perform customer segmentation
6. Generate all visualizations
7. Create the Plotly dashboard

### Run Individual Notebooks

```bash
jupyter notebook notebooks/
```

---

## Datasets

### customers.csv (2,500+ records)
| Column | Description |
|--------|------------|
| customer_id | Unique customer identifier |
| age | Customer age |
| gender | Customer gender (standardized) |
| location | Customer location |
| signup_date | Account creation date |
| last_purchase_date | Most recent purchase date |
| purchase_frequency | Number of purchases |
| total_spend | Total amount spent |
| support_tickets | Number of support tickets |
| satisfaction_score | Satisfaction rating (1-10) |
| churn | Churn status (0=Active, 1=Churned) |

### subscriptions.csv
| Column | Description |
|--------|------------|
| subscription_id | Unique subscription identifier |
| customer_id | Foreign key to customers |
| subscription_type | Basic/Standard/Premium/Enterprise |
| monthly_fee | Monthly subscription cost |
| status | Active/Cancelled/Expired/Paused |
| contract_length | Monthly/Quarterly/Annual |

### transactions.csv (15,000 records)
| Column | Description |
|--------|------------|
| transaction_id | Unique transaction identifier |
| customer_id | Foreign key to customers |
| amount | Transaction amount |
| transaction_date | Date of transaction |
| product_category | Product category |
| payment_method | Payment method used |

### support_tickets.csv (8,000 records)
| Column | Description |
|--------|------------|
| ticket_id | Unique ticket identifier |
| customer_id | Foreign key to customers |
| ticket_date | Date ticket was created |
| category | Ticket category |
| priority | Low/Medium/High/Critical |
| status | Open/In Progress/Resolved/Closed |
| resolution_time_hours | Time to resolve |

---

## Data Quality Issues Included

The raw datasets intentionally contain real-world data quality problems:

- **Missing values** - Null/NaN in multiple columns
- **Duplicate rows** - Exact duplicate records
- **Invalid values** - Impossible ages, negative amounts
- **Inconsistent strings** - Mixed case gender/priority/status values
- **Date format inconsistencies** - Mixed date formats (YYYY-MM-DD vs DD/MM/YYYY)
- **Whitespace issues** - Leading/trailing spaces in strings

---

## Analysis Pipeline

### 1. Data Quality Analysis
- Missing values detection and quantification
- Duplicate detection
- Data type validation
- Inconsistent value detection
- Visual quality summary

### 2. Data Cleaning
- Duplicate removal
- Missing value imputation (median/mode strategies)
- Standardization of categorical values
- Date format normalization
- Invalid value correction

### 3. Data Integration
- Four raw datasets merged into a single master dataset
- Aggregated transaction metrics per customer
- Aggregated support ticket metrics per customer
- Feature engineering (tenure, recency, resolution rate)

### 4. Exploratory Data Analysis
- Descriptive statistics with skewness and kurtosis
- Churn distribution analysis
- Churn by demographics (age, gender, location)
- Churn by subscription type
- Churn by spending patterns
- Churn by tenure
- Churn by support tickets
- Churn by satisfaction score
- Churn by purchase frequency

### 5. Correlation Analysis
- Pearson correlation matrix
- Variable-to-churn correlation ranking
- Pairwise relationship visualizations
- Correlation vs causation discussion

### 6. Customer Segmentation
| Segment | Criteria |
|---------|----------|
| **VIP** | Top 20% spend, top 30% frequency, satisfaction >= 7 |
| **Loyal** | Above median spend, above median tenure, satisfaction >= 6 |
| **Regular** | Does not meet other segment criteria |
| **At Risk** | Low satisfaction OR high tickets OR low frequency |
| **Churned** | churn == 1 |

### 7. Business Metrics

| Metric | Description |
|--------|------------|
| Churn Rate | Percentage of customers who churned |
| Retention Rate | Percentage of customers retained |
| Avg Revenue Per Customer | Mean monthly fee |
| Avg Total Spend | Mean lifetime spending |
| Avg Purchase Frequency | Mean number of purchases |
| Avg Satisfaction Score | Mean satisfaction rating |
| Avg Tenure | Mean customer tenure in months |
| Support Ticket Rate | % of customers with support tickets |

### 8. Interactive Dashboard
- KPI indicators (total customers, churn rate, retention rate, avg value)
- Churn by subscription type
- Churn by age group
- Churn by satisfaction score
- Churn by tenure
- Customer segment distribution
- View selector for switching between visualizations

---

## Business Recommendations

These are proposals to test. Since the relationships with churn are weak, their impact should be validated with experiments:

1. **Proactive At-Risk Retention** - Target customers showing early warning signs with dedicated outreach, starting with those scoring 5 or less in satisfaction
2. **Support Quality Improvement** - Address root causes of high ticket volumes
3. **Low-Frequency Engagement** - Re-engage disengaged customers before they leave
4. **Enhanced Onboarding** - Guided onboarding for new customers
5. **VIP & Loyalty Programs** - Protect high-value revenue streams with exclusive benefits

---

## Key Findings

- **Churn Rate:** 24.8% of customers have churned (619 of 2,501)
- **No single variable explains churn** - All correlations with churn are weak (|r| < 0.07)
- **Satisfaction has the largest correlation, but it is weak** (r = -0.07) - Average score is 7.02 for churned customers and 7.27 for active ones. Churn is 33.5% among customers scoring 5 or less, against 23.7% for the rest
- **Support tickets show a slight positive relationship** (r = 0.05) - 2.11 tickets on average for churned customers, 1.96 for active ones
- **Tenure and purchase frequency show no clear relationship** - Their correlations (-0.02 and -0.04) are not statistically significant at the 5% level
- **VIP and Loyal customers are 19% of the base and 34% of total spend**

---

## How to Use

### For Portfolio Review
1. Open `run_analysis.py` to see the complete pipeline
2. Review notebooks in order (01-07) for detailed analysis
3. Open `reports/dashboard_interactive.html` for the interactive dashboard
4. Review `reports/` for all generated visualizations

### For Further Development
- The project intentionally excludes Machine Learning to focus on Data Analytics
- All analysis is reproducible via `run_analysis.py`
- Datasets can be regenerated with different parameters in `data_generator.py`

---

## Author

Built as a portfolio project demonstrating Data Analytics capabilities.

---

## License

This project is for educational and portfolio purposes.
