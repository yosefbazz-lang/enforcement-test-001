import sys; sys.path.insert(0,'tools')
from merge_gate_check import check
H='a'*40
pr={'number':1,'draft':False,'ci_green':True,'head_sha':H,'delta_verdict_id':1,'gamma_release_id':2,'builder':'Claude'}
def verdict(who): return f'{who} פסק: עבר · PR1 · head: {H}'
board=[{'id':1,'user':{'login':'yosefbazz-lang'},'body':verdict('Delta')},{'id':2,'user':{'login':'yosefbazz-lang'},'body':verdict('Gamma')}]
# S0 valid
assert check(pr,board) is None
# S1 draft, S2 other head, S3 not passed
assert check({**pr,'draft':True},board)
assert check({**pr,'head_sha':'b'*40},board)
assert check(pr,[{**board[0],'body':verdict('Delta').replace('עבר','לא עבר')},board[1]])
# S4 transferred is not verdict, S5 question is not verdict
assert check(pr,[{**board[0],'body':f'Delta {H} הועבר לבדיקה'},board[1]])
assert check(pr,[{**board[0],'body':f'Delta: האם {H} עבר?'},board[1]])
# S6 stranger author, S7 Delta text is not Gamma release
assert check(pr,[{**board[0],'user':{'login':'stranger'},'body':f'Delta {H} עבר'},board[1]])
assert check(pr,[board[0],{**board[1],'body':f'Gamma? Delta {H} עבר'}])
# S8 same comment both roles, S9 builder self-approves
assert check({**pr,'gamma_release_id':1},board)
assert check({**pr,'builder':'Delta'},board)
print('10/10')
