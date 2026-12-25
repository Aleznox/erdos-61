# Erdős #61 — T_H(4) for every eight-vertex graph H

One small, fully re-checkable claim, extending the six- and seven-vertex
table of submission mds6c7 (VERIFIED, 23 Dec 2026) to eight vertices.

For a graph H, T_H(4) is the least N such that every induced-H-free graph
on N vertices contains K4 or an independent set of size 4. A (4,4)-graph
contains neither. Eight-vertex graphs are encoded by a canonical 28-bit
code (minimum adjacency bitmask in pair order 01,02,…,67 over labellings
with nondecreasing degree sequence), written in hex; `data.json` lists
the relevant codes and witnesses.

## Claim

Of the 11,117 isomorphism types of graphs on eight vertices:

- **T_H(4) = 18 for 10,931 types** — those not induced in the Paley graph
  P17 (186 types are induced in P17; the verifier recomputes the set).
- **T_H(4) = 17 for 62 types** — induced in P17 but not in b16, the
  (4,4)-graph on 16 vertices that is not P17 minus a vertex
  (graph6 `Ov?IXZIhlRWjUXL[iphst`, adjacency in `data.json`).
- **T_H(4) = 16 for 116 types** — induced in both, with an explicit
  H-free (4,4)-graph on 15 vertices for each (`data.json`).
- **T_H(4) = 15 for 8 types** — `8eb2c48 b37cd58 d757c70 db97670
  de92c48 e56d120 e734310 eceba60`: an H-free (4,4)-graph on 14 vertices
  for each, and no H-free (4,4)-graph on 15 vertices (SAT/CEGIS proof
  rerun by the verifier).

No eight-vertex graph has T_H(4) ≤ 14.

## Cited inputs (declared, not reproved here)

- R(4,4) = 18 and uniqueness of the (4,4)-graph P17 on 17 vertices
  (Greenwood–Gleason; Kalbfleisch), giving "T_H(4) = 18 iff H is not
  induced in P17" as in mds6c7, Lemma 3.
- Exactly two (4,4)-graphs on 16 vertices (McKay's catalogue,
  recomputed in mds6c7), giving "for H induced in P17, T_H(4) = 17 iff
  H is not induced in b16" as in mds6c7, Lemma 4. The verifier checks
  b16 is a (4,4)-graph not isomorphic to P17 minus a vertex (648 vs 186
  induced eight-vertex types); completeness of the pair is cited.
- 11,117 isomorphism types of graphs on eight vertices (standard
  enumeration).

Everything else is recomputed by the verifier from the definitions.

## Verification

`python3 verify_erdos61.py` — needs a C compiler and python-sat
(`pip install python-sat`); a few minutes (the eight UNSAT proofs run
in parallel). It compiles the bundled `types8.c` / `contains8.c`,
recomputes the induced type sets of P17 and b16, checks every witness
is a (4,4)-graph avoiding its H, reruns the SAT/CEGIS UNSAT proofs on
15 vertices for the eight T = 15 codes (edge variables, no-K4/no-I4
clauses, degree bounds 6–8 from R(3,4) = 9, lex-leader symmetry
breaking for adjacent transpositions, one clause per induced copy of H
found in each model), and runs negative and sensitivity controls.
Ends PASS/FAIL.

Witnesses were found by the same CEGIS search (SAT model, add a clause
per induced copy of H, repeat); how they were found is irrelevant to
checking them. The eight UNSAT results were also reproduced with a
second solver (CaDiCaL 3.0.0) for three of the eight codes before a
time limit, and the lex-leader encoding was validated by brute force
on all short literal sequences (265,716 cases, no mismatch).

## Scope / novelty

Finite level-four table only; nothing about the Erdős–Hajnal exponent.
mds6c7 determined T_H(4) for every six- and seven-vertex H and stated
the two lemmas used here; no eight-vertex table was located in the
December 2026 submissions or in web search on 25 December 2026. No
claim of absolute bibliographic novelty.

## Disclosure

Prepared with AI assistance (Mega, Muse Spark 1.3 by Meta), directed
and approved by Aleznox. MIT license.
