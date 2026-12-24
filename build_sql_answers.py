"""Load analysis tables into SQLite and execute all 12 SQL answer files."""
import sqlite3,pandas as pd
from pathlib import Path
R=Path(__file__).resolve().parent; db=sqlite3.connect(R/'data/processed/zippto_analysis.sqlite')
for name,path in {'orders_raw':R/'data/raw/orders.csv','cleaned_delivered_all':R/'data/processed/cleaned_delivered_all.csv','cleaned_since_launch':R/'data/processed/cleaned_since_launch.csv','city_night_margin':R/'reports/city_night_margin.csv','assigned_user_outcomes':R/'reports/assigned_user_outcomes.csv'}.items():
 pd.read_csv(path).to_sql(name,db,index=False,if_exists='replace')
answers=[]
for file in sorted((R/'sql').glob('q*.sql')):
 query='\n'.join(x for x in file.read_text().splitlines() if not x.strip().startswith('--'))
 try:
  result=pd.read_sql_query(query,db); answers.append({'sql_file':file.name,'result':result.to_json(orient='records'),'status':'PASS'})
 except Exception as e: answers.append({'sql_file':file.name,'result':str(e),'status':'FAIL'})
pd.DataFrame(answers).to_csv(R/'reports/sql_execution_results.csv',index=False); db.close()
if any(x['status']!='PASS' for x in answers): raise RuntimeError('SQL query failures: '+str([x for x in answers if x['status']!='PASS']))
print(f'{len(answers)}/12 SQL queries executed successfully')
