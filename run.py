"""One-command reproducible Zippto analytics pipeline with dependency/data preflight."""
from pathlib import Path
import subprocess,sys,importlib.util
R=Path(__file__).resolve().parent
required=['pandas','numpy','scipy','statsmodels','sklearn','plotly','reportlab']
missing=[x for x in required if importlib.util.find_spec(x) is None]
if missing: raise SystemExit(f'Missing Python packages: {missing}. Install with pip install -r requirements.txt')
expected=['orders.csv','customers.csv','stores.csv','riders.csv','experiment_assignment.csv','cost_rider_by_hour.csv','cost_sheet.json','questions.md']
missing_data=[x for x in expected if not (R/'data/raw'/x).exists()]
if missing_data: raise SystemExit(f'Missing dataset files in data/raw: {missing_data}. Extract the original ZIP there.')
for script in ['cleaning.py','experiment_analysis.py','metrics.py','validation.py','forecasting.py','build_answer_table.py','build_sql_answers.py','build_reports.py']:
 print(f'\n== Running {script} ==',flush=True)
 subprocess.run([sys.executable,str(R/script)],cwd=R,check=True)
print('\nAll pipeline steps completed. Tests: python -m pytest -v. Dashboard: streamlit run dashboard/app.py')
