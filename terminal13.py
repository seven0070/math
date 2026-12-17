"""Individual simulated blackboard terminals."""
import argparse,base64,json,os,sys
from pathlib import Path
import institute,assignments,budget,questions12
ROOT=Path(__file__).resolve().parent
WORK=[
['6 vertices × 5 neighbours each','6 × 5 = 30 entries','Remove edge AB from both lists','30 − 1 − 1 = 28 entries'],
['One test can rule out just one box.','After four misses, two boxes remain.','A fifth test distinguishes the two.','Worst case = 5 tests'],
['Read 1, 1, 0, 0, 0, 1, 1','s ← (2s + bit) mod 7','0 → 1 → 3 → 6 → 5 → 3 → 0 → 1','Check  99 = 14 × 7 + 1'],
['Group sums by the number of threes.','No 3 → use 0, 1, 2 or 3 twos','One 3 → use 0 or 1 two. Two 3s → one sum.','Fill with ones.  4 + 2 + 1 = 7'],
['Fix the first color. Track same and different.','(s, d) → (d, 2s + d)','(1,0) → (0,2) → (2,2) → (2,6) → (6,10) → (10,22)','Close the cycle with a different color.  3 × 22 = 66'],
['A → B   +   pause   +   B → A','18 − 4 = 14 time units','Each trip takes (14 − 2) / 2 = 6','Arrival at B = 4 + 6 = 10'],
['f(6 + h) − f(6) = (6 + h)³ − 216 − 2h','= 106h + 18h² + h³','Divide by h ≠ 0 → 106 + 18h + h²','As h → 0, the limit is 106'],
['4x = 2 + 12k for some integer k','Reduce both sides modulo 4.','0 ≡ 2 (mod 4) is impossible.','Number of solutions = 0'],
['Degrees after deletion → 4, 4, 5, 5, 5, 5','Four odd vertices need four trail ends.','Pair the odds. Add two temporary edges.','Cut the Euler tour there → 2 trails'],
['Allow empty boxes first → 3⁶ = 729','Choose a missing box → subtract 3 × 2⁶','All in one box? Counted out twice. Add 3.','729 − 192 + 3 = 540']]
def ask(i,question,notes):
    if type(i)!=int or not 1<=i<=10 or type(question)!=str or not 0<len(question.strip())<=2000 or type(notes)!=str or len(notes)>4000:
        raise ValueError('Check the member, question and board length.')
    model=assignments.choose(i,'seminar')
    if not model:raise ValueError('Configure a seminar model for this member first.')
    budget.require(1)
    system=institute.RULES+'\n'+institute.profiles()[i]+'\nGive a concise public worked example in 2 to 6 short plain text lines. Show equations, intermediate results and a check. Label uncertainty. Do not use Markdown.'
    raw=institute.call(model,system,json.dumps(dict(question=question,board=notes)),member=i)
    return dict(model=model,lines=[s.strip() for s in raw[:1800].splitlines() if s.strip()][:12])
def render(token=''):
    people=[]
    for i,p in institute.profiles().items():
        name,role=p.splitlines()[:2]
        people.append(dict(name=name,role=role,question=questions12.question(i,1)['question'],steps=WORK[i-1],model=assignments.choose(i,'seminar') if token else None))
    data=json.dumps(dict(team=people,token=token),ensure_ascii=False).replace('<','\\u003c')
    return (ROOT/'chalk.template').read_text(encoding='utf8').replace('FONT_BYTES',base64.b64encode((ROOT/'Caveat_400Regular.ttf').read_bytes()).decode()).replace('FONT_LICENSE',(ROOT/'OFL.txt').read_text()).replace('ROOM_DATA',data)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('member',type=int,choices=range(1,11))
    a=ap.parse_args()
    i=a.member
    path=Path(os.getenv('RENAISSANCE_HOME',Path.home()/'RenaissanceJournal'))/'boards'/f'{i:02}.txt'
    path.parent.mkdir(parents=True,exist_ok=True)
    print(institute.profiles()[i].splitlines()[0],'· simulation ·',path)
    print('Type a note, /example, /show, /send QUESTION (one model call with recent notes), /quit')
    while True:
        try:s=input(f'{i:02} > ').strip()
        except (EOFError,KeyboardInterrupt):break
        if s=='/quit':break
        if s=='/show':
            print(path.read_text(encoding='utf8') if path.exists() else 'Empty board')
            continue
        if not s:continue
        if s=='/example':s='[Scripted] '+questions12.question(i,1)['question']+'\n'+'\n'.join(WORK[i-1])
        elif s.startswith('/send '):
            try:r=ask(i,s[6:],path.read_text(encoding='utf8')[-4000:] if path.exists() else '')
            except (OSError,ValueError,KeyError,IndexError,TypeError) as err:
                print('Stopped',err);continue
            s='[Question] '+s[6:]+'\n[Model '+r['model']+']\n'+'\n'.join(r['lines'])
        else:s='[Manual] '+s
        print(s)
        with path.open('a',encoding='utf8') as f:f.write(s+'\n')
if __name__=='__main__':main()
