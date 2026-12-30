import pandas as pd
import numpy as np
import pickle
import os
import sys

# Ensure current working directory and src are in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from src.data_loader import load_superstore_data

def train_and_save_pipeline(file_path="Superstore.xls", output_model_path="model_pipeline.pkl"):
    """
    Trains a scikit-learn Pipeline predicting Sales Revenue.
    Saves trained pipeline object.
    """
    df = load_superstore_data(file_path)
    
    # Feature Selection for Sales Forecasting & Revenue Prediction
    feature_cols = ['Quantity', 'Discount', 'Unit Price', 'Category', 'Sub-Category', 'Region', 'Ship Mode', 'Segment']
    target_col = 'Sales'  # Target: Order Sales Revenue
    
    X = df[feature_cols]
    y = df[target_col]
    
    # Categorical & Numerical columns
    num_features = ['Quantity', 'Discount', 'Unit Price']
    cat_features = ['Category', 'Sub-Category', 'Region', 'Ship Mode', 'Segment']
    
    # Column Transformer
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), num_features),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), cat_features)
        ]
    )
    
    # Random Forest Regressor Pipeline
    rf_model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', rf_model)
    ])
    
    # Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Fit Pipeline
    pipeline.fit(X_train, y_train)
    
    # Evaluate
    y_pred = pipeline.predict(X_test)
    
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    
    print("=== Model Training Results ===")
    print(f"Target: {target_col}")
    print(f"R² Score: {r2:.4f}")
    print(f"Mean Absolute Error (MAE): ${mae:.2f}")
    print(f"Root Mean Squared Error (RMSE): ${rmse:.2f}")
    
    # Extract Feature Importances
    ohe_cols = pipeline.named_steps['preprocessor'].named_transformers_['cat'].get_feature_names_out(cat_features)
    all_feature_names = num_features + list(ohe_cols)
    importances = pipeline.named_steps['regressor'].feature_importances_
    
    importance_df = pd.DataFrame({
        'Feature': all_feature_names,
        'Importance': importances
    }).sort_values(by='Importance', ascending=False)
    
    # Save Pipeline and Metrics
    model_payload = {
        'pipeline': pipeline,
        'feature_cols': feature_cols,
        'num_features': num_features,
        'cat_features': cat_features,
        'target_col': target_col,
        'metrics': {
            'r2': r2,
            'mae': mae,
            'rmse': rmse
        },
        'feature_importance': importance_df
    }
    
    with open(output_model_path, 'wb') as f:
        pickle.dump(model_payload, f)
        
    print(f"Pipeline saved successfully to {output_model_path}!")
    return model_payload

if __name__ == "__main__":
    train_and_save_pipeline()
