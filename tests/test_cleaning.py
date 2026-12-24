import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from cleaning import parse_ist

def test_timezone_conversion_midnight():
 x=pd.Series(['2026-09-27T18:30:00Z','2026-09-28 00:00:00'])
 y,u=parse_ist(x)
 assert y.iloc[0]==pd.Timestamp('2026-09-28 00:00:00',tz='Asia/Kolkata')
 assert y.iloc[1]==pd.Timestamp('2026-09-28 00:00:00',tz='Asia/Kolkata')
 assert u.tolist()==[True,False]

def test_order_id_dedup_rule():
 df=pd.DataFrame({'order_id':['A','A','B'],'value':[1,1,2]})
 assert len(df.drop_duplicates('order_id',keep='first'))==2
 assert df.order_id.duplicated().sum()==1

def test_night_boundary():
 h=pd.Series([0,3,4,23]); night=h.lt(4)
 assert night.tolist()==[True,True,False,False]
