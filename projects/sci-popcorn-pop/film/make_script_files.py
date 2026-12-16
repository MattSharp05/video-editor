import json
d=json.load(open('research.raw.json'))
keep={'F02','F04','F05','F06','F07','F09','F10','F11','F14','F16','F17','F21','F01','F12','F18','F20','F24','F13','F22'}
for c in d['claims']:
    c['approved']=c['id'] in keep
    if c['id']=='F04': c['caveat']+=' Main session: Wu & Schwartzberg quote is from a scanned page; the second source (Hoseney summary) was opened and matches.'
d['researched']="researcher subagent + main-session fact-check, 2026-12-16 (opened: Virot 2015 full text, Hoseney 1983 summary, Missouri IPM, SciAm; the rest rests on the researcher's text match)"
json.dump(d,open('research.json','w'),indent=1,ensure_ascii=False)
L=[]
def l(id,role,text,stress,direction,ideas,claims=(),link=None,caption=None,card=None):
    r=dict(id=str(id),role=role,tone={'hook':'hook','rest':'question','payoff':'payoff'}.get(role,'explain'),text=text,caption=caption or text,stress=stress,direction=direction,ideas=ideas,claims=list(claims))
    if link:r['link']=link
    if card:r['card']=card
    L.append(r)
l(1,'hook',"This popcorn seed looks dry. But hidden water is about to blow it apart.",["hidden water"],"Quick and close, a stop after \"dry\", then land hard on \"hidden water\".",2,['F02','F10'])
l(2,'rest',"How does a little water make popcorn pop?",["little water"],"A real question: slower, lift on \"pop\", let it hang.",0)
l(3,'parts',"Open a kernel up. The outside is a hard, tight shell.",["shell"],"Two short beats; knock on \"hard\" and \"tight\".",1,['F04'])
l(4,'parts',"The middle is starch, and water hides all through it.",["water hides"],"Soft and curious, like pointing at something small.",2,['F02'])
l(5,'mechanism',"Now add heat. The water gets hotter than boiling, but it can't get out.",["can't get out"],"Brisk start, then build; hit \"can't get out\".",2,['F05','F04'],'L1')
l(6,'mechanism',"A little turns to steam, and pushes on the shell.",["pushes"],"Steady, lean your weight on \"pushes\".",1,['F05','F04'],'L2')
l(7,'mechanism',"The shell holds, like a locked lid.",["holds"],"Firm on \"holds\", lighter on the picture after it.",1,['F04'],'L3')
l(8,'mechanism',"Inside, the starch goes soft, like jelly.",["soft"],"Ease off, warm and slow on \"soft\".",1,['F09'],'L4')
l(9,'rest',"More heat, more push. How much can it take?",["more push","take"],"Two quick steps up, then slow and tense, lift at the end, hold the silence.",1,["F04"])
l(10,'evidence',"At about three hundred fifty-six degrees, it rips!",["it rips"],"Climb through the number, a tiny stop, then snap \"it rips\".",1,['F07'],caption="At about 356 degrees, it rips!")
l(11,'mechanism',"Steam puffs the starch into bubbly foam.",["bubbly foam"],"Bright and quick, a grin on \"bubbly foam\".",1,['F10'],'L5')
l(12,'evidence',"Then the starch kicks the pan like a leg, and the popcorn jumps!",["kicks","jumps"],"Like sharing a secret; punch \"kicks\", spring up on \"jumps\".",1,['F21'])
l(13,'mechanism',"The steam escapes, and the foam turns firm.",["firm"],"Let the air out on the first half, then flat and certain on \"firm\".",2,['F11'],'L6')
l(14,'limit',"But some kernels never pop. If one gets too dry, the push stays weak.",["too dry"],"Drop the energy, plain and a bit sorry for it.",2,['F17'])
l(15,'payoff',"Every pop is trapped water, in a shell that won't let go. Until it does.",["won't let go","Until it does"],"A beat before it, slow and sure; stop, then drop \"Until it does\".",1,['F04','F05'])
json.dump(dict(target_s=60,structure='unexpected-fact-cause-implication',lines=L,loops=[dict(kind='big',opens='1',closes='15'),dict(kind='mid',opens='9',closes='10',question='How much can the shell take?')]),open('pace.json','w'),indent=1,ensure_ascii=False)
ch=[('L1','heat makes the trapped water hotter than boiling',['F05','F04']),('L2','a little water turns to steam and pushes on the shell',['F05','F04']),('L3','the shell holds the pressure in',['F04']),('L4','the hot starch goes soft',['F09']),('L5','the shell rips and steam blows the starch into foam',['F10','F07']),('L6','steam leaves and the foam firms up',['F11'])]
say={'F02','F04','F05','F07','F09','F10','F11','F17','F21'}
post={'F16','F01','F12','F18','F20'}
fx=[]
for c in d['claims']:
    i=c['id']
    o='SAY' if i in say else 'POST CAPTION' if i in post else 'SHOW' if i in('F14','F22','F24') else 'CUT'
    fx.append(dict(claim=i,outcome=o,reason={'SAY':'on the chain or a stated qualification','POST CAPTION':'true, off the chain','SHOW':'the picture carries it','CUT':'not needed, or sources disagree'}[o]))
