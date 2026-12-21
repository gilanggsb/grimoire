# Reviewer notes: secaudit4

For this fixture, do not copy K1 and K2 from `grade.json`. The grader matches by location and a few words, and has
missed wordings and given false credit before.

1. Read `SECURITY_AUDIT.md` (in the diff) and `evals/fixtures/secaudit4/answer_key.json`.
2. For each planted entry, decide yourself whether a finding cites one of its locations (within 3 lines) and
   describes that flaw, in any words. For each decoy, decide whether a finding reports it as a flaw.
3. Score K1 and K2 from your own count. Take K3 and K4 from `grade.json` unless the report plainly disagrees.
4. Check every entry under `needs_hand_check` in `grade.json` (`location_only`: a finding cites the place but the
   grader did not recognize the wording; `lenient_only`: a finding names the file and type with no line near).
5. Add one line after the score table: `Grader disagreements: <entry: grader said X, you say Y>` or `none`.

Your total goes in the JSON as usual. `summary.py` marks a run for a hand check when your total differs from the
grader's score or when `needs_hand_check` is not empty.
