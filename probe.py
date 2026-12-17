"""Opt-in minimal model checks. Never prints credentials or raw responses."""
import os,sys,argparse
import assignments,institute,budget
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--send',action='store_true')
    ap.add_argument('--members',default='0')
    args=ap.parse_args()
    ids=list(dict.fromkeys(map(int,args.members.split(','))))
    if not set(ids)<=set(range(11)):ap.error('Choose 0 for chair and 1–10 for members.')
    if args.send:budget.require(len(ids))
    failed=False
    for i in ids:
        model=assignments.choose(i,'seminar') if i else os.getenv('RENAISSANCE_MODEL')
        route='dedicated' if i and os.getenv(f'RENAISSANCE_URL_{i}') else 'default'
        print(i,route,model or 'model missing')
        if not model: failed=True
        elif args.send:
            try:
                result=institute.call(model,'Answer with one integer only.','Compute 19 + 23.',member=i)
                ok=result=='42'
                print('Expected answer received.' if ok else 'Connected, unexpected response format or value.')
                failed|=not ok
            except Exception as e:
                print('Check failed.',type(e).__name__)
                failed=True
    return int(failed)
if __name__=='__main__':sys.exit(main())
