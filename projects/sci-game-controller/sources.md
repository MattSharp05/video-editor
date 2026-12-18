# Sources: How a game controller feels your thumb and shakes back

Researched researcher subagent + main-session fact-check, 2026-12-18 (the main session matched the quotes behind F01-F06, F11, F15, F16, F22, F23, F25-F29, F33-F35, F37, F41 and F44 in the original pages; F09, F10 and F21 blocked a second fetch and rest on the researcher) by a fresh agent; quotes checked as noted in brief.md. `used` = the line that says it.

## F01 (used: line 3)
Under the thumbstick sit two sensors set at right angles: one feels up and down, the other feels left and right.

- "that’s two per joystick, set perpendicular to each other. One potentiometer senses up/down movement, and the other left/right." (Here's Why PS5 Joysticks Drift (and Why They'll Only Get Worse), iFixit, https://www.ifixit.com/News/48944/heres-why-ps5-joysticks-drift-and-why-theyll-only-get-worse)
- "This joystick contains two potentiometers, connected with a gymbal mechanism that separates the "horizontal" and "vertical" movements." (Thumb Joystick Hookup Guide, SparkFun, https://learn.sparkfun.com/tutorials/thumb-joystick-hookup-guide/all)
- Caveat: True of the common Alps-type stick; some controllers use magnet sensors instead.

## F02 (used: line 3, 4)
Moving the stick turns two little shafts, and each shaft turns a small slider called a wiper.

- "When you move the joystick with your thumb, it rotates two little shafts, one connected to each wiper." (Here's Why PS5 Joysticks Drift (and Why They'll Only Get Worse), iFixit, https://www.ifixit.com/News/48944/heres-why-ps5-joysticks-drift-and-why-theyll-only-get-worse)
- Caveat: True of the common Alps-type stick; some controllers use magnet sensors instead.

## F04 (used: line 4, 5)
Where the wiper sits on the strip sets how much voltage it picks up.

- "you can apply a known voltage across the entire strip. Now add a third terminal, called a wiper, that slides back and forth along the strip. The voltage reading at the wiper changes predictably based on the wiper’s location—closer to one terminal or the other, or right in between." (Here's Why PS5 Joysticks Drift (and Why They'll Only Get Worse), iFixit, https://www.ifixit.com/News/48944/heres-why-ps5-joysticks-drift-and-why-theyll-only-get-worse)
- "By connecting the potentiometer as a voltage divider, you can get a varying voltage out of the device" (Thumb Joystick Hookup Guide, SparkFun, https://learn.sparkfun.com/tutorials/thumb-joystick-hookup-guide/all)
- Caveat: It is the voltage that changes. The total resistance of the strip stays the same; say "amount of electricity" only as a loose phrase for voltage.

## F15 (used: line 6, 13)
A chip turns the stick's voltage into a number the software can read.

- "which can be fed to an analog to digital converter on a microprocessor. This allows the software to read the knob position." (Thumb Joystick Hookup Guide, SparkFun, https://learn.sparkfun.com/tutorials/thumb-joystick-hookup-guide/all)
- "The wipers translate their positions into voltage values, which the controller reads to determine the joystick’s position and movement." (Here's Why PS5 Joysticks Drift (and Why They'll Only Get Worse), iFixit, https://www.ifixit.com/News/48944/heres-why-ps5-joysticks-drift-and-why-theyll-only-get-worse)
- Caveat: General explanation for this stick type on a hobby board.

## F22 (used: line 1, 2, 8, 13)
The game, not the controller, decides when to rumble.

- "The command signal for rotating the vibration motor 101 is pre-set in the game program recorded on the optical disc" (US6171191B1 Actuating device and system exploiting the actuating device, Sony Computer Entertainment (patent), https://patents.google.com/patent/US6171191B1/en)
- "you may also send vibration data to the controller to alter the feedback provided to the user of the controller" (Getting started with XInput, Microsoft Learn, https://learn.microsoft.com/en-us/windows/win32/xinput/getting-started-with-xinput)
- Caveat: 1990s Sony patent wording; Microsoft's current docs agree. Some system software can also trigger rumble.

## F23 (used: line 8, 9)
The rumble message is just two numbers: how hard to run the left motor and how hard to run the right motor.

- "Specifies motor speed levels for the vibration function of a controller. … WORD wLeftMotorSpeed; … WORD wRightMotorSpeed;" (XINPUT_VIBRATION structure, Microsoft Learn, https://learn.microsoft.com/en-us/windows/win32/api/xinput/ns-xinput-xinput_vibration)
- "Describes the speed of the gamepad's four available vibration motors." (GamepadVibration Struct, Microsoft Learn, https://learn.microsoft.com/en-us/uwp/api/windows.gaming.input.gamepadvibration)
- Caveat: XInput. Newer Xbox controllers have four values (two more for the triggers). Other consoles' messages differ.

## F25 (used: line 9, 10)
A rumble motor is a small motor with a lopsided weight on its shaft.

- "is a DC motor with an offset (non-symmetric) mass attached to the shaft" (Eccentric rotating mass vibration motor article, Precision Microdrives, https://www.precisionmicrodrives.com/?p=319)
- "is a vibrating device whose motor rotation shaft has a weight attached thereto. The weight is eccentric in shape." (US11065537B2 Information processing apparatus, Sony (patent), https://patents.google.com/patent/US11065537B2/en)
- Caveat: Not for DualSense, Switch or other newer haptic controllers.

## F26 (used: line 10, 13)
As the lopsided weight spins, it keeps tugging the motor off its spot, over and over, and we feel that as shaking.

- "the centripetal force of the offset mass is asymmetric, resulting in a net centrifugal force, and this causes a displacement of the motor. With a high number of revolutions per minute, the motor is constantly being displaced and moved by these asymmetric forces. It is this repeated displacement that is perceived as a vibration." (Eccentric rotating mass vibration motor article, Precision Microdrives, https://www.precisionmicrodrives.com/?p=319)
- "is rotated to cause vibrations of the motor itself when the driving current is supplied to each coil. These vibrations are transmitted to the user's palms via one of the housing and the handles." (US6171191B1 Actuating device and system exploiting the actuating device, Sony Computer Entertainment (patent), https://patents.google.com/patent/US6171191B1/en)
- Caveat: The pull points toward the weight and goes round with it; do not draw it as only side to side.

## F27 (used: line 9)
There are two motors, one in each grip, and their weights are different sizes.

- "include a game controller including an eccentric motor (big eccentric motor) including a big weight on the left grip section, and an eccentric motor (small eccentric motor) including a small weight in the right grip section." (US11065537B2 Information processing apparatus, Sony (patent), https://patents.google.com/patent/US11065537B2/en)
- "we have two ERM (Eccentric Rotating Mass) vibration motors. … The off-set masses are different sizes" (XBox Controller Teardown, Fictiv, https://www.fictiv.com/teardowns/xbox-controller-teardown)
- Caveat: The usual two-motor layout. Xbox One adds two more small motors at the triggers.

## F28 (used: line 11)
In an older Xbox controller, the left motor has the heavier weight and the right motor has the lighter one.

- "The left motor has the heavier counterweight, and the right motor has the lighter counterweight." (Xbox 360 Wireless Controller Vibration Motors Replacement, iFixit, https://www.ifixit.com/Guide/Xbox+360+Wireless+Controller+Vibration+Motors+Replacement/3292)
- Caveat: A reader comment on the guide disputes the sides. Sony's patent layout, Microsoft's low/high labels and iFixit's Xbox One front-view photo agree with left = heavier. Left means the player's left.

## F29 (used: line 11)
The left motor makes a slow, low rumble; the right motor makes a fast buzz.

- "The left motor is the low-frequency rumble motor. The right motor is the high-frequency rumble motor. The two motors are not the same, and they create different vibration effects." (XINPUT_VIBRATION structure, Microsoft Learn, https://learn.microsoft.com/en-us/windows/win32/api/xinput/ns-xinput-xinput_vibration)
- "a small eccentric motor including a small (light) weight generally has a higher vibration frequency for the same input voltage than that of a big eccentric motor" (US11065537B2 Information processing apparatus, Sony (patent), https://patents.google.com/patent/US11065537B2/en)
- Caveat: "Slow/fast, rumble/buzz" is plain wording for low/high frequency. Xbox-type controllers.

## F33 (used: line 12)
Sony's newest controller does not use the old rumble: Sony replaced it with a newer kind of feedback.

- "we’re adopting haptic feedback to replace the “rumble” technology found in controllers since the 5th generation of consoles" (An update on next-gen: PlayStation 5 launches Holiday 2020, PlayStation Blog, https://blog.playstation.com/2019/10/08/an-update-on-next-gen-playstation-5-launches-holiday-2020/)
- Caveat: Sony's page does not name the part type. "Voice coil" for DualSense was not confirmed from a page we opened.

## F34 (used: line 12)
A Nintendo Switch Joy-Con shakes with a part that moves back and forth instead of a spinning weight.

- "the haptic feedback motor, a linear resonant actuator (LRA) that powers Switch's HD Rumble" (Nintendo Switch Teardown, iFixit, https://www.ifixit.com/Teardown/Nintendo+Switch+Teardown/78263)
- "the Joy-Con has a linear resonant actuator (LRA) instead of the dual-ERM configuration" (Gamepad haptics issue comment by Matt Reynolds (Chromium), W3C mailing list archive, https://lists.w3.org/Archives/Public/public-webapps-github/2021Apr/0119.html)
- Caveat: "Moves back and forth" is the meaning of linear; the quote only names the part.

## F35 (used: line 12)
Some controllers read the stick with magnets, so the sensor is never touched.

- "With the Hall effect, and the magic of magnetism, there’s no physical contact between the button and the sensor." (Can Hall Effect Sensors Stop Drift Forever?, iFixit, https://www.ifixit.com/News/60702/sega-solved-the-drift-issue-almost-30-years-ago-heres-how)
- "Hall Effect Joysticks and Triggers" (Ultimate 2C Wireless Controller product page, 8BitDo, https://www.8bitdo.com/ultimate-2c-wireless-controller/)
- Caveat: iFixit, 2022, about Sega's Dreamcast and the GuliKit King Kong 2 Pro. Other parts of the stick still rub.

## F03 (not used)
The wiper slides around a curved track made of printed carbon film.

- "the wiper races around a semicircular track made of printed carbon film" (Here's Why PS5 Joysticks Drift (and Why They'll Only Get Worse), iFixit, https://www.ifixit.com/News/48944/heres-why-ps5-joysticks-drift-and-why-theyll-only-get-worse)
- Caveat: Written about the DualSense stick; iFixit says the same hardware is in DualShock 4, Xbox One and Switch Pro controllers. Joy-Con sticks use flat pads.

## F05 (not used)
With the stick centred, each sensor gives about half of the full voltage.

- "(will be about half of VCC when the joystick is centered)" (Thumb Joystick Hookup Guide, SparkFun, https://learn.sparkfun.com/tutorials/thumb-joystick-hookup-guide/all)
- Caveat: SparkFun's hobby joystick board, same type of stick; not a measurement of a console controller.

## F06 (not used)
A spring pulls the stick back to the middle when you let go.

- "One is a spring that returns your joystick to a centered, neutral position when you let go." (Here's Why PS5 Joysticks Drift (and Why They'll Only Get Worse), iFixit, https://www.ifixit.com/News/48944/heres-why-ps5-joysticks-drift-and-why-theyll-only-get-worse)
- "Lever return mechanism With" (RKJXV122400R product information (ThumbPointer stick controller), Alps Alpine, https://tech.alpsalpine.com/e/products/detail/RKJXV122400R/)

## F07 (not used)
Pushing the stick down clicks a separate button.

- "The other is the push-in button action that many controllers offer on their thumbsticks." (Here's Why PS5 Joysticks Drift (and Why They'll Only Get Worse), iFixit, https://www.ifixit.com/News/48944/heres-why-ps5-joysticks-drift-and-why-theyll-only-get-worse)
- "also act as a button when pressed inward" (Gamepad and vibration, Microsoft Learn, https://learn.microsoft.com/en-us/windows/uwp/gaming/gamepad-and-vibration)

## F09 (not used)
Under a face button is a rubber pad with a small carbon pill on its back.

- "Under the button tops, an elastomer keymat with conductive pills on the back facilitates the switch triggering." (XBox Controller Teardown, Fictiv, https://www.fictiv.com/teardowns/xbox-controller-teardown)
- "a semi-conductive pill or puck that is pre-molded with a mixture of carbon particles and silicone rubber" (Rubber Keypad Comparison: Conductive & Non-Conductive Construction Differences, Epec, https://www.epectec.com/articles/conductive-and-non-conductive-rubber-keypad-comparison.html)
- Caveat: Xbox One controller. "Carbon" comes from the same page ("black carbon conductive pills", original Xbox D-pad).

## F10 (not used)
Press the button and the pill touches the board, joining two bare metal paths so the press counts.

- "When any one of the conductive pills is depressed and makes contact with the PCB, it shorts the exposed traces, thus registering a button push." (XBox Controller Teardown, Fictiv, https://www.fictiv.com/teardowns/xbox-controller-teardown)
- "contact 122 positioned below the direction of depression of key top 121 out of four contacts 122 of rubber contact 123 is brought into electrical contact with the contact circuit formed on board 16" (US5207426A Controller for a game machine, Nintendo Co Ltd (patent), https://patents.google.com/patent/US5207426A/en)
- Caveat: Written about the original Xbox D-pad; the page says the Xbox One button mechanics are similar.

## F11 (not used)
The bare paths on the board are laced together like fingers, and the pill bridges them.

- "the semi-conductive pill comes in physical contact with exposed inter-digitated conductors on a printed circuit board" (Rubber Keypad Comparison: Conductive & Non-Conductive Construction Differences, Epec, https://www.epectec.com/articles/conductive-and-non-conductive-rubber-keypad-comparison.html)
- Caveat: General rubber keypads. Fictiv's Xbox One photo shows this pattern as a round pad with short spokes from two halves.

## F12 (not used)
The rubber dome springs the button back up.

- "The cone-shaped domes provide spring back force, while the black carbon conductive pills trigger button pushes." (XBox Controller Teardown, Fictiv, https://www.fictiv.com/teardowns/xbox-controller-teardown)
- Caveat: Original Xbox D-pad.

## F13 (not used)
On an Xbox One controller, each trigger moves a magnet, and a sensor on the board feels how close it is.

- "there is a magnet under the trigger that interacts with the hall effect sensor on the PCB. When the magnet is brought into the proximity of the trigger, the sensor detects the change in magnetic field and outputs different voltages." (XBox Controller Teardown, Fictiv, https://www.fictiv.com/teardowns/xbox-controller-teardown)
- "The Triggers use Linear Hall Sensors now, U10 (RT) and U11 (LT)." (Xbox One Wireless Controller Teardown 122645, iFixit (community teardown), https://www.ifixit.com/Teardown/Xbox+One+Wireless+Controller+Teardown/122645)
- Caveat: Xbox One only. The original Xbox trigger used a potentiometer (same page).

## F14 (not used)
A trigger tells the game how far it is pulled, from 0 to 255 in Microsoft's XInput.

- "The current value of the left trigger analog control. The value is between 0 and 255." (XINPUT_GAMEPAD structure, Microsoft Learn, https://learn.microsoft.com/en-us/windows/win32/api/xinput/ns-xinput-xinput_gamepad)
- Caveat: XInput on Windows.

## F16 (not used)
Sony's last-generation controller reports each stick direction as a number from 0 to 255, with 128 as the middle.

- "input_set_abs_params(gamepad, ABS_X, 0, 255, 0, 0); … /* Set initial resting state for joysticks to 128 (center) */" (hid-playstation.c, Linux kernel driver for Sony DualShock 4 and DualSense, https://raw.githubusercontent.com/torvalds/linux/master/drivers/hid/hid-playstation.c)
- Caveat: Read from driver code shared by the PS4 and PS5 controllers, not from a Sony spec sheet. A real stick rests near 128, not always on it.

## F17 (not used)
On Windows, Microsoft's XInput gives each stick direction a number from -32768 to 32767, and 0 is the middle.

- "Each of the thumbstick axis members is a signed value between -32768 and 32767 describing the position of the thumbstick. A value of 0 is centered." (XINPUT_GAMEPAD structure, Microsoft Learn, https://learn.microsoft.com/en-us/windows/win32/api/xinput/ns-xinput-xinput_gamepad)
- Caveat: This is the software's number range, not how finely the hardware senses.

## F19 (not used)
Older Xbox controllers read the sticks and sent the result every few milliseconds.

- "Previous controllers sampled inputs and transmitted the results every 8ms, regardless of when games actually needed the input data." (Xbox Series X latency article, Xbox Wire (Microsoft), 2020-03-16, https://news.xbox.com/en-us/2020/03/16/xbox-series-x-latency/)
- Caveat: Says "previous controllers" only. 125 times a second is our arithmetic. The Series X controller instead times its readings to the game.

## F20 (not used)
A stick let go often does not land on exactly the same middle number, so games can ignore a small zone around it.

- "When reading the thumbstick values, you'll notice that they don't reliably produce a neutral reading of 0.0 when the thumbstick is at rest in the center position; instead, they'll produce different values near 0.0 each time the thumbstick is moved and returned to the center position. To mitigate these variations, you can implement a small deadzone, which is a range of values near the ideal center position that are ignored." (Gamepad and vibration, Microsoft Learn, https://learn.microsoft.com/en-us/windows/uwp/gaming/gamepad-and-vibration)
- "The dead zone is "movement" values reported by the controller even when the analog thumbsticks are untouched and centered." (Getting started with XInput, Microsoft Learn, https://learn.microsoft.com/en-us/windows/win32/xinput/getting-started-with-xinput)
- Caveat: Games choose whether and how big.

## F21 (not used)
An Xbox controller sends its numbers to the console by radio.

- "As for how the input gets to your console wirelessly, the team decided that our Xbox Wireless radio protocol for the controller provided too many advantages" (Xbox Series X latency article, Xbox Wire (Microsoft), 2020-03-16, https://news.xbox.com/en-us/2020/03/16/xbox-series-x-latency/)
- Caveat: Wired use goes over a cable. Other brands use other radio links.

## F24 (not used)
Each motor number runs from 0, off, to 65,535, full power.

- "Valid values are in the range 0 to 65,535. Zero signifies no motor use; 65,535 signifies 100 percent motor use." (XINPUT_VIBRATION structure, Microsoft Learn, https://learn.microsoft.com/en-us/windows/win32/api/xinput/ns-xinput-xinput_vibration)
- Caveat: XInput on Windows; a setting, not a spin speed.

## F30 (not used)
Two unequal motors let a game mix different kinds of shake.

- "either motor is capable of vibrating the whole gamepad. The vibration effects created by each motor are unequal so that the effects of each can be combined to create more complex haptic effects." (Gamepad specification, W3C, https://www.w3.org/TR/gamepad/)
- "you can see the two motors have different masses. This enables the controller to offer different vibration amplitudes across different vibration frequencies to enhance the feedback for gamers." (New Xbox One Controller Increasing Haptic Feedback Offering, Precision Microdrives, https://www.precisionmicrodrives.com/?p=9168)

## F36 (not used)
Some controllers use another magnet sensor, called TMR, in their sticks.

- "The first 8BitDo controller to feature market-leading TMR joysticks" (Ultimate 2 Bluetooth Controller product page, 8BitDo, https://www.8bitdo.com/ultimate-2-bluetooth-controller/)
- Caveat: Maker's page; it does not explain TMR there.

## F37 (not used)
Stick drift can start when the wiper wears marks into its track, which changes the voltage.

- "Over time, the wiper scrubbing back and forth against the resistive pad creates imperfections, altering the voltage readings across the terminals" (Here's Why PS5 Joysticks Drift (and Why They'll Only Get Worse), iFixit, https://www.ifixit.com/News/48944/heres-why-ps5-joysticks-drift-and-why-theyll-only-get-worse)
- "a potentiometer relies on sliding part of the controller against a sensor to read resistance to measure the position. The more the wiper travels, the less reliable the center point becomes." (Can Hall Effect Sensors Stop Drift Forever?, iFixit, https://www.ifixit.com/News/60702/sega-solved-the-drift-issue-almost-30-years-ago-heres-how)
- Caveat: Second source is also iFixit, so not independent. iFixit calls it "the first potential cause".

## F38 (not used)
A tired spring or bits of dust can cause drift too.

- "the spring-loaded self-centering mechanism can stretch slightly, creating a new “neutral” point … Potentiometers are vulnerable to extreme temperatures, humidity, oxidation/corrosion, and yes, small particles." (Here's Why PS5 Joysticks Drift (and Why They'll Only Get Worse), iFixit, https://www.ifixit.com/News/48944/heres-why-ps5-joysticks-drift-and-why-theyll-only-get-worse)
- Caveat: iFixit's explanation, not a test.

## F39 (not used)
Alps rates this stick's sensors for 2,000,000 cycles.

- "Operating life Directions 2,000,000 cycles Center push 500,000 cycles" (RKJXV122400R product information (ThumbPointer stick controller), Alps Alpine, https://tech.alpsalpine.com/e/products/detail/RKJXV122400R/)
- "Right on page one of the product sheet is the operating life for the RKJXV’s potentiometers: 2,000,000 cycles." (Here's Why PS5 Joysticks Drift (and Why They'll Only Get Worse), iFixit, https://www.ifixit.com/News/48944/heres-why-ps5-joysticks-drift-and-why-theyll-only-get-worse)
- Caveat: Maker's rating for the RKJXV122400R; it does not mean the stick drifts at that point.

## F41 (not used)
The stick can tilt up to 23 degrees each way.

- "Operating angle Each direction 23° max." (RKJXV122400R product information (ThumbPointer stick controller), Alps Alpine, https://tech.alpsalpine.com/e/products/detail/RKJXV122400R/)
- Caveat: Alps RKJXV122400R.

## F43 (not used)
In Microsoft's sample setting, a left stick reading below 7849 out of 32767 is ignored.

- "#define XINPUT_GAMEPAD_LEFT_THUMB_DEADZONE 7849 … normalizedMagnitude = magnitude / (32767 - INPUT_DEADZONE);" (Getting started with XInput, Microsoft Learn, https://learn.microsoft.com/en-us/windows/win32/xinput/getting-started-with-xinput)
- Caveat: A provided default; games may pick their own.
