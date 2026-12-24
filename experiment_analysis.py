"""User-level intention-to-treat experiment metrics and inferential checks."""
import pandas as pd, numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest, proportion_confint
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def run():
    a=pd.read_csv(ROOT/'data/raw/experiment_assignment.csv').merge(pd.read_csv(ROOT/'data/raw/customers.csv'),on='customer_id',how='left')
    s=pd.read_csv(ROOT/'data/processed/cleaned_since_launch.csv',parse_dates=['created_ist'])
    users=s.groupby('customer_id').agg(orders=('order_id','size'),gmv=('gmv','sum'),cm=('cm','sum'))
    night=s[s.band.eq('Night')].groupby('customer_id').size().rename('night_orders')
    a=a.merge(users,left_on='customer_id',right_index=True,how='left').merge(night,left_on='customer_id',right_index=True,how='left').fillna({'orders':0,'gmv':0,'cm':0,'night_orders':0})
    a['converted']=a.orders.gt(0); a['treatment']=a.experiment_group.eq('free_delivery'); a['aov']=a.gmv/a.orders.replace(0,np.nan)
    outcomes=['converted','orders','night_orders','gmv','aov','cm']
    rows=[]
    for y in outcomes:
        x=a[a.treatment][y].astype(float).dropna(); z=a[~a.treatment][y].astype(float).dropna(); diff=x.mean()-z.mean(); se=np.sqrt(x.var(ddof=1)/len(x)+z.var(ddof=1)/len(z)); df=(x.var(ddof=1)/len(x)+z.var(ddof=1)/len(z))**2/((x.var(ddof=1)/len(x))**2/(len(x)-1)+(z.var(ddof=1)/len(z))**2/(len(z)-1)); crit=stats.t.ppf(.975,df); p=stats.ttest_ind(x,z,equal_var=False).pvalue
        if y=='converted':
            nt=int(a[a.treatment].converted.sum()); nc=int(a[~a.treatment].converted.sum()); n1=int(a.treatment.sum()); n0=int((~a.treatment).sum()); p=proportions_ztest([nt,nc],[n1,n0])[1]; se=np.sqrt(x.mean()*(1-x.mean())/n1+z.mean()*(1-z.mean())/n0); crit=1.96
        rows.append({'metric':y,'treatment_mean':x.mean(),'control_mean':z.mean(),'difference':diff,'relative_lift_pct':100*diff/z.mean() if z.mean() else np.nan,'ci95_low':diff-crit*se,'ci95_high':diff+crit*se,'p_value':p,'n_treatment':len(x),'n_control':len(z)})
    a.to_csv(ROOT/'reports/assigned_user_outcomes.csv',index=False); res=pd.DataFrame(rows); res.to_csv(ROOT/'reports/experiment_results.csv',index=False)
    # Randomisation balance: customer attributes plus pre-assignment delivered-order history.
    a['signup_date']=pd.to_datetime(a.signup_date); a['assigned_at']=pd.to_datetime(a.assigned_at).dt.tz_localize('Asia/Kolkata')
    a['signup_days_before']=(a.assigned_at.dt.tz_localize(None)-a.signup_date).dt.days
    hist=pd.read_csv(ROOT/'data/processed/cleaned_delivered_all.csv',parse_dates=['created_ist'])
    hist=hist[hist.created_ist<a.assigned_at.min()].copy()
    hist_user=hist.groupby('customer_id').agg(pre_orders=('order_id','size'),pre_gmv=('gmv','sum'))
    a=a.merge(hist_user,left_on='customer_id',right_index=True,how='left').fillna({'pre_orders':0,'pre_gmv':0})
    balance=[]
    for col in ['signup_days_before','pre_orders','pre_gmv']:
        t=a[a.treatment][col].astype(float); c=a[~a.treatment][col].astype(float)
        pooled=np.sqrt((t.var(ddof=1)+c.var(ddof=1))/2); smd=(t.mean()-c.mean())/pooled if pooled else 0
        p=stats.ttest_ind(t,c,equal_var=False).pvalue
        balance.append({'variable':col,'treatment_mean':t.mean(),'control_mean':c.mean(),'smd':smd,'p_value':p,'method':'Welch t-test; |SMD|<0.10 indicates small standardized imbalance'})
    city=pd.crosstab(a.city,a.treatment); chi,p,_,_=stats.chi2_contingency(city)
    balance.append({'variable':'city_distribution','treatment_mean':np.nan,'control_mean':np.nan,'smd':np.nan,'p_value':p,'method':'Chi-square test of assigned group vs customer city'})
    pd.DataFrame(balance).to_csv(ROOT/'reports/randomisation_checks.csv',index=False)
    # Weekly counts divided by full group assignment totals; zeros are implicit in denominator.
    s['week']=s.created_ist.dt.strftime('%G-W%V')
    weeks=sorted(s[s.band.eq('Night')].week.unique())
    sg=s[s.band.eq('Night')][['customer_id','week']].merge(a[['customer_id','experiment_group']],on='customer_id',how='left')
    counts=sg.groupby(['week','experiment_group']).size().rename('night_orders').reset_index()
    grid=pd.MultiIndex.from_product([weeks,a.experiment_group.unique()],names=['week','experiment_group']).to_frame(index=False)
    weekly=grid.merge(counts,on=['week','experiment_group'],how='left').fillna({'night_orders':0})
    group_n=a.groupby('experiment_group').customer_id.count().to_dict(); weekly['assigned_users']=weekly.experiment_group.map(group_n); weekly['night_orders_per_user']=weekly.night_orders/weekly.assigned_users; weekly=weekly.rename(columns={'experiment_group':'group'})
    weekly.to_csv(ROOT/'reports/weekly_experiment.csv',index=False)
    return res
if __name__=='__main__': print(run().to_string(index=False))
