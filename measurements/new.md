# Messung

es gibt 3 messmethoden, um den spectrum analyzer anszuschließen
1. pcb sma pin an sma kabel 
2. pcb smt pin and smt kabel und sma converter
3. oszillator probe mit gnd pin, bnc anschluss and bnc zu sma converter.

es ist davon auszugeehen, dass messmethode 3 am unzuverlässigsten ist. für messmethode 2 wurde zwar der richtige smt kabel verwendet, aber es lässt sich nicht sicher anbringen und muss mit der hand festgehalten werden.

der spektrum analyzer hp e4407b ist auf 
- ref -5 dbm
- atten 5db
- log 10db
- start 0 hz
- stop 3 ghz
- res bw 3 mhz
- vbm 3 mhz
- sweep 5 ms, 401 pts
eingestellt.

die PLL wurde auf 1.6 GHz mit 5 dBm eingestellt.

alle terminierungen und kabel sind 50 ohm

## Power Amplifier

Auch ohne irgendeinen anschluss der inputs und mit ausgeschaltener PLL zeigt sich am tx debug smt pin mit messmethode 2 eine frequenz bei 2.465 ghz mit -9.8 dbm. harmonische vielfache davon sind ebenfalls zu sehen.

PLL einschalten, transmitter eingang aktivieren mit 850 mhz, etc hat keinen einfluss, der ton bleibt bestehen.

aber wenn der PA enable pin auf LOW gesetzt wird, verschwindet das signal. wenn die platine ausgeschlaten wird, verschwindet das signal ebenfalls. 


## Oscillator
TCXO zeigt eine dreiecksschwingung am lötbein.
dc anteil ist 0 v
schwinungen von +- 100 mV
periode fast 40 ns
das spektrum zeigt bei 26.5 mhz -17.17 dbm. messmethode 3. span und frequnez wurde hier angepasst.

pll debug smt pin zeigt ein sinussignal mit vmin=0v, vmax=250mv
das spektrum zeigt -64.27 dbm bei 1.5998 ghz. messmethode 2.

das pll lock output signal ist aktiv.

## transmitter

der signalgenerator wird mit 850 mhz und 7.8 dbm eingetsellt.

mit messmethode 3 zeigt sich am tx in sma pin ein signal von 850 mhz und -17.5 dbm.

der smt debug pin, messmethode 2, zeigt -10 dbm bei 2.511 ghz.

der sma tx out pin zeigt bei mit messmethode 1 -18 dbm bei 2.43 ghz.

## receiver

der signalgenerator wird auf 2.45 ghz mit 1 dbm eingestellt.

der rx in sma pin zeigt mit messmethode 3 -23dbm bei 2.453 ghz

am debug pin mit messmethode 2 nach der LNA zeigt sich -48 dbm bei 2.45 ghz

am rx out ist mit messmethode 1 kein relevantes signal bei 850 mhz zu erkennen.  bei 2.43 ghz liegen -45 dbm an.

## digital io

- pa enable kann mit jumper auf high/low gesetzt werden.
- pll enable funktionier ebenfalls.

## todo:

- kabel und spectrum analyzer kalibrieren mit signalgenerator und bekannter frequenz
- messmethode 3 umgestalten mit z.\,B. aktiven tastkopf. 
- load management IC fixen
- receiver pfad fixen
- pa ringing validiern
-  