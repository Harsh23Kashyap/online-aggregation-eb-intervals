# UI spec: online aggregation interval study

## Audience and job

A database researcher or a graduate reader who knows SQL and has heard of approximate query answers. In under a minute they should learn what the 1997 paper set out to do (show a running answer to an aggregate query with a shrinking confidence interval), whether our reimplementation kept the paper's ordering, and what our extension measured: how many fewer tuples a variance-adaptive interval needs to reach the same half-width for a small group. Then they pick one saved case, read its evidence and export a note that a checker accepts.

## Visual direction

- Product: a reproduction and one extension of the online aggregation paper, read on one page.
- Character: patient, exact, a little dry.
- World: a running query readout printed on fanfold line-printer paper, with pale green bands and a violet carbon ink. The paper's own interface (Figures 1 to 3) showed a running estimate and its interval for each output group.
- Signature: the running-interval row. Each case is drawn as a group row from the paper's readout, with an interval bracket whose half-width is set against the 0.05 stop line.
- Accent: carbon violet #6b4f9e, used for the extension result and the selected case only.

## Type pairing

Charter headings and text (system serif, reads like a technical report), Avenir Next for labels and controls, SF Mono (ui-monospace) for figures, tuple counts and evidence paths. Tabular figures everywhere a number sits in a column.

## Palette with contrast

Light: paper #fbfaf5, greenbar band #eef3ea, ink #1f2421, muted ink #4c5550, hairline #c9d1c8, accent #6b4f9e. Dark: paper #141714, band #1c221d, ink #e8ece6, muted ink #b3bcb4, hairline #3d463f, accent #b9a6e3. Every text and line pair is declared in palette.json and checked by the QA runner (text 4.5:1, ui lines 3:1).

## Spacing

4px base, steps 4, 8, 12, 16, 24, 32, 48. Body measure 68ch. Section gap 48, group gap 16, row gap 8.

## Layout archetype

Readout split: the first screen holds the question and the paper's result on the left, our measured result and its control on the right as two printed rows, then one action (inspect a case). Below: the paper half and our half under headings that name their setting, the one measured chart, then the case bench (case list, evidence sheet, compare picker, checkpoint step-through, export), then closed disclosures for methods and limits, evidence and sources.

## Signature visualisation

A ratio ruler, drawn as a printed row: a horizontal axis of "times fewer tuples than equation (1)" with a break-even tick at 1.0 and the protocol's target tick at 2.0. The low-variance median 4.470 sits as a violet mark with its 4.294 to 4.640 range as a bracket; the maximum-variance median 0.837 sits as an ink mark left of break-even. This is the one measured chart.

## Control states

Buttons and the case list: rest (hairline border, ink text), hover (band fill), focus (3px outline in ink), pressed or selected (accent left rule plus aria-pressed or aria-current), disabled not used. Loading text with aria-busy, an explained error with Retry.

## Motion

One user-started step-through over the four checkpoints n = 100, 500, 1,000 and 5,000 for the selected case. Finite (four steps), pausable, pauses when the tab is hidden, and replaced by the final static state under reduced motion (the Play control is hidden). No load animation.

## Copy tone

Plain declarative sentences with denominators. No exclamation marks, no hype. Headings name their setting, for example "Paper setting: Query 5, group S, equation (1)" and "Our extension: empirical Bernstein interval, low-variance and maximum-variance tables".

## References used

1. The paper's Figure 2, an online aggregation interface with one running estimate and interval per output group: set the row signature and the case list.
2. Line-printer greenbar paper: set the banded neutral surface and the mono figures.
3. Tufte's range-frame and dot-dash plots: set the ratio ruler with only two reference ticks.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): checked quiet chrome, one accent, no uppercase tracked labels.
