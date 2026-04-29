# 🏪 Superstore Sales Dashboard

A comprehensive data analysis and machine learning web application for analyzing superstore sales data and predicting future sales.

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=Python&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-F37626?style=for-the-badge&logo=scikit-learn&logoColor=white)

## 📊 Features

### Dashboard Pages
- **Home** - Overview with key metrics (Total Sales, Profit, Orders, Average Discount)
- **Sales Analysis** - Visualizations for sales by region, category, monthly trends, and top products
- **Profit Analysis** - Profit breakdowns by category, region, sub-category, and discount impact
- **Sales Prediction** - ML-powered sales forecasting using Random Forest Regressor

### Key Insights
- 📈 West region shows highest sales
- 💡 Technology category generates highest profit
- ⚠️ Higher discounts lead to lower profit
- 📅 Sales peak in certain months (seasonal trend)

## 🔗 Live App

**Streamlit Cloud:** [https://salesdataanalysis-9btx6qgoktftq7uxvnweapp.streamlit.app](https://salesdataanalysis-9btx6qgoktftq7uxvnweapp.streamlit.app)

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| Python | Programming Language |
| Pandas | Data Manipulation |
| Matplotlib & Seaborn | Data Visualization |
| Scikit-learn | Machine Learning |
| Streamlit | Web Application Framework |

## 🤖 Machine Learning Model

- **Algorithm:** Random Forest Regressor
- **Features:** Quantity, Discount, Category, Region
- **Target:** Sales Prediction
- **Accuracy (R² Score):** 0.835 (83.5%)

## 📁 Project Structure

```
Sales-Data-Analysis/
├── app.py                  # Streamlit web application
├── Sales_Data_Analysis.ipynb  # Jupyter notebook with analysis
├── model.pkl              # Trained Random Forest model
├── Superstore.xls         # Dataset (CSV format)
├── requirements.txt       # Python dependencies
└── README.md              # Project documentation
```

## 🚀 Installation & Running Locally

### 1. Clone the Repository
```bash
git clone https://github.com/Aditya12022005/Sales_Data_Analysis.git
cd Sales_Data_Analysis
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the App
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## 📈 Dataset Information

- **Records:** 9,994 transactions
- **Columns:** 21 (Order ID, Customer Info, Product Details, Sales, Profit, etc.)
- **Date Range:** Covers multiple years of sales data

## 📝 License

This project is for educational purposes.

---

**Author:** Aditya  
**GitHub:** [https://github.com/Aditya12022005](https://github.com/Aditya12022005)