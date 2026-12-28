import json,sys
def _login(c):
    u=c.get('user')
    return u.get('login') if isinstance(u,dict) else u
def check(pr,board):
    if pr.get('draft'): return 'draft'
    if not pr.get('ci_green'): return 'ci-not-green'
    if pr.get('number') is None: return 'no-pr'
    if str(pr.get('delta_verdict_id'))==str(pr.get('gamma_release_id')): return 'same-comment'
    for key,who in [('delta_verdict_id','Delta'),('gamma_release_id','Gamma')]:
        if pr.get('builder')==who: return 'self'
        allowed=pr.get(who.lower()+'_account','yosefbazz-lang')
        expected=f"{who} פסק: עבר · PR{pr['number']} · head: {pr['head_sha']}"
        ok=False
        for c in board:
            b=c.get('body','')
            first=b.splitlines()[0].strip() if b.splitlines() else ''
            if str(c.get('id'))==str(pr.get(key)) and _login(c)==allowed and first==expected:
                ok=True
        if not ok: return 'missing-'+key
    return None
if __name__=='__main__':
    pr=json.load(open(sys.argv[1])); board=json.load(open(sys.argv[2])); r=check(pr,board); print(r or 'ok'); sys.exit(1 if r else 0)
