from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parent
def run():
    s=pd.read_csv(R/'data/processed/cleaned_since_launch.csv')
    s.groupby(['city_clean','band']).agg(orders=('order_id','size'),gmv=('gmv','sum'),discount=('discount','sum'),refund=('refund_gmv','sum'),net_revenue=('net_revenue','sum'),rider=('rider_cost','sum'),packaging=('packaging_cost','sum'),cm=('cm','sum')).reset_index().to_csv(R/'reports/city_band_economics.csv',index=False)
    s.groupby(['week','band']).agg(orders=('order_id','size'),gmv=('gmv','sum'),cm=('cm','sum')).reset_index().to_csv(R/'reports/weekly_economics.csv',index=False)
    s.groupby(['hour','band']).agg(orders=('order_id','size'),gmv=('gmv','sum'),cm=('cm','sum')).reset_index().to_csv(R/'reports/hourly_economics.csv',index=False)
    cust=s.groupby('customer_id').size().rename('total_orders').to_frame(); night=s[s.band.eq('Night')].groupby('customer_id').size().rename('night_orders'); day=s[s.band.eq('Day')].groupby('customer_id').agg(day_orders=('order_id','size'),day_gmv=('gmv','sum'))
    cust=cust.join(night).join(day).fillna({'night_orders':0,'day_orders':0,'day_gmv':0}); cust['cohort']=cust.night_orders.gt(0).map({True:'Night buyer',False:'No night purchase'})
    cust.groupby('cohort').agg(customers=('total_orders','count'),day_orders_per_customer=('day_orders','mean'),day_gmv_per_customer=('day_gmv','mean'),day_order_customers=('day_orders',lambda x:int(x.gt(0).sum()))).reset_index().to_csv(R/'reports/day_cross_sell.csv',index=False)
if __name__=='__main__':run()
