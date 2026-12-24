def test_margin_formula_components():
 gmv,discount,refund,goods_margin,delivery,rider,packaging,store=500,20,10,.22,15,58,7,70
 revenue=goods_margin*(gmv-discount-refund)+delivery
 cm=revenue-rider-packaging-store
 assert revenue==118.4
 assert abs(cm-(-16.6))<1e-9

def test_zero_order_store_night_cost_reconciliation():
 total=1000; order_alloc=800; zero_order=200
 assert total-order_alloc-zero_order==0
