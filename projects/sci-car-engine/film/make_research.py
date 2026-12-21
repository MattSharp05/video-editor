"""Writes research.json: the researcher agent's claim rows (2026-12-20), with the fact-check verdicts of the main session."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DOE = "Internal Combustion Engine Basics, U.S. Department of Energy (Vehicle Technologies Office), https://www.energy.gov/eere/vehicles/articles/internal-combustion-engine-basics"
WIN = "Four Stroke Cycle Engines, University of Windsor engine manual (University of Washington ENGR 100), https://courses.washington.edu/engr100/Section_Wei/engine/UofWindsorManual/Four%20Stroke%20Cycle%20Engines.htm"
NASA = "Four Stroke Internal Combustion Engine, NASA Glenn Research Center, https://www.grc.nasa.gov/www/k-12/airplane/engopt.html"
EE = "Four stroke engine, Energy Education encyclopedia, University of Calgary, https://energyeducation.ca/encyclopedia/Four_stroke_engine"
MIT = "Lecture 9, SI engine combustion I, MIT 2.61 Internal Combustion Engines (Wai K. Cheng), https://web.mit.edu/2.61/www/Lecture%20notes/Lec.%2009%20SI%20engine%20combustion%20I.pdf"
PSU = "11.4 Internal Combustion Engines, EGEE 102, Penn State, https://courses.ems.psu.edu/egee102/node/2504"
C = []
def c(i, claim, quote, src, st="other", conf="high", cav="none", ver="primary", ok=True, **kw):
    C.append(dict(id=i, claim=claim, quote=quote, source=src, source_type=st, accessed="2026-12-20", confidence=conf, caveat=cav, verification=ver, approved=ok, **kw))
c("F01", "An engine does four steps: in, squeeze, burn and push, then out; the piston makes four moves for each round.", "four piston strokes are needed to complete a cycle. The cycle includes four distinct processes: intake, compression, combustion and power stroke, and exhaust.", DOE)
c("F02", "First the piston moves down while the intake valve is open.", "The intake event occurs when the piston moves from TDC to BDC and the intake valve is open.", WIN, "academic")
c("F03", "With the intake valve open, fuel and air are drawn into the cylinder.", "The intake valve is open, and fuel and air are drawn past the valve and into the combustion chamber and cylinder", NASA, cav="NASA's drawing lies on its side")
c("F04", "The falling piston leaves low pressure, and the air outside pushes the fuel and air in.", "The movement of the piston toward BDC creates a low pressure in the cylinder. Ambient atmospheric pressure forces the air-fuel mixture through the open intake valve", WIN, "academic", cav="'pulls in' is the everyday simplification an expert accepts")
c("F40", "The fuel is mixed with air, and then the mix goes into the cylinder.", "In a spark ignition engine, the fuel is mixed with air and then inducted into the cylinder during the intake process.", DOE)
c("F05", "Both valves are closed while the piston squeezes the fuel and air.", "Intake and exhaust valves must be closed to ensure that the cylinder is sealed to provide compression.", WIN, "academic")
c("F06", "The intake valve is closed and the piston moves up to the top.", "The intake valve is closed, and the piston moves up the chamber to the top.", EE, "academic")
c("F07", "Both valves are closed while the hot gases push the piston down.", "During the power Stroke, both valves are closed.", WIN, "academic", cav="same page: hot expanding gases force the piston head away from the cylinder head")
c("F08", "In the last step the exhaust valve is open and the piston pushes the burned gas out.", "The exhaust stroke is the final stroke and occurs when the exhaust valve is open and the intake valve is closed.", WIN, "academic")
c("F09", "The leftover gas is pushed out by the piston as it moves back up.", "The remaining exhaust gas is pushed out by the piston as it moves back upwards.", EE, "academic")
c("F11", "After the piston squeezes the fuel and air, a spark lights it.", "After the piston compresses the fuel-air mixture, the spark ignites it, causing combustion.", DOE)
c("F13", "The spark only starts the burning.", "a spark plug provides the compressed fuel with the activation energy required to begin combustion", EE, "academic")
c("F14", "The hot gases from the burning fuel grow and push the piston down.", "The expansion of the combustion gases pushes the piston during the power stroke.", DOE)
c("F15", "The pressure of the hot gas on the piston's top is what moves it.", "The high pressure of the gases acting on the face of the piston cause the piston to move", NASA)
c("F16", "In a normal engine the fuel burns as a fast flame spreading from the spark, like a gas grill, not as a blast.", "Premixed flame – Examples: gas grill, SI engine combustion", MIT, "academic")
c("F17", "The burned gas is about 2800 kelvin and takes up about four times the room.", "Tb ~ 2800 K 4. Hence burned gas expands: b ~ ¼ u ; Vb ~ 4 Vu", MIT, "academic", "medium", "a textbook estimate, not a measurement", ok=False)
c("F18", "The connecting rod carries the piston's push to the crankshaft and makes it turn.", "Piston force and subsequent motion are transferred through the connecting rod to apply torque to the crankshaft.", WIN, "academic")
c("F19", "The piston's push goes through the rod to the crankshaft, and its up-and-down motion becomes turning.", "The force on the piston is transmitted by the piston rod to the crankshaft", NASA, cav="same page: the linear motion of the piston is converted to angular motion of the crankshaft")
c("F20", "The crankshaft turns the up-and-down motion into spinning.", "spinning a bar known as a crankshaft, effectively converting linear motion into a rotary motion", PSU, "academic")
c("F21", "One full set of four steps takes two turns of the crankshaft.", "An operating cycle requires two revolutions (720°) of the crankshaft.", WIN, "academic")
c("F22", "Cams open the valves, and the crankshaft turns twice for every turn of the cams.", "Notice that the crankshaft makes two revolutions for every one revolution of the cams.", NASA)
c("F24", "Squeezing the mix more gives a bigger push on the piston.", "A higher compression ratio normally provides a substantial gain in combustion pressure or force on the piston.", WIN, "academic")
c("F29", "At twelve hundred turns a minute, each cylinder runs ten rounds a second, so it gets ten pushes a second.", "1200 rpm: 20 Hz (For 4 stroke engine 10 cycle/s 100 ms/cycle)", MIT, "academic", cav="1200 rpm is an example speed; say 'can', not 'always'")
c("F30", "The crankshaft's turning goes through gears to drive the car's wheels.", "The expanding combustion gases push the piston, which in turn rotates the crankshaft. Ultimately, through a system of gears in the powertrain, this motion drives the vehicle’s wheels.", DOE)
c("F31", "The transmission passes the engine's power on to the wheels.", "The transmission transfers mechanical power from the engine and/or electric traction motor to drive the wheels.", "How Do Gasoline Cars Work?, Alternative Fuels Data Center, U.S. Department of Energy, https://www.afdc.energy.gov/vehicles/how-do-gasoline-cars-work")
c("F32", "From the crankshaft the power goes to the transmission, a drive shaft and the drive axle, which sends it to each wheel.", "The power to run a vehicle starts in the crankshaft. ... Power then goes to the transmission, where it is redirected to the drive shaft ... The drive shaft directs the power to the drive axle, which contains both a final drive gear, and a differential.", "Drive train, Energy Education encyclopedia, University of Calgary, https://energyeducation.ca/encyclopedia/Drivetrain", "academic", "medium", "rear-wheel-drive layout; the film shows that layout and says only 'gears'")
c("F33", "A heavy flywheel keeps the crankshaft turning between the pushes.", "The flywheel supplies the inertia required to prevent loss of engine speed and possible stoppage of crankshaft rotation between combustion intervals.", "Flywheel, University of Windsor engine manual (University of Washington ENGR 100), https://courses.washington.edu/engr100/Section_Wei/engine/UofWindsorManual/Flywheel.htm", "academic")
c("F34", "Engines with several cylinders fire them in turn, evenly spaced.", "To minimise vibrations, most engines use an evenly spaced firing interval.", "Firing order, Wikipedia, https://en.wikipedia.org/wiki/Firing_order", conf="medium")
c("F35", "Only about 12 to 30 percent of the energy in a car's fuel moves it down the road.", "In fact, only 12-30% of the energy put into a conventional car is used for that purpose.", "FOTW #1044, U.S. DOE Vehicle Technologies Office, https://www.energy.gov/eere/vehicles/articles/fotw-1044-august-27-2018-12-30-energy-put-conventional-car-used-move-car", cav="2018; city vs highway")
c("F38", "In 1876 Nikolaus Otto built the first four-stroke engine.", "In 1876, German Nikolaus August Otto built the first four-stroke engine.", "Replica Otto four-stroke engine, Science Museum Group Collection, https://collection.sciencemuseumgroup.org.uk/objects/co8405692/replica-otto-four-stroke-engine-gas-internal-combustion-engine-replica", conf="medium", cav="Otto's engine burned gas; the cycle was described earlier")
Q = [("Q1", "What happens in each of the four strokes, which valves are open and which way does the piston move?", ["F01", "F02", "F03", "F04", "F40", "F05", "F06", "F07", "F08", "F09"]),
     ("Q2", "What does the spark plug do, and what pushes the piston? Explosion or fast burning?", ["F11", "F13", "F14", "F15", "F16", "F17"]),
     ("Q3", "How do the rod and crankshaft turn up-and-down into spin? Crank turns per cycle; cams?", ["F18", "F19", "F20", "F21", "F22"]),
     ("Q4", "Why squeeze the mix before lighting it?", ["F24"]),
     ("Q5", "How many times does one cylinder fire each second?", ["F29"]),
     ("Q6", "Where does the spin go, and what keeps the crank turning between pushes?", ["F30", "F31", "F32", "F33", "F34"]),
     ("Q7", "What share of the fuel's energy moves the car?", ["F35"]),
     ("Q8", "Popular beliefs; who built the first four-stroke engine?", ["F38"])]
R = {"topic": "How a car engine makes a car go (gasoline four-stroke piston engine, one cylinder followed closely)",
     "researched": "researcher subagent + fact-check in the main session (quotes re-read at DOE, Windsor manual, NASA, Energy Education, MIT by a separate fetch agent; the MIT PDF decoded in the main session), 2026-12-20",
     "questions": [{"id": i, "question": q, "answer": a} for i, q, a in Q], "claims": C,
     "misconceptions": [
        {"belief": "The fuel explodes inside the engine.", "where_seen": "Penn State EGEE 102 ('a small explosion'); popular explainers", "verdict": "a loose word: normal burning is a fast flame spreading from the spark (F16); the film says 'burns super fast'"},
        {"belief": "The spark pushes the piston.", "where_seen": "common simplification", "verdict": "false: the spark only starts the burning (F13); the hot gas pushes (F14, F15)"},
        {"belief": "The engine turns the wheels directly.", "where_seen": "common assumption", "verdict": "false: the spin goes through gears and shafts (F30, F31, F32)"},
        {"belief": "Every stroke pushes the car.", "where_seen": "animations that show only the bang", "verdict": "false: only the power stroke pushes; the flywheel and other cylinders carry the crank (F07, F33, F34)"}],
     "excluded": [
        {"item": "Idle speed 600-1000 rpm", "reason": "one uncited Wikipedia sentence (low confidence)"},
        {"item": "Highway cruising engine speed", "reason": "only consumer sites and forums, ranges disagree"},
        {"item": "Peak cylinder pressure in numbers", "reason": "only in a graph; too much caveat for a 60 s film"},
        {"item": "Compression ratio 8:1-12:1 or 6:1-10:1", "reason": "the two sources disagree; the film shows a squeeze without a number"},
        {"item": "Beau de Rochas 1862 patent", "reason": "seen only in search summaries"},
        {"item": "Burn time in thousandths of a second", "reason": "would be our own calculation at an assumed speed"},
        {"item": "F10, F12, F23, F25-F28, F36, F37, F39 of the researcher's list", "reason": "duplicates of kept claims (F10, F12, F23, F39), Wikipedia-only numbers (F25, F26, F28), a disputed range (F27), or a chart reading and a page that was down (F36, F37)"},
        {"item": "F17 burned gas 2800 K, four times the room", "reason": "kept in claims but not approved: a lecture estimate; the film says 'very hot' with no number"}]}
json.dump(R, open(os.path.join(P, "research.json"), "w"), indent=1, ensure_ascii=False)
print(len(C), "claims")
