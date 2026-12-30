import pandas as pd
import numpy as np

def calculate_rfm(df):
    """
    Calculates Recency, Frequency, and Monetary (RFM) metrics for customers.
    Returns customer dataframe with RFM scores and segment labels.
    """
    snapshot_date = df['Order Date'].max() + pd.Timedelta(days=1)
    
    rfm = df.groupby('Customer ID').agg({
        'Order Date': lambda x: (snapshot_date - x.max()).days, # Recency
        'Order ID': 'nunique',                                  # Frequency
        'Sales': 'sum',                                         # Monetary
        'Customer Name': 'first',
        'Segment': 'first'
    }).reset_index()
    
    rfm.columns = ['Customer ID', 'Recency', 'Frequency', 'Monetary', 'Customer Name', 'Market Segment']
    
    # Assign RFM Scores (1-5 quantile scores)
    # Recency: lower is better (5 = most recent)
    rfm['R_Score'] = pd.qcut(rfm['Recency'], q=5, labels=[5, 4, 3, 2, 1], duplicates='drop')
    rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5])
    rfm['M_Score'] = pd.qcut(rfm['Monetary'], q=5, labels=[1, 2, 3, 4, 5])
    
    # Convert scores to int
    rfm['R_Score'] = rfm['R_Score'].astype(int)
    rfm['F_Score'] = rfm['F_Score'].astype(int)
    rfm['M_Score'] = rfm['M_Score'].astype(int)
    
    # Composite RFM Score
    rfm['RFM_Score'] = rfm['R_Score'].astype(str) + rfm['F_Score'].astype(str) + rfm['M_Score'].astype(str)
    
    # Assign Segments based on R and F scores
    def segment_customer(row):
        r, f = row['R_Score'], row['F_Score']
        if r >= 4 and f >= 4:
            return 'Champions'
        elif r >= 3 and f >= 3:
            return 'Loyal Customers'
        elif r >= 4 and f < 3:
            return 'Recent Customers'
        elif r >= 3 and f < 3:
            return 'Promising / Potential'
        elif r < 3 and f >= 4:
            return 'At Risk'
        elif r < 2 and f < 3:
            return 'Lost Customers'
        else:
            return 'Needs Attention'

    rfm['Customer Segment'] = rfm.apply(segment_customer, axis=1)
    return rfm

def calculate_cohort_retention(df):
    """
    Computes monthly cohort retention matrix.
    """
    df_cohort = df.copy()
    
    # Customer First Order Month (Cohort Month)
    df_cohort['Order Month'] = df_cohort['Order Date'].dt.to_period('M')
    df_cohort['Cohort Month'] = df_cohort.groupby('Customer ID')['Order Month'].transform('min')
    
    # Calculate difference in months
    def get_date_int(df, column):
        year = df[column].dt.year
        month = df[column].dt.month
        return year, month

    order_year, order_month = get_date_int(df_cohort, 'Order Date')
    cohort_year, cohort_month = df_cohort['Cohort Month'].dt.year, df_cohort['Cohort Month'].dt.month

    years_diff = order_year - cohort_year
    months_diff = order_month - cohort_month

    df_cohort['Cohort Index'] = years_diff * 12 + months_diff + 1

    # Aggregate active customers per cohort per index
    cohort_data = df_cohort.groupby(['Cohort Month', 'Cohort Index'])['Customer ID'].nunique().reset_index()
    
    # Create pivot table
    cohort_counts = cohort_data.pivot(index='Cohort Month', columns='Cohort Index', values='Customer ID')
    
    # Convert to retention percentages
    cohort_sizes = cohort_counts.iloc[:, 0]
    retention_matrix = cohort_counts.divide(cohort_sizes, axis=0) * 100
    
    return retention_matrix

def calculate_pareto_analysis(df, entity_col='Sub-Category'):
    """
    Performs Pareto (80/20) analysis on Sales & Profit.
    """
    pareto_df = df.groupby(entity_col).agg({
        'Sales': 'sum',
        'Profit': 'sum'
    }).sort_values(by='Sales', ascending=False).reset_index()
    
    pareto_df['Cumulative Sales'] = pareto_df['Sales'].cumsum()
    pareto_df['Sales Share %'] = (pareto_df['Sales'] / pareto_df['Sales'].sum()) * 100
    pareto_df['Cumulative Sales %'] = (pareto_df['Cumulative Sales'] / pareto_df['Sales'].sum()) * 100
    
    return pareto_df

