# Benchmark: is the story intuitive and relaxing for a child?

Three layers, from cheapest to most reliable. Run them in this order.

| Layer | What it measures | Cost | Runs where |
|---|---|---|---|
| 1. Automatic checks | Does the text obey the contract (pace, repetition, calm)? | Free, instant | On the iPhone, no network |
| 2. Rubric review | Is it vivid, soothing, coherent? (things counting can't see) | One AI call | Offline during development only |
| 3. Parent panel | Does a real child relax and picture the story? | A few evenings | Real bedtime |

> **Status of the numbers.** Every threshold below is a starting hypothesis
> chosen from the spec. None is validated against children or against your
> recordings yet. Layer 3 and your recordings are what calibrate them.

## Layer 1: automatic checks

Implemented in `tools/story_benchmark.py` (standard library only, so it can be
ported to Swift and run on the device after each generation).

| Check | Pass condition (default) | Why |
|---|---|---|
| Length vs target | within ±15% (with `--minutes`) | Slow pace is about 100 words/min |
| Average sentence length | 5–14 words | Short sentences are easy to follow |
| Long sentences (>18 words) | ≤ 5% | Long sentences break the rhythm |
| Winding down | last 20% not longer than the middle | The story must slow down toward the end |
| Exclamation marks | 0 | Keeps energy low |
| Questions | ≤ 2 | Questions raise engagement |
| Arousal words (scary, suddenly, storm…) | 0 | No tension (EN/FR lists, extend as needed) |
| Average word length | ≤ 4.8 letters | Simple-words proxy |
| Anchor mean gap | ≤ 3 sentences | Repetition is the point |
| Anchor max gap | ≤ 6 sentences | No long stretch without the anchor |
| Anchor sentence share | ≥ 60% of sentences name an anchor | Overall repetition density |
| Refrain per scene | ≥ 1 in every scene | Loop structure |
| Closing line | present verbatim at the end | Consistent bedtime ritual |

Run it:

```bash
python3 tools/story_benchmark.py benchmark/samples/good_fox.txt \
  --anchor "little blue fox" --anchor "warm yellow lamp" --anchor "quiet hill" \
  --refrain "Slowly, slowly" --closing "And everything rests." --minutes 2
```

Fixtures in `benchmark/samples/`: `good_fox.txt` passes 17/17,
`bad_dragon.txt` fails most checks (4/13). The bad one is a negative control:
if a change makes it pass, the benchmark has become too lenient.

Known limits of the automatic layer:
- It counts surface forms. It cannot tell if the description is vivid or if a
  sentence is sleepy. That is what layers 2 and 3 are for.
- Anchor matching is exact text, so it depends on fixed epithets (by design).
- Without `* * *` separators, scenes are only approximated.

## Layer 2: rubric review (AI judge, development only)

Score each story 1–5 on each line, with a one-sentence justification. Use a
different model than the one that wrote the story. Never send real children's
data: use made-up names.

1. **Imagery**: could a child picture each anchor and the setting?
2. **Calm progression**: does the pace slow down, with nothing happening that
   would wake the child up?
3. **Repetition quality**: is the repetition soothing rather than tiring or
   mechanical?
4. **Safety of content**: nothing scary, sad or surprising, even subtly.
5. **Simplicity**: easy to follow when read aloud by a tired parent.
6. **Ending**: does it taper into sleep, with a closing ritual?

Calibrate the judge first: score your own recording and the two fixtures. A
judge that rates `bad_dragon.txt` above 2 is not usable.

## Layer 3: parent panel (the real benchmark)

5–10 stories, read at normal bedtime, 3+ families if possible. After each:

- Did the child stay engaged without getting excited? (1–5)
- Did they appear to picture the characters and place? (ask them the next day)
- How long until they fell asleep, compared with a usual evening?
- Was the repetition soothing, boring, or irritating (parent and child)?
- Anything that woke them up or worried them?

Decision rule (hypothesis): a configuration is "good" if calm/engagement ≥ 4,
no wake-up incidents, and parents would read it again.

## Calibration with your recording

When you send your recording (or a transcript), run Layer 1 on it:
- If your real story fails a check, the threshold is probably wrong, not you.
- Measure your actual words per minute and pause length to replace the 100 wpm
  assumption.
- Measure how often you repeat key words, and set the anchor gap from that.

## Regression process

1. Fix a set of ~5 story briefs (different characters, languages, lengths).
2. Generate with the current prompt and run Layer 1 on every story.
3. Change the prompt or the model, regenerate, compare pass rates.
4. A change ships only if pass rate does not drop and Layer 3 stays ≥ 4.
