"""Structural, business-rule and reconciliation validations."""
import pandas as pd,json
from pathlib import Path
R=Path(__file__).resolve().parent

def run():
 raw=pd.read_csv(R/'data/raw/orders.csv'); customers=pd.read_csv(R/'data/raw/customers.csv'); d=pd.read_csv(R/'data/processed/cleaned_delivered_all.csv'); s=pd.read_csv(R/'data/processed/cleaned_since_launch.csv'); c=pd.read_csv(R/'data/processed/store_night_calendar.csv'); v=json.loads((R/'data/processed/validation_summary.json').read_text()); checks={
 'unique_order_id':d.order_id.is_unique,'delivered_only':d.status.eq('DELIVERED').all(),'test_excluded':(~d.is_test.astype(bool)).all(),'timezone_present':d.created_ist.notna().all(),'launch_cutoff':pd.to_datetime(s.created_ist).min()>=pd.Timestamp('2026-09-28',tz='Asia/Kolkata'),'night_hours_correct':s.loc[s.band.eq('Night'),'hour'].between(0,3).all(),'day_hours_correct':s.loc[s.band.eq('Day'),'hour'].between(4,23).all(),'store_cost_reconciles':abs(v['store_cost_reconciliation'])<.01,'delivered_count_reconciles':len(d)==v['clean_delivered_all'],'refund_nonnegative':d.refund_gmv.ge(0).all(),'financial_cm_reconciles':abs(s.cm_global.sum()-(s.net_revenue.sum()-s.rider_cost.sum()-s.packaging_cost.sum()-v['store_night_fixed_cost_total']))<.01,'customer_fk_orphans_are_test_only':raw.loc[~raw.customer_id.isin(customers.customer_id),'is_test'].astype(str).str.lower().eq('true').all(),'delivered_duration_complete':raw.loc[raw.status.eq('DELIVERED'),'delivered_minutes'].notna().all(),'valid_status_domain':raw.status.isin(['DELIVERED','REFUNDED','CANCELLED']).all()}
 pd.DataFrame([{'check':k,'status':'PASS' if val else 'FAIL'} for k,val in checks.items()]).to_csv(R/'reports/validation_results.csv',index=False)
 if not all(checks.values()): raise AssertionError({k:v for k,v in checks.items() if not v})
 print(f'{sum(checks.values())}/{len(checks)} validations PASS')
if __name__=='__main__':run()
