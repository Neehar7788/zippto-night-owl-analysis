"""Generate reproducible Markdown and PDF executive reports from computed outputs."""
import pandas as pd,json
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
R=Path(__file__).resolve().parent; rep=R/'reports'; v=json.loads((R/'data/processed/validation_summary.json').read_text()); band=pd.read_csv(rep/'unit_economics_band.csv'); city=pd.read_csv(rep/'city_net_gmv.csv'); exp=pd.read_csv(rep/'experiment_results.csv'); q=pd.read_csv(rep/'answer_table.csv');
night=band[band.band.eq('Night')].iloc[0]; day=band[band.band.eq('Day')].iloc[0]; e=exp.set_index('metric'); lift=v['experiment_lift_pct']; quality=pd.read_csv(rep/'data_quality_report.csv'); citynight=pd.read_csv(rep/'city_night_margin.csv').sort_values('cm_per_night_order'); night_cm_str=f'-₹{abs(night.cm_per_order):,.2f}' if night.cm_per_order<0 else f'₹{night.cm_per_order:,.2f}'; day_cm_str=f'₹{day.cm_per_order:,.2f}'; quality_md='\n'.join(f"| {r.issue} | {int(r.raw_rows_affected):,} | {r.cleaning_action} | {int(r.rows_removed):,} | {int(r.rows_retained):,} |" for r in quality.itertuples()); city_md='\n'.join(f"| {r.city_clean} | ₹{r.cm_per_night_order:,.2f} |" for r in citynight.itertuples())
answers=[]
for _,r in q.iterrows(): answers.append(f"| {int(r.question)} | {r.answer} | `{r.query_file}` | {r.validation_status} |")
md=f'''# Zippto Night Owl — Final Analytics Report

## Executive summary

**Recommendation: do not expand blanket free night delivery yet; retain a targeted pilot and test basket thresholds, price and city-level operating density.** Night CM is {night_cm_str}/order after deducting ₹{v['store_night_fixed_cost_total']:,.0f} in store-night costs. Day CM is ₹{day.cm_per_order:,.2f}/order. The randomized free-delivery treatment increases night orders per assigned user by {lift:.2f}% but decreases contribution per assigned user by ₹{abs(e.loc['cm','difference']):,.2f} (p={e.loc['cm','p_value']:.3g}).

## Dataset and cleaning

- Raw order transaction rows: {v['raw_orders']:,}
- Unique order IDs: {v['unique_order_ids']:,}
- Duplicate extra rows removed: {v['duplicate_extra_rows']:,} (of these, {v['exact_duplicate_rows']:,} were exact duplicate rows)
- Cleaned delivered, non-test orders over all 16 weeks: {v['clean_delivered_all']:,}
- Delivered orders since launch: {v['launch_delivered']:,}; night orders: {v['night_orders']:,}
- UTC-stamped raw rows: {v['utc_rows']:,}; all converted to Asia/Kolkata before day/night/launch classification
- Refund rows: {v['refund_rows']:,}; unmatched refund rows: {v['unmatched_refunds']:,}
- City aliases normalized to Mumbai, Bengaluru, Gurugram and Hyderabad; refund transactions remain a separate ledger and are linked by parent order ID.
- Test orders excluded. Status and timestamp exceptions are logged in `data_quality_report.csv`.

| Quality issue | Raw rows affected | Fix | Rows removed | Rows retained |
|---|---:|---|---:|---:|
{quality_md}

## Twelve business answers

| # | Actual answer | SQL | Validation |
|---|---|---|---|
{chr(10).join(answers)}

## Unit economics

Cost sheet specifies product gross profit = 22% × (GMV − discount) and delivery fee as revenue. The repaired implementation also reduces net merchandise sales by linked refunded GMV, once, before applying the documented goods margin. It then subtracts rider cost by order hour and ₹7 packaging per order. Store-night costs are ₹2,300 per enabled store per eligible night, across 16 enabled stores and {v['eligible_store_nights']} eligible store-nights, including zero-order nights.

| Band | Orders | Net revenue/order | CM/order |
|---|---:|---:|---:|
| Night | {int(night.orders):,} | ₹{night.net_revenue/night.orders:,.2f} | **{night_cm_str}** |
| Day | {int(day.orders):,} | ₹{day.net_revenue/day.orders:,.2f} | **{day_cm_str}** |

### City night margin/order

| City | CM per night order |
|---|---:|
{city_md}

Fixed store cost reconciliation: total ₹{v['store_night_fixed_cost_total']:,.0f}; allocated to store-nights with orders ₹{v['allocated_to_ordered_store_nights']:,.0f}; zero-order night cost ₹{v['unallocated_zero_order_store_night_cost']:,.0f}; reconciliation difference ₹{v['store_cost_reconciliation']:,.2f}. Calendar includes {v['eligible_store_nights']} enabled store-nights and {v['zero_order_store_nights']} zero-order store-nights. This dataset shows no zero-order store-nights in the defined calendar; the pipeline nonetheless explicitly creates and reconciles them.

## Experiment

Assignment-level intention-to-treat uses all assigned customers as denominator, including zero-order users. Treatment and control counts are {int(e.loc['night_orders','n_treatment']):,} and {int(e.loc['night_orders','n_control']):,}. Results, 95% Welch t intervals and p-values are in `experiment_results.csv`; conversion uses a two-proportion z-test and normal 95% difference interval; continuous outcomes use user-level Welch t intervals/tests. AOV is per-customer average basket among purchasers only (zero-order users are not defined for AOV); other metrics retain all assigned users including zero-order users.

| Outcome | Free delivery mean | Control mean | Difference | 95% CI | p-value |
|---|---:|---:|---:|---:|---:|
{chr(10).join([f"| {r.metric} | {r.treatment_mean:.4f} | {r.control_mean:.4f} | {r.difference:.4f} | [{r.ci95_low:.4f}, {r.ci95_high:.4f}] | {r.p_value:.3g} |" for r in exp.itertuples()])}

Night order rate lift is **{lift:.2f}%**. Weekly assigned-user rates are in `weekly_experiment.csv`. A fading final-week gap is descriptive, not proof of novelty decay or durable habit; eight weeks is too short to assert long-term retention.

## Daytime cross-selling (bonus)

Night buyers' daytime ordering is compared with customers who never ordered at night in the same launch window. This is descriptive and subject to selection bias. See `day_cross_sell.csv` for customer counts, day orders/customer and day GMV/customer.

## CFO memo

**Decision:** maintain a constrained night pilot; do not roll out blanket free delivery. Three facts: (1) night CM/order is {night_cm_str} vs day {day_cm_str}; (2) free delivery drives +{lift:.2f}% night orders per assigned user but contribution per assigned user falls by ₹{abs(e.loc['cm','difference']):,.2f}; (3) night AOV and refunds are inferior to day while on-time performance is higher. Test minimum basket thresholds, bundles and selective subsidies by city/week; set positive incremental CM per assigned user as the expansion gate. Risks: short observation window, treatment spillover/noncompliance, cost-sheet completeness and refund association assumptions.

## AI judgment and verification

AI assisted schema inspection, anomaly hypothesis generation, query drafting and report structure. Calculated metrics were rerun from raw data in pandas, materialized in SQL-ready tables and checked with 14 business-rule/reconciliation validations plus automated unit tests. A real implementation issue found during repair was the original hardcoded 56-night cost assumption; the new pipeline derives dates from launch through the observed launch-period order date and creates the store × date calendar. It also replaces the original pre-refund margin with documented net merchandise sales after linked refunds.

## Limitations

- Source cost sheet only documents goods margin, delivery revenue, rider cost, packaging and store-night cost. Other costs are not included unless supplied (payment fees, support, spoilage, marketing overhead, tax).
- Store-night operating costs are allocated evenly per eligible enabled store-night; actual demand/shift allocation may differ.
- Assignment balance and causal inference are checked with available customer city/signup attributes; no claims of perfect randomization or long-run habit are made.
- No public GitHub or hosted dashboard is claimed; those require account-side publication.
'''
(rep/'zippto_business_analysis.md').write_text(md); (R/'report.md').write_text(md)
# reportlab text PDF, split paragraphs and compact tables
styles=getSampleStyleSheet(); story=[Paragraph('Zippto Night Owl — Business Analysis',styles['Title']),Paragraph('Final report generated from reproducible pipeline',styles['Normal']),Spacer(1,12)]
for section in md.split('## ')[1:]:
 title,body=section.split('\n',1); story.append(Paragraph(title,styles['Heading2']))
 for line in body.splitlines():
  line=line.strip()
  if not line: continue
  if line.startswith('|') or line.startswith('- '):
   story.append(Paragraph(line.replace('|',' • ').replace('**','').replace('`',''),styles['BodyText']))
  else: story.append(Paragraph(line.replace('**','').replace('`',''),styles['BodyText']))
  story.append(Spacer(1,3))
