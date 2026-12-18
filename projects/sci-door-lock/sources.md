# Sources: How an ordinary house door lock (a pin tumbler cylinder working a deadbolt) knows its own key

Researched researcher subagent + main-session fact-check, 2026-12-18 (quotes for F01, F03, F04, F05, F06, F07, F09, F10, F13, F15, F16, F17, F20, F27, F28, F30, F31, F32, F33 matched by script in the downloaded pages and PDFs; the rest rests on the researcher) by a fresh agent; quotes checked as noted in brief.md. `used` = the line that says it.

## F01 (used: line 3)
The plug is the part with the key slot, and it turns with the key. The shell is the part around it.

- "plug  The portion of a cylinder which contains the keyway and rotates with the key. [...] shell  The portion of the cylinder immediately surrounding the plug." (Schlage Rekeying Manual, Glossary of Terms, Schlage, https://cdn.shopify.com/s/files/1/1082/8880/files/Schlage_Rekeying_Manual.pdf)
- "Cylinder Plug. A tubular portion of the cylinder which rotates within the cylinder body when the correct key is inserted into it and turned." (Guide to Builders Hardware Terminology: Types of Locks, BHMA (trade association), https://buildershardware.com/Resources/Guide-to-Builders-Hardware-Terminology/Types-of-Locks)
- Caveat: Two glossary entries joined with [...]. Maker's manual read from a reseller's copy.

## F02 (used: line 4)
For each notch on the key there is a small stack: a bottom pin, a top pin and a spring.

- "Today’s standard tumbler mechanism consists of a series of bottom pin, top pin and spring for each cut (notch) of the key." (Schlage Rekeying Manual, Glossary of Terms ('pin tumbler mechanism'), Schlage, https://cdn.shopify.com/s/files/1/1082/8880/files/Schlage_Rekeying_Manual.pdf)
- "top pin n.  usually a cylindrical shaped tumbler, usually flat on both ends and installed directly under the spring in the pin stack" (Master Lock Technical Manual 7000-0031, Terminology, https://www.masterlock.com/pdf/cms/7000-0031_Technical_Manual.pdf)
- Caveat: In the PDF text the term's second word ('mechanism') is printed in the left column beside this definition; it is left out of the quote. Order from the key outward: bottom pin, top pin, spring. US house locks have the springs on top; many European cylinders are mounted the other way up.

## F04 (used: line 5)
With no key in, springs push pins down out of the shell and into the plug. They sit across the gap, so the plug cannot turn.

- "In the locked state the plug is prevented from rotating by a set of movable pin stacks, typically under spring pressure, that protrude from holes in the top of the opening in the shell into corresponding holes drilled into the top of the plug." (Matt Blaze, 'Cryptology and Physical Security: Rights Amplification in Master-Keyed Mechanical Locks', section 2.2 The Pin Tumbler Lock (2003), https://www.mattblaze.org/papers/mk.pdf)
- "the pistons D of the rim C partly entering the apertures in the tumbler E and thus locking the tumbler to the rim." (US Patent 3,630, Linus Yale (Sr.), Door-Lock, 1844, https://patents.google.com/patent/US3630A/en)
- Caveat: Only the background section (how a lock works) was used; the rest of the paper is about attacks on master-key systems and is out of scope. Consider citing the Yale patent in public credits instead. It is the TOP pin that crosses the line when there is no key.

## F05 (used: line 1, 6, 7, 8, 14)
The right key lifts every stack so the top of each bottom pin is level with the top of the plug.

- "For the lock to work, the cuts of the key must enable the tops of all five bottom pins to be flush with the cylinder plug. This is called a shear line." (Kwikset Rekeying Manual (2013), p. 7, https://images.kwikset.com/is/content/Kwikset/Redesign%202019/Literature/Documents/KW-REKEY-MANUAL.pdf)
- "must all be arranged by the key, so that the various lines of division between the two parts of the tumblers are all in the same line before the cylinder D can be turned." (US Patent 48,475, Linus Yale Jr., Improvement in Locks, 1865, p. 2, https://patents.google.com/patent/US48475A/en)
- Caveat: Every pin must be right at the same time, not just most of them.

## F06 (used: line 7)
The shear line is the line where the plug meets the shell. The bottom pins must be raised to that height for the plug to turn.

- "shear line  The area where the top surface of the cylinder plug and inside surface of the shell meet, and the height to which the bottom pins must be raised by the key in order to rotate the plug." (Schlage Rekeying Manual, Glossary of Terms, Schlage, https://cdn.shopify.com/s/files/1/1082/8880/files/Schlage_Rekeying_Manual.pdf)
- "The plug/shell border is called the shear line." (Matt Blaze, section 2.2 The Pin Tumbler Lock (2003), https://www.mattblaze.org/papers/mk.pdf)
- Caveat: It is a boundary between two parts, not a separate part in the lock.

## F07 (used: line 1, 6, 10, 11, 14)
A wrong key lifts at least one stack too little or too much, and either way the plug is blocked.

- "The plug will be blocked from rotating if any pin stack is lifted either not far enough (with the cut still in the plug below the shear line) or too far (with the cut pushed above the shear line and into the shell); to rotate, all pin stacks must have a cut at the shear line." (Matt Blaze, 'Rights Amplification in Master-Keyed Mechanical Locks', section 2.2 (2003), https://www.mattblaze.org/papers/mk.pdf)
- "make sure all pins are flush with the top of the plug, forming a perfect shear line. If any extend above or below the surface, then replace with correct sizes." (Schlage Rekeying Manual, Deadbolt Rekeying Instructions, https://cdn.shopify.com/s/files/1/1082/8880/files/Schlage_Rekeying_Manual.pdf)
- Caveat: 'Cut' here means the gap between the top pin and the bottom pin, not the notch in the key. Background section only.

## F08 (used: line 11)
If a notch is too shallow, the key lifts too high and the bottom pin pokes up into the shell. If a notch is too deep, the key lifts too little and the top pin still crosses the line.

- "A key cut too shallow for a given chamber pushes the bottom pin past the shear line, jamming it into the shell. A key cut too deep leaves the top pin still straddling the gap." (ScienceInsights, 'How Do Pin Locks Work: Inside the Mechanism', https://scienceinsights.org/how-do-pin-locks-work-inside-the-mechanism/)
- "Figure 3: A lock with an incorrect key. Observe that while three of the pin stacks’ cuts are at the shear line, two stacks have the cut too high and one stack has the cut too low." (Matt Blaze, section 2.2 and Figure 3 caption (2003), https://www.mattblaze.org/papers/mk.pdf)
- Caveat: Weak publisher, but the only source found that names which pin crosses in each case. It follows directly from F07 (high/low) plus F02 (bottom pin below, top pin above). Remember: high ridge = bottom pin blocks; low ridge = top pin blocks.

## F09 (used: line 11)
One wrong notch is enough to stop the lock.

- "A key that is bitted to the wrong depth in even one pin position will not allow the lock to operate." (Matt Blaze, 'Rights Amplification in Master-Keyed Mechanical Locks', section 2.2 (2003), https://www.mattblaze.org/papers/mk.pdf)
- "They prevent the cylinder plug from rotating unless all are aligned simultaneously by cuts of the proper depths in the key." (Schlage Rekeying Manual, Glossary of Terms ('pin tumblers'), https://cdn.shopify.com/s/files/1/1082/8880/files/Schlage_Rekeying_Manual.pdf)
- Caveat: 'Bitted' means cut. True for an ordinary (not master-keyed) lock in good condition; worn or loose locks can be more forgiving.

## F10 (used: line 9)
A flat metal bar on the back of the plug, called the tailpiece, turns with the plug and moves the bolt out or in.

- "the tailpiece of a tubular deadbolt lock cylinder is relatively short, and may fit into a slot in, or engage a pin projecting from, the bolt-shifting mechanism. In either case, as the tailpiece is rotated, by rotation of the lock cylinder plug, the bolt is moved between its extended and retracted positions." (US Patent 4,793,166, 'Multi-use lock cylinder', background section, https://patents.google.com/patent/US4793166A/en)
- "A properly cut key allows the plug to rotate the tailpiece or drive mechanism which unlocks the lock." (Schlage Rekeying Manual, Glossary of Terms ('cylinder'), https://cdn.shopify.com/s/files/1/1082/8880/files/Schlage_Rekeying_Manual.pdf)
- Caveat: The tailpiece does not push the bolt directly: it turns a small part in the bolt mechanism, which slides the bolt. In many deadbolts the tailpiece has some free play ('lost motion') before it starts to move the bolt. Reference numerals fall between the words in the web text and are omitted.

## F17 (used: line 13)
Keys repeat: some locks of the same common type share the same key, though it is rare (about 30 in a million for one type).

- "For every million KW1 locks sold, at least 158 will have the same combination. For every million SC1 locks sold, at least 30 will have the same combination." (Gale Johnson, 'Our Commodity Market: Residential Locks', Locksmith Ledger, 2 April 2014, https://www.locksmithledger.com/locks/article/11319927/our-commodity-market-residential-locks)
- "Titan is made with a six-pin cylinder so there are more key cut combinations, which makes it more difficult to pick and less likely that any two people will have matching keys." (Titan by Kwikset, Rekeying Manual, p. 2, https://s3.amazonaws.com/s3-absupply-net/pdf/vintage-catalogs/kwikset/kwikset-rekeying-manual-bal.pdf)
- Caveat: Arithmetic (a million divided by the number of keys), not a count of real locks; an average if all patterns are used evenly. SC1 = Schlage type, KW1 = Kwikset type.

## F19 (used: line 12)
On a Schlage key, one depth step is only 0.015 of an inch.

- "The gauge features precision steps mapped to the Schlage root depths (increments of 0.015")." (Schlage 40-104 Key Gauge product page, Doorways Plus (retailer), https://www.doorwaysplus.com/shop/ptsc40-104-schlage-40-104-key-gauge-precision-key-bitting-depth-decoder-32151)
- "0 .335" [...] 1 .320" [...] 2 .305" [...] 3 .290" [...] 4 .275"" (Schlage Large Format Cores Service Manual, p. 12, https://us.allegion.com/content/dam/allegion-us-2/web-files/schlage/technical-documents/Schlage_LFIC_Service_Manual_015806.pdf)
- Caveat: Schlage's own table (F14) confirms it: .335, .320, .305 ... each .015 apart. Note: the same Schlage page prints 'Increment: 0.15"', a misprint for 0.015. .015 inch is about 0.38 mm.

## F27 (used: line 8)
When the plug turns, the bottom pins turn with it.

- "insertion of a proper key results in translation of the pin tumbler stacks to place the interface or shear line between the bottom and driver pins at the shear line between the plug and shell and rotation of the plug with the bottom pins is possible." (US Patent 5,016,455, 'Key unlocking and retaining method and apparatus', https://patents.google.com/patent/US5016455A/en)
- "Here the plug has been turned slightly toward the camera, so that the tops of the pins in the plug are visible." (Matt Blaze, Figure 2 caption (2003), https://www.mattblaze.org/papers/mk.pdf)
- Caveat: Describes the ordinary ('primary') pin stacks in that patent. Reference numerals omitted.

## F28 (used: line 8)
The top pins stay behind in the shell while the plug turns.

- "it is free to separate from the master pin 64 and the driver 38e which remain within the cylinder shell 12 when the plug 18 is rotated to an unlocked position." (US Patent 4,103,526, 'Pin tumbler lock', https://patents.google.com/patent/US4103526A/en)
- "a tool used to allow removal of the cylinder plug while retaining the top pins, springs, and/or other components within the shell" (Master Lock Technical Manual 7000-0031, Terminology ('plug follower'), https://www.masterlock.com/pdf/cms/7000-0031_Technical_Manual.pdf)
- Caveat: 'Driver' = top pin. The sentence is about a master-keyed version of a high-security lock, but the split at the shear line is the same in an ordinary lock.

## F33 (used: line 12)
One sheet of copy paper is about 0.004 inch thick, so one small key step is about as thick as four sheets.

- "20 lb copy paper typically has a thickness, or caliper, of about 0.004 inches (4 mils) per sheet. [with F19: "increments of 0.015""; four sheets]" (Plotter Paper Guys, How thick is 20 lb copy paper?, https://answers.plotterpaperguys.com/6805359/How-thick-is-20-lb-copy-paper)
- "20 lb bond copy paper is about 4 pt: 0.004 in (0.10 mm)." (Shift Design, Paper Weight Guide, https://www.shiftdesignmn.com/guides/paper-weight-guide)
- Caveat: Our arithmetic: .015 / .004 = 3.75, so say 'about'. One maker's keys (Schlage), so say 'on some keys'. Paper thickness varies a little.

## F03 (not used)
In a Kwikset lock the top pins are all the same size, but the bottom pins have different lengths.

- "The top pins are all the same size and are flat on both ends. The bottom pins vary in length (in .023" increments) and are tapered on both ends." (Kwikset Rekeying Manual (49523/01, 2013), p. 7 'How a Pin and Tumbler Lock Works', https://images.kwikset.com/is/content/Kwikset/Redesign%202019/Literature/Documents/KW-REKEY-MANUAL.pdf)
- "bottom pin  A bullet-shaped tumbler that comes in a variety of lengths that correspond to the depths of the key cuts." (Schlage Rekeying Manual, Glossary of Terms, https://cdn.shopify.com/s/files/1/1082/8880/files/Schlage_Rekeying_Manual.pdf)
- Caveat: Kwikset pin tumbler locks. Some other makers' systems use top pins of different lengths to keep each stack the same height.

## F13 (not used)
Many house locks have 5 pin stacks, and many have 6.

- "In a 5-pin system, there are two sets of five pins in each lock, top and bottom, and a set of springs. [...] Many Kwikset locks contain a 6-pin cylinder, which functions in the same way as a 5-pin system, with the addition of an extra top and bottom pin and spring." (Kwikset Rekeying Manual (2013), p. 7, https://images.kwikset.com/is/content/Kwikset/Redesign%202019/Literature/Documents/KW-REKEY-MANUAL.pdf)
- "Typically, the number of pins is in the range of four to seven, and the number of possible depths ranges from four to ten, depending on the lock model." (Matt Blaze, section 2.2 (2003), https://www.mattblaze.org/papers/mk.pdf)
- Caveat: Say 'stacks' or 'pairs': a 5-pin lock holds ten pins. US makers.

## F15 (not used)
A trade magazine editor worked out 32,768 different keys for a common 5-pin Schlage house key.

- "5-pin SC1 key codes produce 32,768 key codes assuming a maximum adjacent cut of 7 and eliminating 0 & 1 depths which have been seldom, if ever, used on residential locksets except for master key systems." (Gale Johnson, 'Our Commodity Market: Residential Locks', Locksmith Ledger, 2 April 2014, https://www.locksmithledger.com/locks/article/11319927/our-commodity-market-residential-locks)
- "On typical commercial locks, there are between several thousand and several million possible distinct keys." (Matt Blaze, section 2.1 (2003), https://www.mattblaze.org/papers/mk.pdf)
- Caveat: The editor's own sum ('According to my calculations'), not a maker's figure. It checks out: 8 depths on 5 pins = 8x8x8x8x8 = 32,768. Say 'about 33 thousand' only as a rounding of this. 5-pin key only.

## F16 (not used)
The same editor counted only 6306 different keys for a common 5-pin Kwikset house key.

- "According to my calculations, there are 6306 possible 5-pin KW1 key codes, assuming a 1-6 depth range, .088 cutter flats and a maximum adjacent cut of 4." (Gale Johnson, 'Our Commodity Market: Residential Locks', Locksmith Ledger, 2 April 2014, https://www.locksmithledger.com/locks/article/11319927/our-commodity-market-residential-locks)
- Caveat: One editor's calculation; 5-pin KW1 key. Below the raw 6x6x6x6x6 = 7,776 because some patterns cannot be cut (F18).

## F20 (not used)
On a Kwikset lock, one pin size step is .023 of an inch.

- "The bottom pins vary in length (in .023" increments) and are tapered on both ends." (Kwikset Rekeying Manual (2013), p. 7, https://images.kwikset.com/is/content/Kwikset/Redesign%202019/Literature/Documents/KW-REKEY-MANUAL.pdf)
- "bottom pins, which are of different lengths (in .023” increments) and are tapered on both ends." (Titan by Kwikset, Rekeying Manual, p. 3, https://s3.amazonaws.com/s3-absupply-net/pdf/vintage-catalogs/kwikset/kwikset-rekeying-manual-bal.pdf)
- Caveat: Kwikset pin tumbler locks, not its SmartKey locks. .023 inch is about 0.58 mm.

## F30 (not used)
When the key comes out, the pins drop back down and the plug is blocked again.

- "In Figure 2, the key has been removed from the cylinder. There is no shear line because the pins have settled into the bottoms of their individual chambers." (Kwikset Rekeying Manual (2013), p. 7, https://images.kwikset.com/is/content/Kwikset/Redesign%202019/Literature/Documents/KW-REKEY-MANUAL.pdf)
- "When the bolt is thrown out in a locked position and the key is withdrawn these pistons F are driven inward by the pistons D in the rim which are forced against them by the springs G" (US Patent 3,630, Linus Yale (Sr.), 1844, https://patents.google.com/patent/US3630A/en)
- Caveat: Springs push them down (F04). Taking the key out does not move the bolt: the bolt stays wherever the last turn left it.

## F31 (not used)
To make a lock fit a new key, you swap the bottom pins for ones that match the new key's notches.

- "When you rekey a lock, you simply replace the bottom pins according to the cut combination of the key you want to use." (Kwikset Rekeying Manual (2013), p. 7, https://images.kwikset.com/is/content/Kwikset/Redesign%202019/Literature/Documents/KW-REKEY-MANUAL.pdf)
- "Drop out the old pins, remove the old key and insert the new key." (Titan by Kwikset, Rekeying Manual, p. 6, https://s3.amazonaws.com/s3-absupply-net/pdf/vintage-catalogs/kwikset/kwikset-rekeying-manual-bal.pdf)
- Caveat: The lock stays the same; only the pins change, and the old key stops working. Kwikset SmartKey locks rekey in a different way.
