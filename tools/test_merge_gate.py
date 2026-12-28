import sys; sys.path.insert(0,'tools')
from merge_gate_check import check
pr={'number':1,'draft':False,'ci_green':True,'head_sha':'abcdef123456','delta_verdict_id':1,'gamma_release_id':2,'builder':'Claude'}
board=[{'id':1,'body':'Delta PR1 abcdef123456 עבר'},{'id':2,'body':'Gamma PR1 abcdef123456 עבר'}]
assert check(pr,board) is None
for bad in [{**pr,'delta_verdict_id':9},{**pr,'ci_green':False},{**pr,'gamma_release_id':9},{**pr,'builder':'Delta'},{**pr,'draft':True},{**pr,'number':2}]:
    assert check(bad,board),bad
assert check(pr,[{'id':1,'body':'x Delta PR1 abcdef123456 עבר'},{'id':2,'body':'Gamma PR1 abcdef123456 עבר'}])
assert check(pr,[{'id':1,'body':'Delta PR1 abcdef12 עבר'},{'id':2,'body':'Gamma PR1 abcdef123456 עבר'}])
assert check(pr,[{'id':1,'body':'Delta PR1 abcdef123456 לא עבר'},{'id':2,'body':'Gamma PR1 abcdef123456 עבר'}])
print('10/10')
