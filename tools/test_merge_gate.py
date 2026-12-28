import sys; sys.path.insert(0,'tools')
from merge_gate_check import check
pr={'draft':False,'ci_green':True,'head_sha':'abcdef123456','delta_verdict_id':1,'gamma_release_id':2,'builder':'Claude'}
board=[{'id':1,'body':'Delta abcdef123456 עבר'},{'id':2,'body':'Gamma abcdef123456 עבר'}]
assert check(pr,board) is None
assert check({**pr,'delta_verdict_id':9},board)
assert check({**pr,'ci_green':False},board)
assert check({**pr,'gamma_release_id':9},board)
assert check({**pr,'builder':'Delta'},board)
assert check(pr,[{'id':1,'body':'x Delta abcdef123456 עבר'},{'id':2,'body':'Gamma abcdef123456 עבר'}])
assert check(pr,[{'id':1,'body':'Delta abcdef12 עבר'},{'id':2,'body':'Gamma abcdef123456 עבר'}])
assert check({**pr,'draft':True},board)
print('8/8')
