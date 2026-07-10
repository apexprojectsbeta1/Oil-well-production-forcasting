import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os

# --- 1. Define Arps Decline Equations ---
def exponential_decline(t, qi, Di):
    return qi * np.exp(-Di * t)

def harmonic_decline(t, qi, Di):
    return qi / (1 + Di * t)

def hyperbolic_decline(t, qi, Di, b):
    # Add a small epsilon to b to avoid division by zero
    b = np.maximum(b, 1e-5)
    return qi / ((1 + b * Di * t) ** (1/b))

def mean_squared_error(y_true, y_pred):
    return np.mean((y_true - y_pred) ** 2)

def main():
    print("Starting Decline Curve Analysis...")
    
    # --- 2. Load Data ---
    data_path = os.path.join('data', 'historical_production.csv')
    if not os.path.exists(data_path):
        print(f"Error: {data_path} not found.")
        return
        
    df = pd.read_csv(data_path)
    df['Date'] = pd.to_datetime(df['Date'])
    t = df['Time_Months'].values
    q = df['Production_bbl_day'].values
    
    # --- 3. Fit Decline Models ---
    # Bounds: qi > 0, Di > 0, b between 0 and 1
    # Initial guesses: qi = max(q), Di = 0.1, b = 0.5
    qi_guess = np.max(q)
    p0_exp = [qi_guess, 0.1]
    p0_har = [qi_guess, 0.1]
    p0_hyp = [qi_guess, 0.1, 0.5]
    
    try:
        popt_exp, _ = curve_fit(exponential_decline, t, q, p0=p0_exp, bounds=(0, [np.inf, np.inf]))
        popt_har, _ = curve_fit(harmonic_decline, t, q, p0=p0_har, bounds=(0, [np.inf, np.inf]))
        popt_hyp, _ = curve_fit(hyperbolic_decline, t, q, p0=p0_hyp, bounds=(0, [np.inf, np.inf, 1.0]))
    except Exception as e:
        print(f"Curve fitting failed: {e}")
        return

    # Calculate predictions for historical data
    q_exp = exponential_decline(t, *popt_exp)
    q_har = harmonic_decline(t, *popt_har)
    q_hyp = hyperbolic_decline(t, *popt_hyp)
    
    # Calculate RMSE to find the best fit
    rmse_exp = np.sqrt(mean_squared_error(q, q_exp))
    rmse_har = np.sqrt(mean_squared_error(q, q_har))
    rmse_hyp = np.sqrt(mean_squared_error(q, q_hyp))
    
    models = {
        'Exponential': {'rmse': rmse_exp, 'func': exponential_decline, 'params': popt_exp},
        'Harmonic': {'rmse': rmse_har, 'func': harmonic_decline, 'params': popt_har},
        'Hyperbolic': {'rmse': rmse_hyp, 'func': hyperbolic_decline, 'params': popt_hyp}
    }
    
    best_model_name = min(models, key=lambda k: models[k]['rmse'])
    best_model = models[best_model_name]
    print(f"Best fit model: {best_model_name} (RMSE: {best_model['rmse']:.2f})")
    
    # --- 4. Forecasting to Economic Limit ---
    economic_limit = 10.0 # bbl/day
    
    # Find the time when production hits the economic limit using the best model
    # We will just project forward month by month until q < economic_limit
    t_forecast = list(t)
    q_forecast = list(best_model['func'](t, *best_model['params']))
    
    current_time = t[-1]
    while True:
        current_time += 1
        rate = best_model['func'](current_time, *best_model['params'])
        if rate < economic_limit or current_time > 1200: # Max 100 years to prevent infinite loop
            break
        t_forecast.append(current_time)
        q_forecast.append(rate)
        
    t_forecast = np.array(t_forecast)
    q_forecast = np.array(q_forecast)
    
    # Calculate Reserves (Sum of q * days in month)
    # 1 month ~ 30.416 days
    historical_cumulative = np.sum(q) * 30.416
    total_forecast_cumulative = np.sum(q_forecast) * 30.416
    remaining_reserves = total_forecast_cumulative - historical_cumulative
    
    print(f"Historical Cumulative Production: {historical_cumulative:,.0f} bbls")
    print(f"Remaining Recoverable Reserves: {remaining_reserves:,.0f} bbls")
    print(f"Estimated Ultimate Recovery (EUR): {total_forecast_cumulative:,.0f} bbls")
    print(f"Economic Well Life: {len(t_forecast)} months ({len(t_forecast)/12:.1f} years)")
    
    # --- 5. Visualizations ---
    os.makedirs('output', exist_ok=True)
    
    plt.style.use('dark_background') # Give it a modern, premium look
    
    # Plot 1: Historical Data vs Fitted Models
    plt.figure(figsize=(10, 6))
    plt.scatter(t, q, color='cyan', label='Historical Data', s=20)
    plt.plot(t, q_exp, color='red', label=f'Exponential (RMSE: {rmse_exp:.1f})', linestyle='--')
    plt.plot(t, q_har, color='lime', label=f'Harmonic (RMSE: {rmse_har:.1f})', linestyle='-.')
    plt.plot(t, q_hyp, color='yellow', label=f'Hyperbolic (RMSE: {rmse_hyp:.1f})')
    plt.title('Decline Curve Analysis - Model Comparison')
    plt.xlabel('Time (Months)')
    plt.ylabel('Production Rate (bbl/day)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    comparison_plot_path = os.path.join('output', 'model_comparison.png')
    plt.savefig(comparison_plot_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    # Plot 2: Forecast (Best Model)
    plt.figure(figsize=(10, 6))
    plt.plot(t_forecast, q_forecast, color='yellow', label=f'{best_model_name} Forecast')
    plt.scatter(t, q, color='cyan', label='Historical Data', s=20)
    plt.axhline(y=economic_limit, color='red', linestyle='--', label=f'Economic Limit ({economic_limit} bbl/d)')
    plt.title(f'Production Forecast ({best_model_name} Decline)')
    plt.xlabel('Time (Months)')
    plt.ylabel('Production Rate (bbl/day)')
    # Use semi-log for better visualization of decline
    plt.yscale('log')
    plt.legend()
    plt.grid(True, which="both", alpha=0.3)
    forecast_plot_path = os.path.join('output', 'production_forecast_log.png')
    plt.savefig(forecast_plot_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    # --- 6. Export to Excel ---
    excel_path = os.path.join('output', 'DCA_Results.xlsx')
    
    # Create forecast dataframe
    forecast_dates = pd.date_range(start=df['Date'].iloc[0], periods=len(t_forecast), freq='MS')
    df_forecast = pd.DataFrame({
        'Date': forecast_dates,
        'Time_Months': t_forecast,
        'Forecasted_Rate_bbl_day': q_forecast
    })
    
    # Merge historical and forecast
    df_merged = pd.merge(df_forecast, df[['Time_Months', 'Production_bbl_day']], on='Time_Months', how='left')
    df_merged.rename(columns={'Production_bbl_day': 'Historical_Rate_bbl_day'}, inplace=True)
    
    # Summary Data
    summary_data = {
        'Metric': [
            'Best Fit Model',
            'Initial Rate (qi)',
            'Decline Rate (Di)',
            'b-factor (b)',
            'RMSE',
            'Economic Limit (bbl/day)',
            'Historical Cum. Prod. (bbls)',
            'Remaining Reserves (bbls)',
            'Estimated Ultimate Recovery (bbls)',
            'Total Well Life (Years)'
        ],
        'Value': [
            best_model_name,
            best_model['params'][0],
            best_model['params'][1],
            best_model['params'][2] if best_model_name == 'Hyperbolic' else 'N/A',
            best_model['rmse'],
            economic_limit,
            historical_cumulative,
            remaining_reserves,
            total_forecast_cumulative,
            len(t_forecast)/12
        ]
    }
    df_summary = pd.DataFrame(summary_data)
    
    with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
        df_summary.to_excel(writer, sheet_name='Summary', index=False)
        df_merged.to_excel(writer, sheet_name='Data_and_Forecast', index=False)
        
        workbook = writer.book
        worksheet_summary = writer.sheets['Summary']
        
        # Format columns
        format1 = workbook.add_format({'num_format': '#,##0.00'})
        worksheet_summary.set_column('A:A', 35)
        worksheet_summary.set_column('B:B', 20, format1)
        
        # Insert images
        worksheet_summary.insert_image('D2', comparison_plot_path, {'x_scale': 0.6, 'y_scale': 0.6})
        worksheet_summary.insert_image('D22', forecast_plot_path, {'x_scale': 0.6, 'y_scale': 0.6})
        
    print(f"Results successfully exported to '{excel_path}'.")

if __name__ == "__main__":
    main()
