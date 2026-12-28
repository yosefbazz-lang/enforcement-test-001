import json,sys
def check(pr,board):
    if pr.get('draft'): return 'draft'
    if not pr.get('ci_green'): return 'ci-not-green'
    if pr.get('number') is None: return 'no-pr'
    for key,who in [('delta_verdict_id','Delta'),('gamma_release_id','Gamma')]:
        if pr.get('builder')==who: return 'self'
        ok=False
        for c in board:
            b=c.get('body','')
            if str(c.get('id'))==str(pr.get(key)) and b.startswith(who) and pr['head_sha'] in b and f"PR{pr['number']}" in b and 'עבר' in b and 'לא עבר' not in b: ok=True
        if not ok: return 'missing-'+key
    return None
if __name__=='__main__':
    pr=json.load(open(sys.argv[1])); board=json.load(open(sys.argv[2])); r=check(pr,board); print(r or 'ok'); sys.exit(1 if r else 0)
