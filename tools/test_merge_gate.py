from merge_gate_check import check
import sys; sys.path.insert(0,'tools')
pr={'draft':False,'ci_green':True,'head_sha':'abcdef123456','delta_verdict_id':1,'gamma_release_id':2}
board=[{'id':1,'body':'Delta abcdef12 עבר'},{'id':2,'body':'Gamma abcdef12 עבר'}]
assert check(pr,board) is None
assert check({**pr,'delta_verdict_id':9},board)
assert check({**pr,'ci_green':False},board)
assert check({**pr,'gamma_release_id':9},board)
print('6/6')
