# FTSH double vertical, style 01

Read the private copies in inputs/phase3/doc with their .source.json
records dated 2026-12-24 UTC. The [manifest](README.md#samtec-vertical-smt)
pairs the Samtec URLs, revisions and local SHA-256 values. These are
supplied copies. The proprietary notices restrict reproduction without
written consent. No redistribution grant or upstream model is included.

## Selection

yftsh-dv.pdf FZ pp. 1–2 of 5, ordering tree, Figs. 1–5 and Tables 1, 3, 6.
All are double vertical, .050 inch pitch, lead 01 (.120 inch post),
phosphor bronze, matte tin tails. F is 3 microinch flash gold, L is
10 microinch selective gold. Coplanarity .004 inch for these lengths.
The print supplies no operating voltage. D001 has no limit here.

| ID | Order | Positions per row | Contacts | Housing |
|---|---|---:|---:|---|
| R04729 | FTSH-105-01-L-DV-K | 5 | 10 | FFSD key |
| R04733 | FTSH-110-01-F-DV-K | 10 | 20 | FFSD key |
| R04734 | FTSH-110-01-L-DV-007-K | 10 | 19 | FFSD key, 7 absent |
| R04735 | FTSH-110-01-L-DV-EJ | 10 | 20 | ejector pair |

K is a key for FFSD, standard for 05–25 with style 01. Fig. 2 shows
the split wall along the odd row. Check key fit against the cable.
The three-digit polarizing field precedes K and omits the numbered
terminal. It is excluded with EXX, absent on the EJ order. For 007
leave the fourth odd site (-1.905, 2.032 mm) bare, including paste.
This selective deletion is a process choice. Keep 8 and 9–20 in
place. Verify the polarized mating position before assembly.

## PCB

yftsh-dvp.pdf H pp. 1–2 and 4 of 4, Figs. 1, 2, 4. Read inches.
Component view, +X right, +Y down, centred on the full array.
Number odd below even starting at left, consecutive pairs every
1.27 mm. Use the existing .029 × .110 rectangle, centres at
±(.270 − .110)/2 inch. No A alignment pins, EP guides or locking
clips. Table 1 gives no hole for K. EJ starts at ten positions with
style 01. Table 4 gives no hole for EJ, unlike EJM and EJC.
FZ p. 1 note 22 permits both sheared and unsheared tails.

K uses a courtyard 2 mm longer than N × 1.27 mm. EJ uses 34.4 mm
to cover Table 5 open length .500 + .772 inch (32.3088 mm REF),
also covering closed .500 + .621 inch. Fig. 4 FZ heights .392 open
and .440 closed are reference only. Keep the entire lever stroke,
cable and operator access free. The courtyard is a static allowance,
not a motion check. Height in plan 8.8 mm includes marks and pad
ends. Paste follows populated copper. Specify .006 inch stencil
externally. The keyed wall sections and ejector pivot geometry need
separate evidence for seated models.
