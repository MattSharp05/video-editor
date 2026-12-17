l('hook', "Your controller shakes when you crash in a game. But it never feels the crash.", ["never feels"], "Bright and quick on the crash, a tiny stop, then lean in on \"never feels\" like a secret.", 1, ['F22'])
l('rest', "Your thumb starts a message to the game.", ["a message"], "Warm and inviting, as if waving a friend over. Let \"message\" settle.", 0, ['F22'], wpm=150)
l('parts', "Your push turns two arms. One goes left and right, one goes up and down.", ["two arms", "left and right", "up and down"], "Steady, like pointing at each arm with a pencil. Lift a little on each direction.", 2, ['F01', 'F02'])
l('mechanism', "Each arm slides a metal finger along a dark strip.", ["metal finger"], "Curious and close, as if looking through a magnifying glass.", 1, ['F02', 'F04'], 'L1')
l('mechanism', "The strip carries electricity. The sliding finger picks up a lot or a little.", ["a lot", "a little"], "Plain on the first sentence. Then patient and clear; open up on \"a lot\", shrink on \"a little\", the way the light does.", 1, ['F04'], 'L2')
l('mechanism', "A tiny chip turns that amount into a number for the game.", ["a number"], "Crisp and sure. Set \"a number\" down neatly, then run on.", 1, ['F15'], 'L3')
l('rest', "So far, the message has gone one way.", ["one way"], "Slow down. Leave it open, as if something is about to happen.", 0, wpm=140, pauseAfterS=.32)
l('mechanism', "Then you crash, and the game sends a message back.", ["crash", "back"], "A jolt on \"crash\", then calm and clear. Land on \"back\".", 1, ['F22', 'F23'], 'L4')
l('mechanism', "The message tells a motor in each handle to spin a lopsided weight.", ["lopsided weight"], "Wind it up, like the motor. Enjoy the word \"lopsided\".", 1, ['F23', 'F25', 'F27'], 'L5')
l('mechanism', "The heavy side tugs the handle as it goes around. You feel the fast tugs as shaking.", ["heavy", "shaking"], "Lean on \"heavy\", swing through the tug, then drop gently on \"shaking\".", 2, ['F25', 'F26'], 'L6')
l('evidence', "A big weight makes slow rumbles, and a small one makes quick buzzes.", ["slow rumbles", "quick buzzes"], "Low and slow on \"slow rumbles\", light and quick on \"quick buzzes\".", 2, ['F28', 'F29'])
l('limit', "Some controllers use other parts for the same jobs.", ["other parts"], "Easy and honest, a friendly aside.", 1, ['F33', 'F34', 'F35'])
l('payoff', "Your push goes in as numbers, and a message comes back as a shake.", ["numbers", "a shake"], "A beat before it. Slow and certain, with a small smile, and drop on \"a shake\".", 1, ['F15', 'F22', 'F26'])
PICTURE = [
    "Two hands hold a yellow controller in front of a TV. On the screen a pink toy car hits a wall of orange blocks, and the controller shakes. Then the hands go still.",
    "The thumb tips the blue stick. The yellow shell turns see-through from one side to the other and the camera sinks in under the stick.",
    "SHOWPIECE. The blue cap lifts off. The lime arm swings left and right on \"left and right\"; the cyan arm rocks up and down on \"up and down\".",
    "The sensor on the side of the stick opens. A gold finger sweeps along a dark curved strip as the arm turns.",
    "SHOWPIECE. Macro on the fingertip: the strip glows pink at one end, so the finger brightens as it slides that way, and so does its wire.",
    "SHOWPIECE. Pink light races over the violet board into the chip; a pink number climbs from 128 to 255 and leaves as rings from the antenna.",
    "The number reaches the game and the pink car steers round the bend. The track behind it lies empty.",
    "The car hits the orange blocks. Two orange lights fly back from the game into the controller, one for each handle.",
    "SHOWPIECE. Inside the see-through handle the motor wakes and swings a shiny copper half-moon weight.",
    "The weight seen end on: each time the heavy side goes round, it drags the handle with it. Then it speeds up and the whole handle blurs into a shake.",
    "Both handles side by side: the big weight swings slowly and deeply, the small one whirls.",
    "The spinning weight slides away; a bar moving back and forth takes its place.",
    "Pink light runs in from the thumb, orange runs back, and the see-through controller shakes in the hands as the car crashes; the shell turns solid again."]
