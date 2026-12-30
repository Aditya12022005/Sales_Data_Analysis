import pandas as pd
import numpy as np
import os

def load_superstore_data(file_path="Superstore.xls"):
    """
    Loads and cleans the Superstore dataset.
    Calculates derived features for analytics and ML models.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Dataset file not found at {file_path}")
        
    df = pd.read_csv(file_path, encoding='latin-1')
    
    # Clean whitespace in column names if any
    df.columns = [col.strip() for col in df.columns]
    
    # Datetime conversions
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    df['Ship Date'] = pd.to_datetime(df['Ship Date'])
    
    # Feature engineering
    df['Shipping Days'] = (df['Ship Date'] - df['Order Date']).dt.days
    df['Year'] = df['Order Date'].dt.year
    df['Month'] = df['Order Date'].dt.month
    df['Month_Name'] = df['Order Date'].dt.strftime('%b')
    df['Year_Month'] = df['Order Date'].dt.to_period('M').astype(str)
    df['Quarter'] = df['Order Date'].dt.to_period('Q').astype(str)
    
    # Financial metrics
    df['Profit Margin %'] = np.where(df['Sales'] > 0, (df['Profit'] / df['Sales']) * 100, 0.0)
    df['Unit Price'] = np.where(df['Quantity'] > 0, df['Sales'] / df['Quantity'], df['Sales'])
    
    # Remove duplicates if any
    df = df.drop_duplicates().reset_index(drop=True)
    
    return df

if __name__ == "__main__":
    data = load_superstore_data()
    print("Data loaded successfully!")
    print(f"Shape: {data.shape}")
    print("Sample Columns:", data.columns[:10].tolist())
