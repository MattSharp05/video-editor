#!/usr/bin/env python3
# Writes the giraffe story.json (shots, views, states, planned times). Usage: make_story.py OUT/story.json
import json,sys
P=0.0
rows=[
 ("This giraffe is about to drop its head",[3,2,3],"g","free",{"cam":[[0,-.3,.1,1.5,-.6,-.05,40],[0,-.35,.1,1.25,-.45,-.08,40]],"follow":"head"},None),
 ("from the treetops to the water.",[3,3],"g","free",{"cam":[[0,2.2,1.2,6.6,.05,.02,46],[0,2.3,1.2,6.0,.12,.04,46]]},{"type":"whip"}),
 ("First it spreads its front legs wide,",[2,3,2],"g","free",{"splay":[0,1],"cam":[[0,.8,.9,4.2,.55,-.05,48],[0,.75,.9,4.0,.45,-.03,48]]},None),
 ("then swings down.",[1,2],"g","free",{"splay":1,"drop":[0,1],"cam":[[0,2.1,1.2,7.2,1.35,.04,46],[0,1.6,1.5,6.8,1.3,.06,46]]},None),
 ("But with its head that low,",[2,2,2],"g","free",{"splay":1,"drop":1,"sip":True,"cam":[[0,.15,-.05,1.8,1.0,.14,40],[0,.12,-.05,1.55,.85,.18,40]],"follow":"muzzle"},None),
 ("blood could flood back toward its brain.",[2,2,3],"g","free",{"splay":1,"drop":1,"xray":[0,1],"pulse":"back","cam":[[0,1.4,1.7,4.6,1.45,.08,46],[0,1.3,1.8,4.2,1.4,.06,46]]},{"type":"push"}),
 ("You see, its heart pumps",[2,1,2],"h","cut",{},{"type":"whip"}),
 ("at about twice our blood pressure,",[2,2,2],"h","wall",{},None),
 ("just to push blood up that long neck.",[3,2,3],"g","free",{"xray":1,"pulse":"up","cam":[[0,3.1,1.0,4.8,.95,-.22,50],[0,3.5,1.1,4.6,.85,-.26,50]]},{"type":"whip"}),
 ("So when the head goes down,",[2,2,2],"g","free",{"xray":1,"splay":[.6,1],"drop":[0,1],"cam":[[0,2.0,1.3,6.6,1.4,.05,46],[0,1.6,1.5,6.2,1.35,.07,46]]},None),
 ("valves in the big neck vein",[2,1,3],"v","section",{"shut":0},{"type":"push"}),
 ("snap shut",[2],"v","valve",{"shut":[0,1]},None),
 ("and hold the blood back.",[2,3],"v","section",{"shut":1},None),
 ("That's why it can drink with its head below its heart,",[2,2,3,2,2],"g","free",{"splay":1,"drop":1,"sip":True,"cam":[[0,1.0,1.5,4.8,1.5,.02,46],[0,.9,1.6,4.4,1.45,.03,46]]},{"type":"whip"}),
 ("then look up for lions again.",[2,2,2],"g","free",{"splay":[1,.2],"drop":[1,0],"cam":[[0,2.0,.8,7.6,.12,.03,46],[0,2.2,.8,8.6,.05,.05,46]]},None),
]
shots=[];t=0
for i,(voice,groups,sc,view,state,tr) in enumerate(rows):
    n=len(voice.split());assert sum(groups)==n,(voice,groups,n)
    d=round(n/3.0+.2+(.6 if i==len(rows)-1 else 0),2)
    s={"id":i+1,"at":round(t,2),"end":round(t+d,2),"voice":voice,"groups":groups,"scene":sc,"view":view,"state":state,"mist":0.06}
    if tr:s["transition"]=tr
    shots.append(s);t+=d
story={"title":"How a giraffe drinks","subject":"blocks","tail":0.6,
 "blocks":[{"id":"g","type":"giraffe"},{"id":"h","type":"heart"},{"id":"v","type":"vein"}],"shots":shots}
json.dump(story,open(sys.argv[1],'w'),indent=1)
print(round(t,2),'s',sum(len(r[0].split()) for r in rows),'words')