LOOPS = [dict(kind='big', opens='1', closes='13'), dict(kind='mid', opens='7', closes='10', question='What comes back from the game, and what does it do?')]
QUAL = {'F33', 'F34', 'F35'}
CHAIN = [dict(id='L1', link='pushing the stick turns an arm, which slides a metal finger along a strip', claims=['F02', 'F04']),
         dict(id='L2', link='where the finger stands on the strip sets how much electricity (voltage) it picks up', claims=['F04']),
         dict(id='L3', link='a chip turns that into a number and the number goes to the game', claims=['F15', 'F21']),
         dict(id='L4', link='the game decides there was a crash and sends a message back: how hard to run each motor', claims=['F22', 'F23']),
         dict(id='L5', link='a motor in each handle spins a lopsided weight', claims=['F25', 'F27']),
         dict(id='L6', link='the heavy side tugs the handle round and round, and the hand feels shaking', claims=['F26'])]
ANALOGIES = [dict(name='the metal finger', card=[dict(part='a finger resting on a strip', real='the wiper, a springy metal contact resting on the carbon track', maps=True),
    dict(part='a finger feels', real='the wiper only picks up the voltage at the spot it touches', maps=False, breaks='the line says the finger slides and picks up, never that it feels')], decision='narration', why='"finger" is shorter and plainer than "wiper", and the picture shows the real part'),
    dict(name='pink and orange light', card=[dict(part='light running along the wires', real='electric signals in the board', maps=True), dict(part='pink from the thumb, orange from the game', real='both are the same kind of signal', maps=False, breaks='the colours are ours, to tell the two directions apart')], decision='on screen only', why='one colour per direction lets a viewer without sound follow the message')]
VERBAL = [dict(id='H1', technique='contradiction', spoken=L[0]['text'], card='IT NEVER FEELS IT', facts=['F22', 'F26'], promise=L[-1]['text'], scores=sc(2, 2, 2, 2, 1, 2)),
          dict(id='H2', technique='hidden-mechanism', spoken="When your game controller shakes, two lopsided weights are spinning inside its handles.", card='WEIGHTS IN THE HANDLES', facts=['F25', 'F27'], promise=L[9]['text'], scores=sc(2, 2, 2, 1, 2, 2)),
          dict(id='H3', technique='counter-intuitive', spoken="Your game controller is made lopsided on purpose. That is how it shakes your hands.", card='LOPSIDED ON PURPOSE', facts=['F25', 'F26'], promise=L[9]['text'], scores=sc(2, 1, 2, 1, 1, 2))]
VISUAL = [dict(id='V1', approach='subject-alive', frame0="A sunny yellow controller held in two hands, filling the frame and already buzzing; behind it, on a TV screen, a pink toy car is bouncing off a stack of orange blocks.", moves="The crash knocks the blocks apart and the controller shakes; then everything stops.", card_place='none (captions only)'),
          dict(id='V2', approach='familiar-seen-differently', frame0="The controller's yellow shell turning see-through from one side to the other, so the board, sticks and motors show inside.", moves="Two copper weights whirl in the handles as the clear edge passes them.", card_place='none'),
          dict(id='V3', approach='extreme-close-up', frame0="Macro on one copper half-moon weight in the handle, already turning.", moves="It speeds up until the whole frame shakes, then the camera pulls out through the shell.", card_place='none')]
MATRIX = [dict(verbal=v, visual=w, fit=a, risk=b) for v, w, a, b in (
    ('H1', 'V1', "The crash and the shake are both on screen as the voice names them.", "Two things move at once; the car must stay simple."),
    ('H1', 'V2', "Looks inside for the thing that never felt the crash.", "No crash is on screen, so the second sentence hangs in the air."),
    ('H1', 'V3', "The shaking part is huge.", "No crash, and it gives away the answer before the question."),
    ('H2', 'V1', "Shows the shake.", "The weights are hidden inside the shell."),
    ('H2', 'V2', "The weights appear as the voice names them.", "The answer is given in three seconds, so there is little reason to stay."),
    ('H2', 'V3', "The weight fills the frame on its word.", "Hard to tell it is inside a controller for the first second."),
    ('H3', 'V1', "Familiar object, shaking.", "Nothing looks lopsided from outside."),
    ('H3', 'V2', "The lopsided parts come into view on the word.", "Viewers may think the whole controller is lopsided."),
    ('H3', 'V3', "The lopsided shape is plain to see.", "Gives away the mechanism at once."))]
