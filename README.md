
# Cloud CostWise ☁️

Cloud CostWise is an interactive Cloud Infrastructure Cost Estimator developed for the CodeNova Cloud Computing Internship.

## Features

- Monthly cloud infrastructure cost estimation.
- Compute, storage, database and network cost calculations.
- Free-tier allowance deductions.
- On-demand vs. reserved instance comparison.
- Serverless cost estimation.
- Interactive budget monitoring and alerts.
- Cost optimization recommendations.
- Downloadable CSV cost reports.

## Technology Stack

- Python
- Streamlit
- Pandas
- JSON

## Project Structure

```text
Task_4_Cloud_CostWise/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   └── pricing_config.json
│
├── reports/
│
└── screenshots/
```

## Installation

1. Clone this repository.
2. Install dependencies:

   pip install -r requirements.txt

3. Run the application:

   streamlit run app.py

## Pricing Assumptions

The included JSON pricing dataset uses illustrative rates and free-tier allowances for educational demonstrations.

These values are configurable and should not be interpreted as official live cloud provider quotations.

The estimator deducts configured free allowances before calculating billable costs.

## Cost Calculation

- Compute = Billable hours × Hourly rate
- Storage = Billable GB × Storage rate
- Database = Billable instances × Monthly instance rate
- Egress = Billable GB × Egress rate

Reserved compute pricing applies the configured discount to compute costs.

## Limitations

- Estimates use simplified pricing assumptions.
- Actual cloud provider bills may differ.
- Taxes, regional differences and additional services are not included.

## Internship

Developed as part of the CodeNova Cloud Computing Internship – Batch 02.

## Author
**Ambika G.S**