# Messung

## geräte

spectrum analyzer e4407B hp

## Inbetriebnahme

499 Ohm widerstand für ILIM am LDO hatte den falschen Wert, 499k Ohm. Wurde durch 360 Ohm ersetzt.

Zirkelbezug am Load Management:

Enable signal benöigt schalterstellung UND digital pin. Pin header wird mit ausgang des LDO 3.3V high signal eingestellt. Ohne LDO kann kein Jumper gesetzt werden. Außerdem liegt ein line drive buffer zwischen dem pin header für power enable und dem IC pin. dieser benötigt ebenfalls 3.3 V. Der LDO liegt hinter dem Load management. wurde überbrückt mit 5v raw power.

am ende wurden wie erwartet 5v und 3.3 V an den rails gemessen.

## PLL


## Transmitter




## aktuelles problem

smt debug pins können nicht verlässlich gelesen werden. es ist zumindet irgendein sinussignal zu erkennen an J601.

tx input 0db kommt mit -40 db an.

tx ouput hat -18 db peaks bei 2.42, 4.84 GHz ohne tx input und terminiert auf 50 Ohm.
PA enable auf LOW lässt die frequenzen verschwinden. Aber jeder andere output geht auch weg. 

PLL enable pin funktioniert. kann über wärmeabgabe gespürt werden.

load management hat einen fehler, wird überbrückt.

receiver pfad: fehlendes bauteil muss kurzgeschlossen werden.

pll lock detect hat 0 V und ist mit GND kurzgeschlossen.

### steps

- irgendwie J601 messen
- kurzschluss lock detect zu gnd ausschließen
- J301 irgendwie tx input erkennen
- receiver fehlendes bauteil kurschließen





## komische frequenzen

alle sma pins sind floating. wenn das spectrum analyzer eingang floating ist, wird kein peak erkannt. wenn das spectrum analyzer mit der pcb verbunden wird und der strom abgestellt wird, ist kein peak zu sehen. noise floor ca -50 dBm bis -60 dBm

wenn die platine eingeschalten wird und die PLL ausgeschaltet ist:

- rx out: 2.419 ghz -40 dBm
- tx in: 2.421 -27 dBm
- rx in: 2.421 GHz -39 dBm
- tx out: 2.421 ghz -18 dBm

wenn die pll enabled wird: PLL lock detect pin is low 0V. Die beiden ausgänge der PLL zeigen 1.8 V.

Der txco hat ein sägezhanmuster mit einer einer periode von etwas weniger als 40ns. High value ist etwa 700 mV, low ist etwas 450 mV. nach den transistoren gleiches signal, spannungspegel 1.5 bis 1.8 V

ausgang der PLL ist 1.85 mit peak to peak 40 mV. 

an jedem rf output/input, am pll output, sogar and GND test points ist ein signal zu erkennen: etwas alle 1.5 µs ein sinus signal pulse, abnehmende amplitude. der puls ist etwas 100 ns lang. peaks bei 10 mV, -10mV. sind nur zu erkenne, wenn strom an der platine angeschlossen ist. sind auch da, wenn PLL und PA ausgeschalten sind. eine sinusschwing hat eine periode von etwa 12 ns.

dieses signal ist vermutlich nicht das gemessene 2.42 GHz signal.


## pll:

pll zeigt lock an