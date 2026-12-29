"""Count the results of the final test again, from the two published files.

Run:  python check_results.py      (no AI model and no other library is needed)"""
import csv
import hashlib
from collections import Counter
from math import comb, sqrt

ANSWERS, REVIEWERS = "answers_final_marked.csv", "reviewer_marks.csv"
OURS, ALONE = "with database", "alone"


def read(name):
    with open(name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def exact(a, b):
    """Two-sided exact test on two counts (McNemar test and sign test)."""
    n = a + b
    return min(1, 2 * sum(comb(n, k) for k in range(min(a, b) + 1)) / 2 ** n) if n else 1


def wilson(right, n, z=1.959964):
    """95% interval, in percent."""
    p, d = right / n, 1 + z * z / n
    middle, half = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return f"[{100 * (middle - half) / d:.1f}, {100 * (middle + half) / d:.1f}]"


def kappa(pairs):
    n = len(pairs)
    same = sum(a == b for a, b in pairs) / n
    one, two = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    chance = sum(one[m] * two[m] for m in one) / n ** 2
    return f"{sum(a == b for a, b in pairs)} of {n} ({100 * same:.1f}%), kappa {(same - chance) / (1 - chance):.2f}"


rows = {(r["question_id"], r["language"], r["system"]): r for r in read(ANSWERS)}
pairs = sorted({k[:2] for k in rows})
right = {k: r["mark"] == "correct" for k, r in rows.items()}
book = {p: "Quran" if rows[(*p, OURS)]["verse"].startswith("Quran") else "Bible" for p in pairs}
print(len(rows), "answers,", len({q for q, _ in pairs}), "questions in 2 languages")

print("\nCORRECT ANSWERS (alone | our system | gained/lost | McNemar p)")
for name, part in (("All", pairs), ("Arabic", [p for p in pairs if p[1] == "ar"]),
                   ("English", [p for p in pairs if p[1] == "en"]),
                   ("Quran", [p for p in pairs if book[p] == "Quran"]),
                   ("Bible", [p for p in pairs if book[p] == "Bible"])):
    n = len(part)
    x, y = (sum(right[(*p, s)] for p in part) for s in (ALONE, OURS))
    gained = sum(right[(*p, OURS)] and not right[(*p, ALONE)] for p in part)
    lost = sum(right[(*p, ALONE)] and not right[(*p, OURS)] for p in part)
    print(f"  {name:8} {x}/{n} {100 * x / n:.1f}% {wilson(x, n)} | {y}/{n} {100 * y / n:.1f}% "
          f"{wilson(y, n)} | {gained}/{lost} | {exact(gained, lost):.3f}")

gain = Counter()
for q, lang in pairs:
    gain[q] += right[q, lang, OURS] - right[q, lang, ALONE]
better, worse = sum(g > 0 for g in gain.values()), sum(g < 0 for g in gain.values())
print(f"  40 questions: better {better}, worse {worse}, equal {len(gain) - better - worse}, "
      f"sign test p = {exact(better, worse):.2f}")

print("\nTYPES OF INCORRECT ANSWERS ('mixing error' in the file = 'suspected mixing' in the article)")
for s in (ALONE, OURS):
    mine = [r for k, r in rows.items() if k[2] == s and r["mark"] != "correct"]
    strict = sum(r["strict_mixing"] == "yes" for r in mine)
    print(f"  {s}: {dict(Counter(r['mark'] for r in mine))}, all {len(mine)}, strict count {strict}")
for name, test in (("suspected mixing", lambda r: r["mark"] == "mixing error"),
                   ("strict count", lambda r: r["strict_mixing"] == "yes")):
    a = sum(test(rows[(*p, ALONE)]) and not test(rows[(*p, OURS)]) for p in pairs)
    b = sum(test(rows[(*p, OURS)]) and not test(rows[(*p, ALONE)]) for p in pairs)
    print(f"  {name}: {a} pairs against {b}, McNemar p = {exact(a, b):.3f}")

marks = read(REVIEWERS)
assert all(rows[m["question_id"], m["language"], m["system"]]["mark"] == m["final_mark"]
           for m in marks), "the two files do not have the same final marks"
print("\nAGREEMENT OF THE TWO REVIEWERS")
print("  correct or not:", kappa([(m["reviewer_1"] == "correct", m["reviewer_2"] == "correct")
                                  for m in marks]))
print("  four marks:    ", kappa([(m["reviewer_1"], m["reviewer_2"]) for m in marks]))
print("  not marked correct by both:",
      sum(not m["reviewer_1"] == m["reviewer_2"] == "correct" for m in marks))
for s in (ALONE, OURS):
    print(f"  correct before the last check, {s}:",
          sum(m["mark_before_last_check"] == "correct" for m in marks if m["system"] == s))

print("\nKEY VERSE RETRIEVED (our system)")
for value in ("yes", "no"):
    part = [m for m in marks if m["system"] == OURS and m["key_verse_retrieved"] == value]
    print(f"  {value}: {sum(m['final_mark'] == 'correct' for m in part)} correct of {len(part)}")

print("\nCHECKSUMS (SHA-256, lines ended with LF)")
for name in (ANSWERS, REVIEWERS):
    with open(name, "rb") as f:
        print(" ", name, hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest())
