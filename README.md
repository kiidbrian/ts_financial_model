# Traffic Shawarma Shop (TS) Financial Model

This project provides a dynamic financial model for Traffic Shawarma Shop (TF), a business with three sales outlets (Momo, Cash, Bolt) and a one-time CapEx investment. It includes a Streamlit web app (tf_shawarma_model.py) for interactive projections and an Excel template (TF_Financial_Model.xlsm) for offline analysis. The model projects sales, expenses, profits, and CapEx payback, with dynamic inputs for scenarios (Base, Optimistic, Pessimistic).

## Features

_Inputs:_ Weekly sales ranges (Momo: 4-6K GHS, Cash: 3-5K, Bolt: 3-5K), COGS (50-60%), salaries (3K GHS monthly total), fixed expenses (electricity, water, internet, phone), and CapEx (210K GHS).
_Outputs:_ Monthly/weekly projections for sales, COGS, gross profit, OpEx, net profit, cumulative profit (resets to 0 post-payback), gross margin %, OpEx-to-sales %, breakeven sales.
_CapEx Payback:_ Tracks time to recover 210K GHS (e.g., ~9 months in Base scenario).
_Visuals:_ Line chart (Sales & Profit), Bar (Outlet Sales), Area (Cost Structure), Cumulative Profit & Payback, Sensitivity Heatmap.
_Interactivity:_ Sliders for inputs, scenario presets, monthly/weekly toggle.

### Repository Structure

tf-financial-model/
└── tf_shawarma_model.py # Streamlit app code
├── requirements.txt # Python dependencies for Streamlit
└── README.md # This file

### Setup

Streamlit App

Prerequisites:

Python 3.8+ (install from python.org)
Git (for version control)
Text editor (e.g., VS Code)

Clone the Repository:
git clone <your-repo-url>
cd traffic_shawarma

Install Dependencies:Create a virtual environment and install required packages:
python -m venv venv
source venv/bin/activate # On Windows: venv\Scripts\activate
pip install streamlit pandas plotly

Run Locally:
streamlit run model/tf_shawarma_model.py

Opens at http://localhost:8501. Use sliders/scenarios to adjust projections.

### Deployment (Streamlit)

Push to GitHub:
git add model/
git commit -m "Add TF financial model"
git push origin main

### Deploy to Streamlit Cloud:

Sign in at share.streamlit.io.
Create new app, link to your GitHub repo, select model/tf_shawarma_model.py.
Add requirements.txt:streamlit
pandas
plotly

### Deploy and share the app URL.

Unstage a Folder (if needed):If you accidentally staged model/:
git restore --staged model/
git status # Verify unstaged

Expected Outputs

Base Scenario (Monthly, 12 Months):
Total Sales: ~673,800 GHS
Total Net Profit: ~291,240 GHS
CapEx: 210,000 GHS
Final Cumulative Profit: 0 GHS (resets post-payback)
Payback Periods: 9 monthly

Optimistic: Payback ~7 months
Pessimistic: Payback ~12 months or not achieved

### Future Enhancements

Add ROI metric (e.g., post-payback profit / CapEx).
Model CapEx as financed (loan with interest).
Implement cumulative reset-to-0 logic in Excel via VBA.
Add export-to-CSV button in Excel.

### License

MIT License. Use freely, modify, and share with attribution.
Contact
For issues or enhancements, open a GitHub issue or contact [your-team-email].
