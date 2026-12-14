#!/usr/bin/env python3
"""Bedtime story benchmark: automatic checks (stdlib only, no network).

Usage:
  python3 tools/story_benchmark.py story.txt \
      --anchor "little blue fox" --anchor "warm yellow lamp" \
      --refrain "Slowly, slowly" --closing "And everything rests." \
      [--minutes 10] [--scenes 3] [--lang en|fr] [--json]

Exit code 0 = all checks passed, 1 = at least one failed.

All thresholds below are starting hypotheses, NOT validated values.
Calibrate them against real recordings and parent feedback.
"""
import argparse
import json
import re
import sys
from statistics import mean

THRESHOLDS = {
    "avg_sentence_words": (5, 14),      # mean words per sentence
    "long_sentence_ratio_max": 0.05,    # share of sentences > 18 words
    "winding_down_ratio_max": 1.0,      # last-20% avg sentence length / middle avg
    "exclamations_max": 0,
    "questions_max": 2,
    "arousal_words_max": 0,
    "anchor_mean_gap_max": 3.0,         # sentences between mentions of an anchor
    "anchor_max_gap_max": 6,
    "anchor_sentence_share_min": 0.6,   # share of sentences naming >= 1 anchor
    "avg_word_length_max": 4.8,         # simple-words proxy
    "length_tolerance": 0.15,           # +/- vs target when --minutes given
}
WORDS_PER_MINUTE = 100  # slow read-aloud pace

AROUSAL = {
    "en": ["scary", "afraid", "fear", "danger", "monster", "dark and", "scream", "suddenly",
           "chase", "ran away", "storm", "fight", "angry", "lost", "alone", "crash", "boom"],
    "fr": ["peur", "effrayant", "danger", "monstre", "soudain", "tout à coup", "cri", "course",
           "orage", "combat", "colère", "perdu", "seul", "boum", "poursuite"],
}


def sentences(text):
    # "..." and "…" are pauses inside a sentence, not sentence ends.
    parts = re.split(r"(?<=[!?])\s+|(?<=[^.…]\.)\s+|\n{2,}", text.strip())
    return [p.strip() for p in parts if p.strip()]


def words(text):
    return re.findall(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", text.lower(), re.UNICODE)


def mentions(sent_list, phrase):
    p = phrase.lower()
    return [i for i, s in enumerate(sent_list) if p in s.lower()]


def gaps(idx, start, end):
    """Gaps between consecutive mentions, counting from region start/end."""
    points = [start - 1] + [i for i in idx if start <= i < end] + [end]
    return [b - a for a, b in zip(points, points[1:])]


def run(text, anchors, refrain, closing, minutes, scenes, lang):
    T = THRESHOLDS
    # Parts are separated by a line containing only "* * *" (see docs/story-spec.md):
    # [settling-in + anchors] * * * [scene 1] * * * ... [scene N] * * * [winding down + closing]
    blocks = [b.strip() for b in re.split(r"\n\s*(?:\*\s*){3}\s*\n", text) if b.strip()]
    scene_blocks = blocks[1:-1] if len(blocks) >= 3 else None
    text = "\n\n".join(blocks)
    sents = sentences(text)
    n = len(sents)
    sent_words = [len(words(s)) for s in sents]
    all_words = words(text)
    total = len(all_words)
    results = []

    def check(name, value, ok, note=""):
        results.append({"check": name, "value": value, "pass": bool(ok), "note": note})

    check("est_minutes_at_100wpm", round(total / WORDS_PER_MINUTE, 1), True, f"{total} words")
    if minutes:
        target = minutes * WORDS_PER_MINUTE
        dev = abs(total - target) / target
        check("length_vs_target", round(dev, 2), dev <= T["length_tolerance"],
              f"target ~{target} words")

    avg_len = mean(sent_words) if sent_words else 0
    lo, hi = T["avg_sentence_words"]
    check("avg_sentence_words", round(avg_len, 1), lo <= avg_len <= hi, f"want {lo}-{hi}")
    long_ratio = sum(1 for w in sent_words if w > 18) / max(n, 1)
    check("long_sentence_ratio", round(long_ratio, 2), long_ratio <= T["long_sentence_ratio_max"])

    tail = sent_words[int(n * 0.8):] or [0]
    mid = sent_words[int(n * 0.2):int(n * 0.8)] or [1]
    wd = mean(tail) / mean(mid)
    check("winding_down_ratio", round(wd, 2), wd <= T["winding_down_ratio_max"],
          "last 20% should not be longer than the middle")

    check("exclamations", text.count("!"), text.count("!") <= T["exclamations_max"])
    check("questions", text.count("?"), text.count("?") <= T["questions_max"])
    low = text.lower()
    hits = [w for w in AROUSAL.get(lang, []) if w in low]
    check("arousal_words", len(hits), len(hits) <= T["arousal_words_max"], ", ".join(hits))
    avg_wl = mean(len(w) for w in all_words) if all_words else 0
    check("avg_word_length", round(avg_wl, 2), avg_wl <= T["avg_word_length_max"])

    start, end = int(n * 0.08), int(n * 0.88)  # anchors + journey + winding down
    covered = set()
    for a in anchors:
        idx = mentions(sents, a)
        covered.update(i for i in idx if start <= i < end)
        g = gaps(idx, start, end)
        check(f"anchor_mean_gap[{a}]", round(mean(g), 1), mean(g) <= T["anchor_mean_gap_max"])
        check(f"anchor_max_gap[{a}]", max(g), max(g) <= T["anchor_max_gap_max"])
    if anchors:
        share = len(covered) / max(end - start, 1)
        check("anchor_sentence_share", round(share, 2), share >= T["anchor_sentence_share_min"])

    if refrain:
        if scene_blocks:
            per_scene = [len(mentions(sentences(b), refrain)) for b in scene_blocks]
            note = "scenes from '* * *' separators"
        else:  # fallback: approximate scenes as equal slices of the journey
            j0, j1 = int(n * 0.23), int(n * 0.83)
            size = max((j1 - j0) // scenes, 1)
            per_scene = [len(mentions(sents[j0 + k * size:j0 + (k + 1) * size], refrain))
                         for k in range(scenes)]
            note = "no separators found: scenes approximated (less reliable)"
        check("refrain_per_scene", per_scene, all(c >= 1 for c in per_scene), note)
    if closing:
        check("closing_line_at_end", closing.lower() in " ".join(sents[-2:]).lower(),
              closing.lower() in " ".join(sents[-2:]).lower())
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", help="story text file, or - for stdin")
    ap.add_argument("--anchor", action="append", default=[])
    ap.add_argument("--refrain", default="")
    ap.add_argument("--closing", default="")
    ap.add_argument("--minutes", type=float, default=0)
    ap.add_argument("--scenes", type=int, default=3)
    ap.add_argument("--lang", choices=["en", "fr"], default="en")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    res = run(text, a.anchor, a.refrain, a.closing, a.minutes, a.scenes, a.lang)
    failed = [r for r in res if not r["pass"]]
    if a.json:
        print(json.dumps({"passed": not failed, "results": res}, ensure_ascii=False, indent=2))
    else:
        for r in res:
            print(f"{'PASS' if r['pass'] else 'FAIL'}  {r['check']:<38} {r['value']}  {r['note']}")
        print(f"\n{len(res) - len(failed)}/{len(res)} checks passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
