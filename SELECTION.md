# Paper selection

Speed-first rule (1 Dec): at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 passed, so candidate 2 was not gated.

## Candidate 1: Online Aggregation

- Venue and year: ACM SIGMOD 1997, Tucson. DOI 10.1145/253260.253291.
- Authors: Joseph M. Hellerstein (first author, Computer Science Division, UC Berkeley), Peter J. Haas (IBM Almaden Research Center), Helen J. Wang (Computer Science Division, UC Berkeley). Verified from the PDF title block.
- Open-access URL: https://dsf.berkeley.edu/papers/sigmod97-online.pdf (12 pages, sha256 517f712b94fa262488ed945e502530c472c8746d965cf806060b4aaa58dd725a). Also linked from the author homepage as db.cs.berkeley.edu/papers/sigmod97-online.pdf.
- Code and license: no code released with the paper. The prototype was a modified Postgres95 1.3 with a Tcl/Tk client; neither is needed. The estimator is reimplemented from equations (1) and (3) and the index striding description in Section 3.2.3, so no third-party license applies.
- Data and license: the paper used University of Wisconsin enrollment data (table enroll, 1,547,606 rows, 16 colleges). It is not released with the paper and not linked from the pages checked. The reproduction uses synthetic data with the stated row count and group sizes (group L 925,596 rows, group S 15,619 rows), generated with numpy.
- Feasibility gate:
  - Authorship: pass (first author).
  - Access: pass (open PDF on the author's site).
  - Artifact: pass by reimplementation; the mechanism is two closed-form intervals and a round-robin schedule.
  - Data: pass with synthetic data; the original table is unavailable, recorded as a fidelity limit.
  - Compute fit: pass. One run samples orderings of 1.5 million values with numpy; estimated well under 1 minute per configuration on a CPU, so the primary experiment plus a clean rerun fits in 30 minutes.
  - Scale: pass. The effect in Figures 6 and 7 (index striding shrinks the small group's interval faster than a sequential scan in random order) depends on the group's share of the table, which the synthetic table keeps at full size.
  - Timing caveat: the paper's x-axis is wall-clock seconds on 1997 hardware. The reproduction measures interval half-width against tuples retrieved, so it is not a wall-clock timing study.
- Substance scores: scientific value 24/30, centrality 22/25, headroom 14/20, scale invariance 13/15, application and fit 8/10. Total 81/100.

## Candidate 2: Scalable Atomic Visibility with RAMP Transactions

- Venue and year: ACM TODS 2016, linked from the author homepage as papers/ramp-tods2016.pdf.
- Not gated: candidate 1 passed first, so authorship, license and compute were not checked for this paper.

## Chosen paper

Chosen paper: Online Aggregation (Hellerstein, Haas, Wang, SIGMOD 1997). It is the first candidate and passed every gate item. It matches the field hint (an online-aggregation estimator on synthetic data with numpy) and needs no compiled toolchain.
