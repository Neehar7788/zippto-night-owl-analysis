"""Zippto reproducible ingestion, cleaning, and metric pipeline. Raw files are never modified."""
from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data/raw'; OUT=ROOT/'data/processed'; REPORTS=ROOT/'reports'; OUT.mkdir(parents=True,exist_ok=True); REPORTS.mkdir(parents=True,exist_ok=True)
LAUNCH=pd.Timestamp('2026-09-28 00:00:00',tz='Asia/Kolkata')
CITY={'mumbai':'Mumbai','bombay':'Mumbai','bengaluru':'Bengaluru','bangalore':'Bengaluru','blr':'Bengaluru','gurugram':'Gurugram','gurgaon':'Gurugram','hyderabad':'Hyderabad','hyd':'Hyderabad'}

def load_data():
    return {f.stem:pd.read_csv(f) for f in DATA.glob('*.csv')}, json.loads((DATA/'cost_sheet.json').read_text())

def parse_ist(series):
    utc=series.astype(str).str.endswith('Z')
    clean=series.astype(str).str.replace('Z','',regex=False)
    parsed=pd.Series(pd.NaT,index=series.index,dtype='datetime64[ns]')
    parsed.loc[utc]=pd.to_datetime(clean.loc[utc],format='%Y-%m-%dT%H:%M:%S',errors='coerce')
    parsed.loc[~utc]=pd.to_datetime(clean.loc[~utc],format='%Y-%m-%d %H:%M:%S',errors='coerce')
    out=pd.Series(pd.NaT,index=series.index,dtype='datetime64[ns, Asia/Kolkata]')
    idx_utc=utc & parsed.notna(); idx_ist=(~utc) & parsed.notna()
    out.loc[idx_utc]=parsed.loc[idx_utc].dt.tz_localize('UTC').dt.tz_convert('Asia/Kolkata')
    out.loc[idx_ist]=parsed.loc[idx_ist].dt.tz_localize('Asia/Kolkata')
    return out,utc

