# Bedtime story spec — slow, looping, imagery-first

Goal: a story that helps a child **imagine** the characters and the setting,
and then fall asleep. Progression is deliberately slow. Key words come back
often. Nothing surprising happens.

This spec is model-agnostic. It defines the story contract (structure + rules),
the prompt, and an on-device quality check.

## 1. Principles

1. **Slow by default.** Very little happens. One small step per scene.
2. **Loop and repeat.** Key words and one short refrain return again and again.
3. **Paint, don't push.** Describe the characters and the decor with the senses
   (colour, light, sound, touch, warmth, smell) so the child can picture them.
4. **Calm down over time.** Sentences get shorter and softer toward the end.
5. **No tension.** No danger, villain, loss, surprise, twist or cliffhanger.

## 2. Structure (fixed skeleton)

| # | Part | Share of text | What happens |
|---|------|---------------|--------------|
| 1 | Settling-in | ~8% | A gentle opening line, one slow breath, the child is invited to picture the scene. |
| 2 | Anchors | ~15% | Introduce the **anchors** one by one, slowly, with full sensory description. |
| 3 | The slow journey | ~60% | 3–4 scenes. Every scene follows the loop below. |
| 4 | Winding down | ~12% | The pace slows further, the anchors "go to sleep" one by one. |
| 5 | Closing ritual | ~5% | The same short closing line every time ("…and everything rests."). |

### Anchors

3 to 4 anchors, chosen up front, and **never added to later**:

- 1 character (e.g. *the little blue fox*)
- 1 place (e.g. *the quiet hill*)
- 1–2 sensory objects (e.g. *the warm yellow lamp*, *the soft grey cloud*)

Each anchor has a **fixed epithet** (adjective + noun) used the same way every
time. "The little blue fox" is never "the fox", "the animal" or "he" in the
repetition lines. This is what lets the child recognise and picture it.

### Scene loop (repeat for every scene in part 3)

1. **Arrive**: name the place with its fixed epithet.
2. **Notice**: 2–3 sensory details, one sense at a time.
3. **One small step**: the character does one tiny, soft action.
4. **Refrain**: a short fixed line returns (e.g. *"Slowly, slowly, the little
   blue fox walked on."*).
5. **Echo**: recall the previous scene's anchor in one sentence, then continue.

## 3. Repetition rules (these are the point)

- Every anchor appears **at least once every 3 sentences** in parts 2–3.
- The refrain appears **at least once per scene** and in the closing ritual.
- Re-use the same descriptive words for the same anchor ("warm", "yellow",
  "soft") instead of inventing synonyms.
- Cumulative echoes are welcome: "the little blue fox, by the warm yellow
  lamp, on the quiet hill…".
- Do not introduce new characters, places or objects after part 2.

## 4. Pace rules

- Short sentences, mostly 6–14 words. Shorter again in part 4.
- Soft, concrete words. Few adjectives per noun (1–2), but consistent ones.
- Paragraph breaks and "…" mark pauses; one idea per paragraph.
- No exclamation marks. No questions to the child that excite them
  (a calm "can you picture it?" is fine, once or twice).
- Length is a parameter. Reading slowly is about **100 words per minute**:
  5 min ≈ 500 words, 10 min ≈ 1000 words, 15 min ≈ 1500 words.

## 5. Prompt (system)

```text
You write bedtime stories read aloud to a young child by a parent.
The story must be SLOW, REPETITIVE and CALM, so the child can imagine the
characters and the setting and then fall asleep.

Follow this contract exactly:

STRUCTURE
1. Settling-in (~8%): one gentle opening, one slow breath.
2. Anchors (~15%): introduce the anchors one by one with sensory detail.
3. Slow journey (~60%): 3-4 scenes, each = arrive, notice (2-3 senses),
   one tiny soft action, the refrain, an echo of the previous scene.
4. Winding down (~12%): even slower, anchors go to rest one by one.
5. Closing ritual (~5%): end with the exact closing line given.
Separate blocks with a line containing only "* * *": one block for
settling-in + anchors, one block per scene, one block for winding down +
closing. (The app renders the separator as a longer pause, and the benchmark
uses it to find the scenes.)

ANCHORS
- Use only the anchors provided, each with its FIXED EPITHET, written the
  same way every time. Never replace an epithet with a pronoun or synonym
  in repetition lines. Never add new characters, places or objects.

REPETITION
- Each anchor appears at least once every 3 sentences in parts 2 and 3.
- The refrain appears at least once in every scene and in the closing.
- Reuse the same descriptive words; do not vary them for style.

PACE AND TONE
- Short sentences (6-14 words), shorter near the end. One idea per paragraph.
- Use "..." and blank lines for pauses. No exclamation marks.
- No danger, conflict, villain, surprise, twist, loss or cliffhanger.
- Positive, safe, warm. Nothing scary, even gently.
- Aim for the requested length. Slow reading is about 100 words per minute.

Return only the story text, nothing else.
```

User message (filled by the app):

```text
Language: {language}
Child's nickname (optional): {nickname}
Length: {minutes} minutes (about {words} words)
Anchors:
- character: {character_with_epithet}
- place: {place_with_epithet}
- objects: {object_1_with_epithet}, {object_2_with_epithet}
Refrain: "{refrain}"
Closing line: "{closing_line}"
```

## 6. On-device quality check (no extra API call)

After generation, the app verifies the contract locally and, if it fails,
regenerates once with a corrective instruction:

- Each epithet appears ≥ N times (N scales with length).
- Largest gap between two mentions of any anchor ≤ ~3 sentences in parts 2–3.
- Refrain appears ≥ 1 time per scene and in the closing.
- Closing line is present verbatim.
- No exclamation marks; average sentence length within range.
- Word count within ±15% of the target.

## 7. Settings the user can tune

- Length (5 / 10 / 15 min).
- Pace: *Very slow* (default) / *Slow*. Very slow = shorter sentences, more
  repetition, more sensory detail per scene.
- Repetition level: *High* (default) / *Medium*.
- Anchors and refrain: suggested by the app, editable by the parent.
- Optional: read aloud with a text-to-speech voice at a reduced speed.

## 8. To validate with real use

- Generate 3 stories and have a parent read them aloud at normal bedtime.
- Check: does the child picture the anchors? Do they relax? Is the repetition
  soothing or tiring? Tune the "every 3 sentences" and refrain frequency.
- Age range and language need to be confirmed (see open questions).
