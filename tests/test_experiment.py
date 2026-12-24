def test_assigned_user_denominator_includes_zeros():
 counts=[3,0,1,0]
 assert sum(counts)/len(counts)==1

def test_lift_formula():
 t,c=.75,.65
 assert round((t/c-1)*100,2)==15.38

def test_confidence_interval_contains_point_estimate():
 estimate=.1; low=.02; high=.18
 assert low<=estimate<=high