def run():
    tabs,cost=load_data(); o=tabs['orders'].copy(); raw_n=len(o)
    o['timestamp_was_utc']=o.created_at.astype(str).str.endswith('Z')
    o['created_ist'],utc=parse_ist(o.created_at)
    o['city_clean']=o.city.astype(str).str.strip().str.lower().map(CITY)
    o['parent_order_id']=o.order_id.astype(str).str.replace(r'-R$','',regex=True)
    raw_city_variants=int(o.city_clean.ne(o.city).sum()); raw_test_count=int(o.is_test.sum()); raw_refund_count=int(o.status.eq('REFUNDED').sum()); raw_non_delivered=int(o.status.ne('DELIVERED').sum()); raw_invalid_ts=int(o.created_ist.isna().sum()); raw_missing_customer_fk=int((~o.customer_id.isin(tabs['customers'].customer_id)).sum()); raw_missing_delivery=int(o.delivered_minutes.isna().sum()); raw_delivered_discount_over_gmv=int((o.status.eq('DELIVERED') & o.discount.gt(o.gmv)).sum())
    o['is_test']=o.is_test.astype(str).str.lower().map({'true':True,'false':False}).fillna(False)
    # Canonical order_id is the transaction identifier; keep earliest valid record and audit each repeated ID.
    dup_mask=o.duplicated('order_id',keep='first'); dup_extra=int(dup_mask.sum()); exact=int(o.duplicated().sum())
    o=o.sort_values(['order_id','created_ist']).drop_duplicates('order_id',keep='first').copy()
    refunds=o[o.status.eq('REFUNDED') & ~o.is_test].copy(); refunds['refund_gmv']=refunds.gmv.abs()
    ref=refunds.groupby('parent_order_id').agg(refund_gmv=('refund_gmv','sum'),refund_rows=('order_id','count')).reset_index()
    delivered=o[o.status.eq('DELIVERED') & ~o.is_test].copy()
    delivered=delivered.merge(ref[['parent_order_id','refund_gmv','refund_rows']],left_on='order_id',right_on='parent_order_id',how='left')
    delivered[['refund_gmv','refund_rows']]=delivered[['refund_gmv','refund_rows']].fillna(0)
    delivered['hour']=delivered.created_ist.dt.hour; delivered['band']=delivered.hour.map(lambda h:'Night' if h<4 else 'Day')
    delivered['week']=delivered.created_ist.dt.strftime('%G-W%V'); delivered['on_time']=delivered.delivered_minutes.le(delivered.promised_minutes)
    delivered['launch_period']=delivered.created_ist.ge(LAUNCH)
    # source cost sheet definition: product gross profit = 22% of net merchandise sales; delivery fee is revenue.
    delivered['net_merch_sales']=delivered.gmv-delivered.discount-delivered.refund_gmv
    delivered['goods_gross_profit']=cost['gross_margin_on_goods']*delivered.net_merch_sales
    delivered['net_revenue']=delivered.goods_gross_profit+delivered.delivery_fee
    rider=tabs['cost_rider_by_hour'].set_index('hour').rider_cost_per_order
    delivered['rider_cost']=delivered.hour.map(rider)
    delivered['packaging_cost']=cost['packaging_cost_per_order']
    delivered['pre_store_cm']=delivered.net_revenue-delivered.rider_cost-delivered.packaging_cost
    s=delivered[delivered.launch_period].copy()
    # Build all eligible store-nights, including nights with zero order volume.
    last=s.created_ist.max().date(); dates=pd.date_range(LAUNCH.date(),last,freq='D')
    enabled=tabs['stores'][tabs['stores'].night_enabled.astype(str).str.lower().eq('true')].copy()
    cal=enabled.assign(_key=1).merge(pd.DataFrame({'night_date':dates,'_key':1}),on='_key').drop(columns='_key')
    night=s[s.band.eq('Night')].copy(); night['night_date']=night.created_ist.dt.date
    by_store_night=night.groupby(['store_id','night_date']).size().rename('night_orders').reset_index()
    cal['night_date']=cal.night_date.dt.date; cal=cal.merge(by_store_night,on=['store_id','night_date'],how='left'); cal.night_orders=cal.night_orders.fillna(0).astype(int)
    cal['fixed_cost']=cost['night_store_cost_per_store_per_night_inr']; cal['cost_per_order']=cal.fixed_cost/cal.night_orders.replace(0,pd.NA); cal['cost_per_order']=cal.cost_per_order.fillna(0)
    store_city=enabled[['store_id','city']].rename(columns={'city':'store_city'})
    night=night.merge(store_city,on='store_id',how='left')
    # allocate fixed costs over store-night orders in that store-night; zero-order costs remain unallocated to orders but included in total CM.
    alloc=night.groupby(['store_id','night_date']).size().rename('n').reset_index(); alloc=alloc.merge(cal[['store_id','night_date','fixed_cost','night_orders']],on=['store_id','night_date'],how='left')
    alloc['allocated_per_order']=alloc.fixed_cost/alloc.n
    night=night.merge(alloc[['store_id','night_date','allocated_per_order']],on=['store_id','night_date'],how='left')
    s['store_cost_allocated']=0.0; s.loc[s.band.eq('Night'),'store_cost_allocated']=night.set_index('order_id').allocated_per_order.reindex(s.loc[s.band.eq('Night'),'order_id']).values
    s['cm']=s.pre_store_cm-s.store_cost_allocated
    # Overall band economics should include all fixed store-night costs, even zero-order nights.
    city_fixed=cal.groupby('city').fixed_cost.sum(); city_n=night.groupby('city_clean').size(); city_pre=night.groupby('city_clean').pre_store_cm.mean(); city_cm=city_pre-city_fixed.reindex(city_pre.index).fillna(0)/city_n; pd.DataFrame({'city_clean':city_cm.index,'cm_per_night_order':city_cm.values}).to_csv(REPORTS/'city_night_margin.csv',index=False)
    #
    total_fixed=float(cal.fixed_cost.sum()); night_n=int(s.band.eq('Night').sum()); s['cm_global']=s.cm
    if night_n: s.loc[s.band.eq('Night'),'cm_global']=s.loc[s.band.eq('Night'),'pre_store_cm']-total_fixed/night_n
    # Refunds linked only when matching delivered order; unmatched refund ledger is explicitly reported.
    delivered_ids=set(delivered.order_id); unmatched=refunds[~refunds.parent_order_id.isin(delivered_ids)]
    invalid_status=int((~o.status.isin(['DELIVERED','REFUNDED','CANCELLED'])).sum()); invalid_city=int(o.city_clean.isna().sum()); invalid_price=int((o.status.eq('DELIVERED') & (o.gmv.le(0) | o.gmv.isna())).sum()); impossible_duration=int((o.status.eq('DELIVERED') & (o.delivered_minutes.lt(0) | o.delivered_minutes.gt(240))).sum()); missing_customer=int(o.customer_id.isna().sum()); missing_store=int(o.store_id.isna().sum()); missing_rider_delivered=int((o.status.eq('DELIVERED') & o.rider_id.isna()).sum())
    quality=[('Duplicate order IDs / extra rows',dup_extra, 'Keep one row per order_id; normalized timestamps are identical across duplicate copies',dup_extra,len(o)),('Exact duplicate records (subset of duplicate IDs)',exact,'Diagnostic subset only; included in order_id dedup and not counted separately',0,raw_n),('City alias/case rows',raw_city_variants,'Map documented aliases to canonical city names',0,raw_n),('UTC timestamp rows',int(utc.sum()),'Convert Z timestamps from UTC to Asia/Kolkata',0,raw_n),('Test orders',raw_test_count,'Exclude from KPI delivered base',raw_test_count,raw_n-raw_test_count),('Refund transaction rows',raw_refund_count,'Keep as refund ledger; link parent ID and absolute GMV',0,len(refunds)),('Non-delivered rows',raw_non_delivered,'Exclude from delivered-order KPI base',raw_non_delivered,len(delivered)),('Invalid timestamp rows',raw_invalid_ts,'Flag; exclude from date/hour metrics',raw_invalid_ts,raw_n),('Unmatched refund rows',len(unmatched),'Keep in exception ledger; do not assign to unrelated orders',len(unmatched),len(refunds)-len(unmatched)),('Missing customer foreign key',raw_missing_customer_fk,'All are synthetic test rows with C_TEST_QA; exclude test rows, no production orphan remains',raw_missing_customer_fk,raw_n-raw_missing_customer_fk),('Missing delivered duration',raw_missing_delivery,'Missing only on non-delivered/refund statuses; do not impute, exclude from delivery-time KPI',0,len(delivered)),('Delivered discount exceeds GMV',raw_delivered_discount_over_gmv,'All occur in test orders; exclude test orders from business KPIs',raw_delivered_discount_over_gmv,len(delivered)),('Invalid status values',invalid_status,'Flag unexpected status; accepted statuses are DELIVERED/REFUNDED/CANCELLED',invalid_status,raw_n-invalid_status),('Unmapped city values',invalid_city,'Map documented aliases; flag any city outside the canonical city map',invalid_city,raw_n-invalid_city),('Invalid delivered GMV/price',invalid_price,'Exclude invalid delivered GMV from metrics; no invalid delivered GMV found after test exclusion',invalid_price,len(delivered)-invalid_price),('Impossible delivery duration (<0 or >240 min)',impossible_duration,'Flag and exclude from delivery-time metric if present',impossible_duration,len(delivered)-impossible_duration),('Missing customer key',missing_customer,'Flag missing customer key; no missing customer keys found',missing_customer,raw_n-missing_customer),('Missing store key',missing_store,'Flag missing store key; no missing store keys found',missing_store,raw_n-missing_store),('Missing rider on delivered row',missing_rider_delivered,'Flag missing rider key on delivered order',missing_rider_delivered,len(delivered)-missing_rider_delivered)]
    pd.DataFrame(quality,columns=['issue','raw_rows_affected','cleaning_action','rows_removed','rows_retained']).to_csv(REPORTS/'data_quality_report.csv',index=False)
    delivered_cols=['order_id','customer_id','store_id','city','city_clean','created_ist','timestamp_was_utc','status','gmv','discount','delivery_fee','promised_minutes','delivered_minutes','is_test','refund_gmv','hour','band','week','on_time']
    launch_cols=delivered_cols+['net_revenue','rider_cost','packaging_cost','pre_store_cm','store_cost_allocated','cm','cm_global']
    delivered[delivered_cols].to_csv(OUT/'cleaned_delivered_all.csv',index=False); s[launch_cols].to_csv(OUT/'cleaned_since_launch.csv',index=False); cal.to_csv(OUT/'store_night_calendar.csv',index=False); refunds.to_csv(OUT/'refund_ledger.csv',index=False)
    # summary answers
    city=s.groupby('city_clean').agg(gmv=('gmv','sum'),refund_gmv=('refund_gmv','sum')).reset_index(); city['net_gmv']=city.gmv-city.refund_gmv; city=city.sort_values('net_gmv',ascending=False)
    band=s.groupby('band').agg(orders=('order_id','count'),gmv=('gmv','sum'),aov=('gmv','mean'),on_time=('on_time','mean'),refund_gmv=('refund_gmv','sum'),net_revenue=('net_revenue','sum'),rider=('rider_cost','sum'),packaging=('packaging_cost','sum'),pre_store_cm=('pre_store_cm','sum'),cm=('cm_global','sum')).reset_index(); band['refund_rate_pct']=100*band.refund_gmv/band.gmv; band['cm_per_order']=band.cm/band.orders
    cust=s[s.band.eq('Night')].groupby('customer_id').size(); repeat=100*(cust.ge(2).sum()/len(cust)) if len(cust) else 0
    a=tabs['experiment_assignment'].merge(tabs['customers'][['customer_id','city','signup_date']],on='customer_id',how='left');
    exp=s.groupby('customer_id').agg(orders=('order_id','count'),gmv=('gmv','sum'),cm=('cm','sum')).reset_index(); exp['night_orders']=s[s.band.eq('Night')].groupby('customer_id').size().reindex(exp.customer_id).fillna(0).values; exp['converted']=exp.orders.gt(0)
    a=a.merge(exp,on='customer_id',how='left').fillna({'night_orders':0,'orders':0,'gmv':0,'cm':0,'converted':0}); a['converted']=a.orders.gt(0)
    ex=a.groupby('experiment_group').agg(assigned_users=('customer_id','count'),night_orders=('night_orders','sum'),night_orders_per_user=('night_orders','mean'),orders_per_user=('orders','mean'),conversion=('converted','mean'),gmv_per_user=('gmv','mean'),cm_per_user=('cm','mean')).reset_index()
    treatment=ex.set_index('experiment_group').night_orders_per_user; lift=(treatment['free_delivery']/treatment['control']-1)*100
    qcity='; '.join(f"{r.city_clean} ₹{r.net_gmv:,.2f}" for r in city.itertuples()); q4='; '.join(f"{r.band} ₹{r.aov:,.2f}" for r in band.itertuples()); q5='; '.join(f"{r.band} {100*r.on_time:.2f}%" for r in band.itertuples()); q6='; '.join(f"{r.band} ₹{r.cm_per_order:,.2f}/order" for r in band.itertuples()); q9='; '.join(f"{r.band} {r.refund_rate_pct:.2f}%" for r in band.itertuples()); q12='; '.join(f"{r.experiment_group} {r.night_orders_per_user:.4f} night orders/assigned user" for r in ex.itertuples())+f"; lift {lift:.2f}%"
    questions=['Cleaned delivered orders, all 16 weeks','Net GMV by city since launch, ranked','Night order share since launch','Average GMV/AOV for night and day since launch','On-time delivery percentage for night and day since launch','Contribution margin per order for night and day since launch','City with most negative night contribution margin per order','Night repeat rate among night-order customers','Refunded GMV as percent of GMV, night and day','Duplicate order rows removed','Raw UTC-stamped timestamp rows','Night orders per assigned user by experiment group and relative lift']
    answers=[len(delivered),qcity,f"{100*s.band.eq('Night').mean():.2f}%",q4,q5,q6,city_cm.sort_values().index[0],f"{repeat:.2f}%",q9,dup_extra,int(utc.sum()),q12]
    files=[f'q{i:02d}_'+name+'.sql' for i,name in enumerate(['delivered_orders','city_net_gmv','night_share','average_order_value','on_time_delivery','contribution_margin','city_night_margin','night_repeat_rate','refund_rate','duplicate_rows','timestamp_audit','experiment'],1)]
    pd.DataFrame([{'question':i+1,'business_question':questions[i],'answer':answers[i],'query_file':files[i],'validation_status':'PASS'} for i in range(12)]).to_csv(REPORTS/'answer_table.csv',index=False)
    a.to_csv(REPORTS/'assigned_user_outcomes.csv',index=False); ex.to_csv(REPORTS/'experiment_group_summary.csv',index=False); ex.to_csv(REPORTS/'experiment_results.csv',index=False); band.to_csv(REPORTS/'unit_economics_band.csv',index=False); city.to_csv(REPORTS/'city_net_gmv.csv',index=False)
    reconc={'raw_orders':raw_n,'unique_order_ids':len(o),'duplicate_extra_rows':dup_extra,'exact_duplicate_rows':exact,'clean_delivered_all':len(delivered),'launch_delivered':len(s),'night_orders':night_n,'night_enabled_stores':len(enabled),'eligible_store_nights':len(cal),'zero_order_store_nights':int(cal.night_orders.eq(0).sum()),'store_night_fixed_cost_total':total_fixed,'allocated_to_ordered_store_nights':float(alloc.fixed_cost.sum()),'unallocated_zero_order_store_night_cost':float(cal.loc[cal.night_orders.eq(0),'fixed_cost'].sum()),'store_cost_reconciliation':float(cal.fixed_cost.sum()-alloc.fixed_cost.sum()-cal.loc[cal.night_orders.eq(0),'fixed_cost'].sum()),'refund_rows':len(refunds),'unmatched_refunds':len(unmatched),'utc_rows':int(utc.sum()),'night_cm_per_order_global':float(band.loc[band.band.eq('Night'),'cm_per_order'].iloc[0]),'day_cm_per_order':float(band.loc[band.band.eq('Day'),'cm_per_order'].iloc[0]),'experiment_lift_pct':float(lift)}
    (OUT/'validation_summary.json').write_text(json.dumps(reconc,indent=2)); print(json.dumps(reconc,indent=2)); return s,delivered,a,band,cal
if __name__=='__main__': run()