def calculate_discount_impact(df):
    """
    Analyzes profit and profit margin across discount levels.
    """
    df_disc = df.copy()
    bins = [-0.01, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 1.0]
    labels = ['0%', '1-10%', '11-20%', '21-30%', '31-40%', '41-50%', '>50%']
    df_disc['Discount Bucket'] = pd.cut(df_disc['Discount'], bins=bins, labels=labels)
    
    impact = df_disc.groupby('Discount Bucket', observed=False).agg({
        'Sales': 'sum',
        'Profit': 'sum',
        'Order ID': 'count',
        'Profit Margin %': 'mean'
    }).reset_index()
    
    impact.rename(columns={'Order ID': 'Transaction Count'}, inplace=True)
    return impact


US_STATE_CODES = {
    'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR',
    'California': 'CA', 'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE',
    'District of Columbia': 'DC', 'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI',
    'Idaho': 'ID', 'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA',
    'Kansas': 'KS', 'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME',
    'Maryland': 'MD', 'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN',
    'Mississippi': 'MS', 'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE',
    'Nevada': 'NV', 'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM',
    'New York': 'NY', 'North Carolina': 'NC', 'North Dakota': 'ND', 'Ohio': 'OH',
    'Oklahoma': 'OK', 'Oregon': 'OR', 'Pennsylvania': 'PA', 'Rhode Island': 'RI',
    'South Carolina': 'SC', 'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX',
    'Utah': 'UT', 'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA',
    'West Virginia': 'WV', 'Wisconsin': 'WI', 'Wyoming': 'WY',
}


def calculate_state_performance(df):
    """
    Aggregates revenue, profit, orders, discount, and margin by US state.
    Maps state names to 2-letter USPS codes for choropleth visualization.
    """
    state_df = df.groupby('State').agg(
        Sales=('Sales', 'sum'),
        Profit=('Profit', 'sum'),
        Orders=('Order ID', 'nunique'),
        Avg_Discount=('Discount', 'mean'),
    ).reset_index()

    state_df['State Code'] = state_df['State'].map(US_STATE_CODES)
    state_df['Profit Margin %'] = np.where(
        state_df['Sales'] > 0, (state_df['Profit'] / state_df['Sales']) * 100.0, 0.0
    )
    state_df['Avg Discount %'] = state_df['Avg_Discount'] * 100.0
    return state_df.sort_values('Profit', ascending=False).reset_index(drop=True)


def simulate_discount_approval_rule(df, max_discount=0.20):
    """
    Models a simple discount approval cap rule: flags order lines whose discount
    exceeds max_discount and estimates profit protected if capped at max_discount,
    assuming constant unit cost and order volume.
    """
    work = df.copy()
    safe_disc = work['Discount'].clip(lower=0.0, upper=0.99)
    gross_sales = work['Sales'] / (1.0 - safe_disc)
    unit_cost_total = work['Sales'] - work['Profit']

    capped_disc = safe_disc.clip(upper=max_discount)
    capped_sales = gross_sales * (1.0 - capped_disc)
    capped_profit = capped_sales - unit_cost_total

    flagged_mask = safe_disc > max_discount
    flagged = work.loc[flagged_mask].copy()

    current_profit = float(work['Profit'].sum())
    projected_profit = float(capped_profit.sum())
    flagged_current_profit = float(flagged['Profit'].sum()) if not flagged.empty else 0.0
    flagged_projected_profit = float(capped_profit.loc[flagged_mask].sum()) if not flagged.empty else 0.0

    if not flagged.empty:
        loss_skus = flagged.groupby(['Product ID', 'Product Name', 'Sub-Category'], as_index=False).agg(
            Orders=('Order ID', 'nunique'),
            Avg_Discount=('Discount', 'mean'),
            Sales=('Sales', 'sum'),
            Profit=('Profit', 'sum'),
        )
        loss_skus['Avg Discount %'] = loss_skus['Avg_Discount'] * 100.0
        loss_skus = loss_skus.sort_values('Profit', ascending=True).reset_index(drop=True)
    else:
        loss_skus = pd.DataFrame(
            columns=['Product ID', 'Product Name', 'Sub-Category', 'Orders', 'Avg Discount %', 'Sales', 'Profit']
        )

    return {
        'max_discount': max_discount,
        'total_lines': len(work),
        'total_orders': int(work['Order ID'].nunique()),
        'flagged_lines': int(flagged_mask.sum()),
        'flagged_orders': int(flagged['Order ID'].nunique()) if not flagged.empty else 0,
        'current_profit': current_profit,
        'projected_profit': projected_profit,
        'profit_protected': projected_profit - current_profit,
        'flagged_current_profit': flagged_current_profit,
        'flagged_projected_profit': flagged_projected_profit,
        'loss_skus': loss_skus,
    }
