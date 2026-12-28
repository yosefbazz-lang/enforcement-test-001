import json,sys
def check(pr,board):
    if pr.get('draft'): return 'draft'
    if not pr.get('ci_green'): return 'ci-not-green'
    for key,who in [('delta_verdict_id','Delta'),('gamma_release_id','Gamma')]:
        ok=False
        for c in board:
            if str(c.get('id'))==str(pr.get(key)) and who in c.get('body','') and pr['head_sha'][:8] in c.get('body','') and 'עבר' in c.get('body','') and 'לא עבר' not in c.get('body',''): ok=True
        if not ok: return 'missing-'+key
    return None
if __name__=='__main__':
    pr=json.load(open(sys.argv[1])); board=json.load(open(sys.argv[2])); r=check(pr,board); print(r or 'ok'); sys.exit(1 if r else 0)
