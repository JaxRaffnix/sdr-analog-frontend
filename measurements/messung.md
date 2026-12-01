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