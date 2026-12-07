# PCB Assembly and Startup

192 Components have been placed and soldered to the PCB. For the SMD parts, a reflow oven was used. THT parts were soldered by hand.

For reworks and fixes, it is recommended to use a hot air gun and a heating pad.

## Assembly

Some components were ordered with the wrong value or package. ALternatives could either be bought or common components were used from lab storage.

DMP3068L-7 was replaced with DMP3068L-13

FL301, FL402: SYBP-92+ is on backorder as of 2016-12-07. 

R502, R504 are DNI

fl401 und fl402 ausgetuascht. beim kurzschluss mit mulimeter messung kam aus beiden rauch raus.

fehelender receiver bandpass kurzgeschlossen.

Zirkelbezug am Load Management:

Enable signal benöigt schalterstellung UND digital pin. Pin header wird mit ausgang des LDO 3.3V high signal eingestellt. Ohne LDO kann kein Jumper gesetzt werden. Außerdem liegt ein line drive buffer zwischen dem pin header für power enable und dem IC pin. dieser benötigt ebenfalls 3.3 V. Der LDO liegt hinter dem Load management. wurde überbrückt mit 5v raw power.

am ende wurden wie erwartet 5v und 3.3 V an den rails gemessen.


## Startup

5V dc 2A Barrel Jack

muss kompatibel sein mit [PJ-063AH](https://www.mouser.de/de/ProductDetail/Same-Sky/PJ-063AH?qs=WyjlAZoYn51bQfA53nMcVA%3D%3D).
- Durchmesser Innenkontakt 2 mm
- Durchmesser Außenkontakt 6.5 mm
- Max 8 A, 24 V
- Jack Male Pin

Set the digital pins high with e.g. jumpers to the power rail:
- `power enable` is active high
- `pll down` is active low
- `pll enable` is active high