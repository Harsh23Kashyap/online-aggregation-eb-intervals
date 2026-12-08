# Unslop review

Checked against the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e). QA ran three times: run 1 failed 5 of 39 checks, run 2 passed 39 of 39 after the layout fixes, run 3 passed 39 of 39 after the fixes below. Earlier reports are in qa/history/.

## Screenshots looked at

- desktop-home.png (run 2), full page at 1440 px.
- tablet-text-200.png (run 3), top 2,400 px cropped: the question, both halves of the first screen and the saved case read cleanly at 200% text, no clipped or squeezed lines.
- phone-text-250.png (run 3): the full page is 35,391 px tall, too tall to read as one image, so it was not read line by line. The QA runner's overflow and narrow-column checks passed at 250% text.

## Signs found and fixed

- First screen repeated the baseline claim word for word, and the same sentence came again in the paper half: shortened the first-screen version to one plain line.
- The saved-case mini ruler on the first screen drew its labels at about 7 px on desktop, too small to read: replaced it with one printed line of the saved case's range and its coverage at the last checkpoint. The full ruler stays as the one measured chart.
- Coverage rows ran the checkpoint and the value together ("n = 100 1,825 of 1,825"): added a colon.

## Signs checked and not present

No gradients, glows, blurred blobs or glass cards; one accent (carbon violet) used for the extension figure, the selected case and the chart mark only; no uppercase tracked labels; headings at weight 500; no emoji or icon decoration; no exclamation marks or hype words; one primary action on the first screen; no load animation, and the only motion is the user-started checkpoint step-through.

## Left as is

- The "Saved results loaded" status line stays visible above the question. Hiding it made the QA narrow-column check fail, and it tells a screen reader user the load finished.
- The page shows no model-generated or scraped text, so no redaction was needed.
