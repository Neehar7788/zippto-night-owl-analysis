"""Four-week aggregate night-demand forecast with chronological holdout."""
import pandas as pd,numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error,mean_squared_error
from pathlib import Path
R=Path(__file__).resolve().parent
def run():
 s=pd.read_csv(R/'data/processed/cleaned_since_launch.csv',parse_dates=['created_ist']); w=s[s.band.eq('Night')].groupby(s.created_ist.dt.strftime('%G-W%V')).size().rename('night_orders').reset_index(); w['week_index']=np.arange(len(w)); train=w.iloc[:-2]; test=w.iloc[-2:]
 # benchmark: training mean; trend: linear regression on chronological week index
 pred_base=np.repeat(train.night_orders.mean(),len(test)); m=LinearRegression().fit(train[['week_index']],train.night_orders); pred_trend=m.predict(test[['week_index']]);
 scores=pd.DataFrame([{'model':'training_mean','MAE':mean_absolute_error(test.night_orders,pred_base),'RMSE':mean_squared_error(test.night_orders,pred_base)**.5},{'model':'linear_trend','MAE':mean_absolute_error(test.night_orders,pred_trend),'RMSE':mean_squared_error(test.night_orders,pred_trend)**.5}]); best='linear_trend' if scores.loc[1,'RMSE']<scores.loc[0,'RMSE'] else 'training_mean'; residuals=train.night_orders-(m.predict(train[['week_index']]) if best=='linear_trend' else train.night_orders.mean()); sd=float(residuals.std(ddof=1)) if len(residuals)>1 else float(train.night_orders.std(ddof=1));
 future=pd.DataFrame({'week_index':np.arange(len(w),len(w)+4)}); forecast=m.predict(future[['week_index']]) if best=='linear_trend' else np.repeat(train.night_orders.mean(),4); future['forecast_night_orders']=np.maximum(0,forecast); future['lower_95']=np.maximum(0,future.forecast_night_orders-1.96*sd); future['upper_95']=future.forecast_night_orders+1.96*sd; future['model']=best
 w.to_csv(R/'reports/night_demand_history.csv',index=False); scores.to_csv(R/'reports/forecast_model_comparison.csv',index=False); future.to_csv(R/'reports/night_demand_forecast_4w.csv',index=False); print(scores.to_string(index=False)); print(future.to_string(index=False))
if __name__=='__main__':run()
