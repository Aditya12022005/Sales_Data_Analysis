import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pickle

# Page configuration
st.set_page_config(page_title="Superstore Sales Dashboard", page_icon="📊", layout="wide")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv("Superstore.xls", encoding='latin-1')
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    df['Year'] = df['Order Date'].dt.year
    df['Month'] = df['Order Date'].dt.month
    df['Day'] = df['Order Date'].dt.day
    return df

# Load model
@st.cache_resource
def load_model():
    return pickle.load(open("model.pkl", 'rb'))

df = load_data()
model = load_model()

# Sidebar
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Home", "Sales Analysis", "Profit Analysis", "Predictions"])

# Home Page
if page == "Home":
    st.title("🏪 Superstore Sales Dashboard")
    st.markdown("---")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Sales", f"${df['Sales'].sum():,.2f}")
    with col2:
        st.metric("Total Profit", f"${df['Profit'].sum():,.2f}")
    with col3:
        st.metric("Total Orders", len(df))
    with col4:
        st.metric("Average Discount", f"{df['Discount'].mean():.2%}")
    
    st.markdown("---")
    st.subheader("📋 Data Preview")
    st.dataframe(df.head(10))
    
    st.subheader("📊 Dataset Info")
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Rows:** {df.shape[0]}")
        st.write(f"**Columns:** {df.shape[1]}")
    with col2:
        st.write(f"**Date Range:** {df['Order Date'].min().date()} to {df['Order Date'].max().date()}")

# Sales Analysis Page
elif page == "Sales Analysis":
    st.title("📈 Sales Analysis")
    st.markdown("---")
    
    # Sales by Region
    st.subheader("Sales by Region")
    region_sales = df.groupby('Region')['Sales'].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    region_sales.plot(kind='bar', ax=ax, color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'])
    ax.set_title("Sales by Region")
    ax.set_xlabel("Region")
    ax.set_ylabel("Sales ($)")
    plt.xticks(rotation=0)
    st.pyplot(fig)
    
    # Sales by Category
    st.subheader("Sales by Category")
    category_sales = df.groupby('Category')['Sales'].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    category_sales.plot(kind='bar', ax=ax, color=['#1f77b4', '#ff7f0e', '#2ca02c'])
    ax.set_title("Sales by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Sales ($)")
    plt.xticks(rotation=0)
    st.pyplot(fig)
    
    # Monthly Sales Trend
    st.subheader("Monthly Sales Trend")
    monthly_sales = df.groupby('Month')['Sales'].sum()
    fig, ax = plt.subplots(figsize=(12, 5))
    monthly_sales.plot(kind='line', ax=ax, marker='o', color='#1f77b4')
    ax.set_title("Monthly Sales Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales ($)")
    ax.set_xticks(range(1, 13))
    st.pyplot(fig)
    
    # Top 10 Products
    st.subheader("Top 10 Products by Sales")
    top_products = df.groupby('Product Name')['Sales'].sum().sort_values(ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(10, 6))
    top_products.plot(kind='barh', ax=ax, color='#1f77b4')
    ax.set_title("Top 10 Products by Sales")
    ax.set_xlabel("Sales ($)")
    st.pyplot(fig)

# Profit Analysis Page
elif page == "Profit Analysis":
    st.title("💰 Profit Analysis")
    st.markdown("---")
    
    # Profit by Category
    st.subheader("Profit by Category")
    category_profit = df.groupby('Category')['Profit'].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ['green' if x > 0 else 'red' for x in category_profit]
    category_profit.plot(kind='bar', ax=ax, color=colors)
    ax.set_title("Profit by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Profit ($)")
    plt.xticks(rotation=0)
    st.pyplot(fig)
    
    # Profit by Region
    st.subheader("Profit by Region")
    region_profit = df.groupby('Region')['Profit'].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ['green' if x > 0 else 'red' for x in region_profit]
    region_profit.plot(kind='bar', ax=ax, color=colors)
    ax.set_title("Profit by Region")
    ax.set_xlabel("Region")
    ax.set_ylabel("Profit ($)")
    plt.xticks(rotation=0)
    st.pyplot(fig)
    
    # Discount vs Profit
    st.subheader("Discount vs Profit")
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.scatterplot(x='Discount', y='Profit', data=df, ax=ax, alpha=0.5)
    ax.set_title("Discount vs Profit")
    ax.set_xlabel("Discount")
    ax.set_ylabel("Profit ($)")
    st.pyplot(fig)
    
    # Profit by Sub-Category
    st.subheader("Profit by Sub-Category")
    subcategory_profit = df.groupby('Sub-Category')['Profit'].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = ['green' if x > 0 else 'red' for x in subcategory_profit]
    subcategory_profit.plot(kind='bar', ax=ax, color=colors)
    ax.set_title("Profit by Sub-Category")
    ax.set_xlabel("Sub-Category")
    ax.set_ylabel("Profit ($)")
    plt.xticks(rotation=45)
    st.pyplot(fig)

# Predictions Page
elif page == "Predictions":
    st.title("🔮 Sales Prediction")
    st.markdown("---")
    
    st.subheader("Predict Sales using ML Model")
    st.write("Enter the values below to predict sales:")
    
    col1, col2 = st.columns(2)
    
    with col1:
        quantity = st.number_input("Quantity", min_value=1, max_value=20, value=5)
        discount = st.slider("Discount", 0.0, 1.0, 0.1, 0.01)
    
    with col2:
        category = st.selectbox("Category", df['Category'].unique())
        region = st.selectbox("Region", df['Region'].unique())
    
    if st.button("Predict Sales"):
        # Prepare input data
        input_data = {
            'Quantity': quantity,
            'Discount': discount,
            'Profit': 0,  # Placeholder
            'Category': category,
            'Region': region
        }
        
        # Create dataframe for prediction
        input_df = pd.DataFrame([input_data])
        
        # Get dummies
        df_model = df[['Sales', 'Quantity', 'Discount', 'Profit', 'Category', 'Region']]
        df_model = pd.get_dummies(df_model, drop_first=True)
        
        # Align columns
        for col in df_model.columns:
            if col not in input_df.columns:
                input_df[col] = 0
        
        # Reorder columns
        input_df = input_df[df_model.columns]
        input_df = input_df.drop('Sales', axis=1)
        
        # Make prediction
        prediction = model.predict(input_df)[0]
        
        st.success(f"Predicted Sales: ${prediction:,.2f}")
    
    st.markdown("---")
    st.subheader("Model Information")
    st.write(f"**Model Type:** Random Forest Regressor")
    st.write(f"**Features:** Quantity, Discount, Category, Region")
    st.write(f"**Target:** Sales")
    st.write(f"**Accuracy (R² Score):** 0.835")

# No code is needed here for Streamlit apps. Run using 'streamlit run app.py' in the terminal.