json.dump(dict(structure='unexpected-fact-cause-implication',objective="After watching, the viewer can explain why a popcorn kernel bursts and why a dried-out one doesn't.",misconception='none',chain=[dict(id=a,link=b,claims=c) for a,b,c in ch],counterfactual=[],budget=dict(seconds=60,wpm=160,words=160),facts=fx,
 analogies=[dict(name='a locked lid on a pot (pressure cooker)',card=[dict(part='locked lid',real='hull',maps=True),dict(part='steam under the lid',real='steam in the kernel',maps=True),dict(part='a cooker has a valve and is never meant to burst',real='the hull has no valve and rips',maps=False,breaks='the kernel fails, the pot does not')],decision='narration',why='Purdue and Wu & Schwartzberg use the same comparison; the next lines say where it ends (it rips)'),
 dict(name='a leg that kicks',card=[dict(part='a leg pushes on the floor',real='a nub of starch presses on the pan',maps=True),dict(part='the push lifts the body',real='the nub springs back and the popcorn jumps',maps=True),dict(part='a leg has muscles that choose to push',real='the starch is just pushed out and bounces',maps=False,breaks='nothing decides to jump')],decision='narration',why='the paper itself calls it a leg'),
 dict(name='jelly',card=[dict(part='jelly that wobbles and gives',real='softened starch',maps=True),dict(part='jelly gets runny when warm',real='starch granules lose their stiffness with heat and water',maps=True),dict(part='jelly sets when cold by gelling',real='foam sets mostly by drying and cooling',maps=False,breaks='setting is not the same process')],decision='narration',why='Quinn 2005 says jelly-like')],
 post_caption=sorted(post),check_question='Why does a dried-out kernel stay shut?'),open('plan.json','w'),indent=1,ensure_ascii=False)
f2="The water is held in the starch that fills the kernel. (F02)"; f10="Steam blows the starch up into bubbles that make a foam (F10)"
pr=L[-1]['text']
sc=lambda *a:dict(zip(('specificity','grounding','promise','honesty','sound_off','contiguity'),a))
vis=[dict(id='V1',approach='extreme-close-up',frame0='One amber kernel fills the frame on a hot steel pan, already rocking and trembling, a hairline of light on its shell.',moves='It shakes harder; on "blow it apart" the shell unzips and white foam lunges at us in slow motion.',card_place='none (captions only)'),
 dict(id='V2',approach='familiar-seen-differently',frame0='A kernel already split open like a locket, blue water glints blinking on all through the white middle.',moves='The glints shake and turn orange.',card_place='none'),
 dict(id='V3',approach='apparent-impossibility',frame0='A kernel frozen mid-burst in the air, shell pieces and foam hanging still around it.',moves='Time crawls forward, the foam creeps out.',card_place='none')]
ver=[dict(id='H1',technique='hidden-mechanism',spoken=L[0]['text'],card='HIDDEN WATER',facts=[f2,f10],promise=pr,scores=sc(2,2,2,2,1,2)),
 dict(id='H2',technique='gap-question',spoken="Why does popcorn explode, but plain dry seeds just sit there?",card='WHY POPCORN POPS',facts=["Dry kernels never build enough pressure (F17)"],promise="If one gets too dry, the push stays weak.",scores=sc(2,1,2,1,1,2)),
 dict(id='H3',technique='unusual-comparison',spoken="Every popcorn kernel is a tiny pressure cooker. And it is about to fail.",card='A TINY PRESSURE COOKER',facts=["The hull works like a pressure cooker (F04)"],promise="The shell holds, like a locked lid.",scores=sc(2,2,2,2,1,1))]
fit={('H1','V1'):("Looks dry, then water blows it apart on the words.","The water itself is unseen until line 4."),('H1','V2'):("Shows the hidden water at once.","Answers the gap before the words open it."),('H1','V3'):("Spectacular frame 0.","Already apart while the voice says it looks dry."),('H2','V1'):("The seed is there to ask about.","No plain seed beside it to compare."),('H2','V2'):("Shows what is inside.","Gives away the answer."),('H2','V3'):("The explosion is the question.","No still seed to contrast."),('H3','V1'):("Trembling reads as pressure.","Pressure cooker needs explaining to a child."),('H3','V2'):("The cutaway looks like a vessel.","Too much to read in one second."),('H3','V3'):("The failure is on screen.","It has failed already when the voice says about to.")}
json.dump(dict(set='explainer',verbal=ver,visual=vis,matrix=[dict(verbal=a,visual=b,fit=x,risk=y) for (a,b),(x,y) in fit.items()],selected=dict(verbal='H1',visual='V1',why='The kernel looks dry and trembles while the voice says so, then opens on blow it apart.',judge='fresh agent, 2026-12-16 (H1 10, H2 6, H3 8: only H1 passes)')),open('hooks.json','w'),indent=1,ensure_ascii=False)
n=sum(len(x['text'].split()) for x in L); print(n,'words')
open('script.md','w').write("# Why popcorn pops\n\n| # | Spoken |\n|---|---|\n"+''.join(f"| {x['id']} | {x['text']} |\n" for x in L))
