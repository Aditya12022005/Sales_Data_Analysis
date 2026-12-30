# MarginFlow — Order-to-Cash & Discount Control Analytics

**Live Dashboard:** [https://sales-data-analysis-prediction.streamlit.app](https://sales-data-analysis-prediction.streamlit.app)  
**GitHub Repository:** [https://github.com/Aditya12022005/Sales_Data_Analysis](https://github.com/Aditya12022005/Sales_Data_Analysis)

**MarginFlow** is an interactive sales analytics web application built with **Python**, **Streamlit**, **Plotly**, **Statsmodels**, and **Scikit-Learn**. Designed with a clean, light **SAP Fiori Horizon / SAP Analytics Cloud** inspired interface, it helps managers monitor sales performance, spot profit loss caused by excessive discounting, segment customers, forecast future sales, and test pricing decisions before invoicing.

> **Dataset Note:** This project uses the public historical **Superstore** US sales dataset (`2014–2017`, `9,994` order lines, `5,009` unique orders, `793` customers, `49` US states, `1,862` products) to demonstrate real-world ERP sales analytics and business controls.

---

## Why This Project Exists (In Simple Words)

Many sales teams give high discounts to close orders quickly — without seeing the real impact on profit. **MarginFlow** solves that in four simple steps:

1. **Track Performance:** See total revenue, profit, margin, shipping time, and year-over-year trends at a glance.
2. **Find the Problem:** Highlight the exact states, product categories, and discount tiers losing money.
3. **Prevent Losses:** Simulate a **Discount Approval Rule** (like an **SAP Business One Approval Procedure**) to see how much profit is protected if discounts above a limit (for example, `20%`) require manager approval.
4. **Plan Ahead:** Identify high-value vs. at-risk customers, forecast the next 12 months of sales, and estimate order revenue with machine learning.

---

## Key Numbers & Insights (FY2014–FY2017)

| Metric | Result | What It Means |
|---|---|---|
| **Net Revenue** | `$2,297,201` | Total sales across `5,009` unique orders (`9,994` order lines) |
| **Gross Profit & Margin** | `$286,397` (`12.5%`) | `1,871` order lines (`18.7%`) lose money |
| **Average Fulfillment Time** | `4.0 days` | Average time from order date to ship date |
| **0% Discount Orders** | `34.0%` avg margin | Healthy profitability when sold at full price |
| **Over 20% Discount Orders** | `-37.3%` weighted margin | Heavy discounts wipe out profit and cause losses |
| **Pareto 80/20 Rule** | `9 of 17` sub-categories | Roughly half of sub-categories generate ~80% of sales |
| **Top 3 Profitable States** | CA (`$76.4K`), NY (`$74.0K`), WA (`$33.4K`) | High-margin core territories (`16.7%` – `24.1%`) |
| **Lowest 3 Profit States** | TX (`-$25.7K`), OH (`-$17.0K`), PA (`-$15.6K`) | High losses driven by high avg. discounts (`32.5%` – `37.0%`) |
| **20% Discount Approval Cap** | `1,020` orders flagged (`1,393` lines) | Flagged lines currently lose `-$135.4K`; capping at 20% protects up to `+$219.2K` (`$286.4K` → `$505.6K`)* |

*\*Assumes constant unit cost and unchanged order volume after capping discounts. See **Assumptions** below.*

---

## Dashboard Pages (5 Views)

Every page updates automatically using the **Global Filters** in the left sidebar (**Fiscal Year**, **Sales Region**, **Customer Segment**, **Product Category**) plus a one-click **Reset All Filters** button.

### 1. Executive Overview
- **KPI Cards with YoY Deltas:** Net Revenue, Gross Profit, Profit Margin, Sales Orders, and Avg. Fulfillment Days.
- **Executive Summary Strip:** Automatically summarizes the top region, top category share, and unprofitable line count.
- **Visuals:** Monthly Revenue & Profit Trend, Revenue Mix by Category (donut chart), Regional Revenue & Profitability, and Customer Segment Breakdown.
- **US Territory Performance Map:** Interactive map of all 49 states with a **Profit ($)** / **Revenue ($)** switch, plus Top 3 and Lowest Profit state tables.
- **Export:** Download the currently filtered orders as CSV.

### 2. Margin & Discount Audit
- **Pareto 80/20 Chart:** Ranked sub-category sales with a cumulative percentage curve and 80% cutoff line.
- **Discount Impact Charts:** Average profit margin by discount bucket (green/amber/red) and net profit spread by category.
- **Discount Approval Rule Simulator:** Drag a slider (`0%`–`50%`, default **`20%`**) to flag orders exceeding the cap, view **Flagged Orders**, **Current Loss**, **Est. Profit Protected**, **Projected Total Profit**, a Current vs. Capped bar chart, and the **Top 10 Loss-Making Products (SKUs)** with CSV export.
- **Profitability Tables:** Top 5 most profitable and Bottom 5 least profitable sub-categories.

### 3. Customer Intelligence
- **RFM Segmentation:** Groups customers (`1–5` quantile scores for Recency, Frequency, Monetary) into *Champions*, *Loyal Customers*, *Promising / Potential*, *Recent Customers*, *Needs Attention*, *At Risk*, and *Lost Customers*.
- **Visuals:** Segment count bar chart, Recency vs. Frequency bubble chart (sized by total spend), and a monthly **Cohort Retention Heatmap**.
- **Account Explorer:** Filter by segment, search by customer name, and export the table as CSV.

### 4. Demand Planning
- **12-Month Sales Forecast:** Projects future monthly sales using additive **Holt-Winters Exponential Smoothing** with a `±15%` planning band and KPI summary cards.
- **Time-Series Decomposition:** Splits historical sales into **Observed**, **Trend**, **Seasonal**, and **Residual** components.
- **Forecast Table:** Download the 12-month forecast schedule as CSV.

### 5. Revenue Simulator *(Learning Demo)*
- **Pipeline Demo:** Demonstrates an end-to-end Scikit-Learn `ColumnTransformer` + `RandomForestRegressor` workflow inside Streamlit. *(Note: `Unit Price` is derived as `Sales / Quantity`, which introduces target leakage — therefore the ML score is intentionally omitted from headline KPIs and this tab should be read as an interactive learning demo rather than a production pricing model.)*
- **Order Revenue Estimator:** Enter order details (category, sub-category, region, quantity, unit price, discount, ship mode, segment) to preview model output alongside the gross list-price reference (`Qty × Unit Price`).
- **Discount Policy Simulator:** Shift global discounts (`-20 pp` to `+20 pp`) to view baseline vs. simulated revenue impact.
- **Feature Attribution:** Bar chart showing the top 12 inputs driving the demo model's outputs.

---

## How This Maps to SAP Business One

This project was designed with **SAP Business One (Sales – A/R & Analytics)** business concepts in mind:

| MarginFlow Feature | SAP Business One Equivalent | Simple Business Purpose |
|---|---|---|
| Sales Order Lines (`Superstore.xls`) | `ORDR` / `RDR1` (Sales Orders), `OINV` (A/R Invoices) | Order-to-Cash revenue and billing tracking |
| Customer Master & RFM Table | `OCRD` (Business Partners) | Identify loyal buyers and at-risk accounts |
| Product / Flagged SKU Tables | `OITM` (Item Master Data) | Track which exact items lose margin |
| Discount Approval Rule Simulator | **Approval Templates & Discount Groups** | Hold quotes over a discount limit for manager approval |
| Executive Overview & Map | **Pervasive / Executive Analytics** | Give management instant territory visibility |
| 12-Month Demand Forecast | **MRP / Sales Forecast** | Support inventory and target planning |

---

## Project Structure

```text
Sales_Data_Analysis/ (MarginFlow)
├── .streamlit/
│   └── config.toml             # Light enterprise Horizon theme settings
├── .gitignore                  # Excludes .venv and Python cache files
├── app.py                      # Main 5-page Streamlit application
├── model_pipeline.pkl          # Saved Scikit-Learn pipeline (scikit-learn 1.8.0)
├── Superstore.xls              # Dataset (CSV text, latin-1 encoding)
├── requirements.txt            # Python dependencies (pinned scikit-learn==1.8.0)
├── Sales_Data_Analysis.ipynb   # Exploratory analysis notebook
├── README.md                   # Documentation
└── src/
    ├── __init__.py
    ├── data_loader.py          # Loads, cleans, and creates derived metrics
    ├── analytics.py            # RFM, cohorts, Pareto, discounts, state map, approval rule
    ├── forecasting.py          # Seasonal decomposition & Holt-Winters forecast
    ├── ml_pipeline.py          # Trains and saves model_pipeline.pkl
    └── ui.py                   # Reusable CSS, KPI cards, header bar & Plotly theme
```

---

## How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/Aditya12022005/Sales_Data_Analysis.git
cd Sales_Data_Analysis
```

### 2. Create and activate a virtual environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Start the app
```bash
streamlit run app.py
```
If your system has both Conda and `.venv` active on Windows, call the venv executable directly:
```powershell
.\.venv\Scripts\streamlit.exe run app.py
```
Then open `http://localhost:8501` in your browser. *(Always use `streamlit run app.py` — running `python app.py` directly will not start the web dashboard.)*

---

## Deployment Notes (Streamlit Community Cloud)

- **Main file path:** `app.py` on branch **`master`**
- **Python version:** **`3.13`** (recommended in App Settings → General to match the saved `model_pipeline.pkl` environment)
- **Dependency pin:** `scikit-learn==1.8.0` is pinned in `requirements.txt` so `model_pipeline.pkl` unpickles cleanly without version mismatch errors.
- **No secrets required:** All data and model artifacts are read locally from the repository.
- **Retraining (optional):** If you upgrade `scikit-learn`, retrain the model locally with:
  ```bash
  python src/ml_pipeline.py
  ```

---

## Assumptions & Transparency

- **Discount Approval Rule:** Estimates `Gross Sales = Sales / (1 - Discount)` and `Cost = Sales - Profit`, then models capping discounts at the chosen threshold (`Capped Sales = Gross Sales × (1 - min(Discount, Cap))`). This assumes **constant unit cost and unchanged order volume**. In a real SAP Business One rollout, you would pilot the cap in one region first to measure any impact on sales conversion.
- **Revenue Simulator Data Leakage Note:** In `src/data_loader.py`, `Unit Price` is calculated as `Sales / Quantity`, and `src/ml_pipeline.py` uses both `Unit Price` and `Quantity` to predict `Sales`. Because the target can be reconstructed from those inputs, `R²` is excluded from headline results and the tab is kept purely as an interactive demo.
- **Planning Band:** The shaded band on the 12-month forecast represents a **`±15%` planning range**, not a formal statistical confidence interval.
- **YoY KPI Deltas:** When **Fiscal Year** is set to `All`, delta badges compare the latest year (`FY2017`) against the prior year (`FY2016`).
- **Source File Format:** `Superstore.xls` is stored as comma-separated text with `latin-1` encoding and read via `pandas.read_csv`.

---

## Author

**Aditya**  
GitHub: [https://github.com/Aditya12022005](https://github.com/Aditya12022005)
