# Production Forecasting of Oil Wells Using Decline Curve Analysis

## Overview
This project implements **Arps Decline Curve Analysis (DCA)** to forecast future oil production, estimate remaining reserves, and determine the economic life of a well. It uses historical production data and applies three classical decline models:
1. **Exponential Decline** (Constant decline rate)
2. **Harmonic Decline** (Decline rate decreases over time)
3. **Hyperbolic Decline** (Most commonly used, $0 < b < 1$)

The best-fitting model is determined by calculating the Root Mean Squared Error (RMSE). The project automatically forecasts production up to a specified economic limit (10 bbl/day) and estimates the Remaining Reserves and Estimated Ultimate Recovery (EUR).

## Project Structure
- `data/historical_production.csv`: The historical production dataset (synthetic data generated for demonstration).
- `generate_data.py`: A Python script to generate synthetic historical production data using a hyperbolic decline model with added noise.
- `dca_analysis.py`: The main analysis script that performs curve fitting, forecasting, reserve calculation, and charting.
- `output/`: Directory containing generated plots and the final Excel summary report (`DCA_Results.xlsx`).
- `requirements.txt`: Python package dependencies.

## Installation
Ensure you have Python 3.8+ installed.

1. **Set up a virtual environment (Optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### 1. (Optional) Generate Synthetic Data
If you want to re-generate the synthetic production data:
```bash
python generate_data.py
```
This will overwrite `data/historical_production.csv`.

### 2. Run the Decline Curve Analysis
```bash
python dca_analysis.py
```

**What the script does:**
- Loads the historical production data.
- Fits the three Arps decline models using `scipy.optimize.curve_fit`.
- Determines the best fit based on RMSE.
- Forecasts future production until it reaches the economic limit of 10 bbl/day.
- Calculates Cumulative Production, Remaining Reserves, and EUR.
- Generates high-quality charts for model comparison and forecasting.
- Exports a comprehensive Excel workbook (`DCA_Results.xlsx`) containing the summary metrics, raw data, forecast data, and embedded charts.

## Methodology & Engineering Decisions
- **Curve Fitting Constraints:** Constraints are applied (`qi > 0`, `Di > 0`, `0 < b < 1`) to ensure physically realistic reservoir parameters.
- **Economic Limit:** A threshold of 10 barrels per day is used to define the end of the well's economic life.
- **Reserves Calculation:** Cumulative production is calculated by integrating the production rate over the time period (Rate * days per month).

## Production Recommendations (Based on Results)
- **Slow Decline:** Continue natural production.
- **Rapid Decline:** Evaluate the feasibility of artificial lift optimization or well stimulation (e.g., acidizing, fracturing).
- **Approaching Economic Limit:** Consider Enhanced Oil Recovery (EOR) techniques or begin planning for well abandonment.
