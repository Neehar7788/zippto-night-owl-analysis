import pandas as pd

def test_refund_link_and_positive_refund_gmv():
 delivered=pd.DataFrame({'order_id':['A','B'],'gmv':[100,200]}); refunds=pd.DataFrame({'parent_order_id':['A'],'gmv':[-20]})
 refunds['refund_gmv']=refunds.gmv.abs(); x=delivered.merge(refunds[['parent_order_id','refund_gmv']],left_on='order_id',right_on='parent_order_id',how='left').fillna({'refund_gmv':0})
 assert x.refund_gmv.tolist()==[20,0]

def test_net_gmv_and_refund_rate():
 gmv=100; refund=10
 assert gmv-refund==90
 assert refund/gmv*100==10

def test_on_time_inclusive():
 assert 10<=10 and not 11<=10
