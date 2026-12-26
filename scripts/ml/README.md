# Trace -> units model (Colab recipe)

What it is: a small model (about 1.5M parameters) that reads a pen path and writes the Grascii unit sequence, then finds where each unit starts and ends along the path. Trained on the 17,766 traced dictionary forms; Grascii is the answer key.

Why path and not picture: the points are in pen order, so the alignment between points and units only runs forwards. That is what makes unit boundaries recoverable. A picture model (e.g. gregg-vision) can be added later as an independent checker.

## Run it on Colab (free GPU: Runtime > Change runtime type > T4)
1. Upload `grascii-traces.jsonl.gz` and the latest patch zip containing the whole `scripts/ml` folder (Colab forgets uploads when it disconnects, so upload both again after a disconnect).
2. Checks that need no GPU:
   `!python scripts/ml/test_align.py`
   `!python scripts/ml/prepare_dataset.py --traces grascii-traces.jsonl.gz --out ml_data.pkl`
3. Smoke test (a minute): `!python scripts/ml/train_path_ctc.py train --traces grascii-traces.jsonl.gz --out smoke --smoke`
4. Real run: `!python scripts/ml/train_path_ctc.py train --traces grascii-traces.jsonl.gz --out run1`
5. `!python scripts/ml/train_path_ctc.py align --out run1`
6. `!python scripts/ml/train_path_ctc.py stage2 --out run1`
7. Look at a few words: `!python scripts/ml/train_path_ctc.py show --out run1 --words hurry,tree,best`

Send back: the printed val/test numbers from step 4, the "boundaries moved" lines from step 6, and `run1/spans_stage2.jsonl`.

## Read the results like this
- TER = token error rate (edits per true token); exact = whole word right. These are honest: splits keep word families and identical outlines together.
- Boundaries have no answer key in the dataset. Judge them on a sample you mark by hand. Stage 1 (CTC) puts unit *centres* right but edges only roughly; stage 2 sharpens them, and the "boundaries moved" count falling toward 0 means it has settled (it does not prove it is right).
- Only single-stroke forms are used for training (2,571 multi-stroke forms are held back until the order of their pieces is checked).
- The training script was written without a GPU or PyTorch available, so the first run may hit a bug: paste the traceback back.

## Version 2 (patch 9)
Changes after reading run 1 (test: 8.7% token errors, 74% of words exact):
- **Dots are now an input.** Run 1 could not see the dot, so it could not tell A from A&' (a circle with its dot): 18 of its 660 errors.
- **Real size is now an input** (x_abs, y_abs, arc_abs). Run 1 saw the shape scaled to the word, so long-versus-short pairs (B/P, T/D, S/SS) were hard: B->P and TD->D were among its most common mix-ups.
- **Finer sampling** (96 steps per word-extent, was 64): small circles (E, A) were the most often missed units (64 of 297 misses).
Compare run 2 against run 1 on the same test words (the splits are identical).
Known limit: only about a quarter of A&' forms have a dot found in the trace (the dot is often filled into the circle), so that confusion will only partly go away.

## Version 3 (patch 10): checking boundaries by hand, then learning from it
Run 1 showed the weak point is where units start and end, not which units they are. The dataset has no boundaries, so the model's
own guesses can lock in mistakes (e.g. a circle swallowing the stroke after it). Fix: check some words by hand.
1. Open `spans.html` (link at the top of the dictionary review). Each word shows its pen path in colour, one colour per unit; drag the white handles, or tap Looks right. Export and upload the file to `data/inbox/`.
2. The build run files your checks in `data/grascii/span-events.jsonl` and compiles `data/grascii/spans.gold.jsonl`.
3. Score the model honestly: `python scripts/ml/eval_spans.py --gold data/grascii/spans.gold.jsonl --pred run1/spans_stage1.jsonl run1/spans_stage2.jsonl` (the 'random only' line is the unbiased one).
4. Teach it: `train_path_ctc.py stage2 --out {OUT} --epochs 20 --lr 1e-3 --tag stage2g --gold data/grascii/spans.gold.jsonl`. About 70% of your checked words teach the model (counted 8 times over); the other 30% are held back and scored after every round.
`make_span_queue.py` picks the next batch of words once the first is done (it skips words already checked).