SimpleDocTemplate(str(rep/'zippto_business_analysis.pdf'),pagesize=letter,title='Zippto Night Owl Business Analysis').build(story)
memo=f'''ZIPPT0 NIGHT OWL: FINANCIAL VIABILITY & GROWTH RECOMMENDATION\n\nDECISION: Keep a targeted night pilot; do not expand blanket free night delivery until incremental contribution margin turns positive.\n\nTHREE EVIDENCE POINTS\n1. Night contribution margin: ₹{night.cm_per_order:,.2f}/order after all ₹{v['store_night_fixed_cost_total']:,.0f} eligible store-night costs. Day: ₹{day.cm_per_order:,.2f}/order.\n2. Free delivery lifts night orders per assigned user by {lift:.2f}% (95% CI on treatment-control difference: [{e.loc['night_orders','ci95_low']:.4f}, {e.loc['night_orders','ci95_high']:.4f}]); however, contribution per assigned user falls ₹{abs(e.loc['cm','difference']):,.2f} (p={e.loc['cm','p_value']:.3g}).\n3. Night AOV is ₹{night.gmv/night.orders:,.2f}; refund rate {night.refund_rate_pct:.2f}%; on-time {100*night.on_time/night.orders:.2f}%. Speed is better than daytime, but basket/refund economics need improvement.\n\nACTIONS\n- Run a threshold/bundle test; compare incremental contribution per assigned user, not gross order lift alone.\n- Target by city and hour; prioritize store/rider density and price adjustments where night economics are weakest.\n- Continue with a pre-specified test horizon and weekly monitoring; expansion gate = positive incremental CM and acceptable repeat behavior.\n\nRISKS\nEight weeks cannot establish durable habit or long-term retention. Possible treatment interference, refund linkage issues and missing cost categories (payment, support, spoilage, tax, marketing) may alter full profitability. Store costs are allocated using eligible store-night count, not observed operational utilization.\n'''
(rep/'cfo_memo.md').write_text(memo)
# one-page PDF
story=[Paragraph('Zippto Night Owl: Financial Viability and Growth Recommendation',styles['Title']),Spacer(1,12),Paragraph(memo.replace('\n','<br/>'),styles['BodyText'])]; SimpleDocTemplate(str(rep/'cfo_memo.pdf'),pagesize=letter,title='Zippto CFO Memo').build(story)
print('Generated business analysis PDF and CFO memo PDF')
