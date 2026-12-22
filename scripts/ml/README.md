# Trace -> units model (Colab recipe)

What it is: a small model (about 1.5M parameters) that reads a pen path and writes the Grascii unit sequence, then finds where each unit starts and ends along the path. Trained on the 17,766 traced dictionary forms; Grascii is the answer key.

Why path and not picture: the points are in pen order, so the alignment between points and units only runs forwards. That is what makes unit boundaries recoverable. A picture model (e.g. gregg-vision) can be added later as an independent checker.

## Run it on Colab (free GPU: Runtime > Change runtime type > T4)
1. Upload `grascii-traces.jsonl.gz` and the `scripts/ml` folder (or mount Drive).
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
