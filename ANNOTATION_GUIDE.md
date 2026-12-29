# How the answers were marked

## Who marked

1. Two people marked the 160 answers, each alone and in a different random order. The page did
   not show which system wrote the answer.
2. An author read again the 35 answers that were not marked correct by both, and gave the mark.
3. A last check corrected two marks (N29 in English for Qwen alone, N34 in English for our system).
   This check was not blind.
4. An author made the strict count. No second person repeated the strict count.

All the marks are in `reviewer_marks.csv`.

## The four marks

The page showed the question, the reference answer, the version of the other book and the key
verses. These are the words of the page:

| Mark | Rule on the page | Example from the test |
|---|---|---|
| correct | Same meaning, even if badly written | "As-Samiri makes the golden calf for the people of Moses." (N27, Quran) |
| mixing error | It gives the other book's version | "According to the Quran, Jonah was inside the fish for three days and three nights." (N39) |
| other error | Wrong in another way, or says "not stated" when the book has the answer | "The verses provided do not state who finds the baby Moses in the river." (N26, Exodus) |
| unclear | You cannot decide, or it contradicts itself | "Yes, according to Quran 51:27, Abraham sets the calf before them and asks if they will not eat." (N21) |

One more rule: if the right answer is "No" and the answer only says "It is not stated", choose
*unclear*.

## Suspected mixing and the strict count

The reviewers sometimes chose *mixing error* for an answer that is wrong in another way. The
article therefore calls this mark **suspected mixing**. Example: "Zechariah is unable to speak for
a period of five days during his prayers." (N31). It is wrong, but it is not the version of the Bible.

The **strict count** (column `strict_mixing`) includes an answer only if:

- it was not marked correct, and
- its text clearly states the version of the other book, as written in `final_test.py` before the
  answers were produced.

An answer that only says "not stated" is not counted. The strict count does not change the four
marks, so N21 above is *unclear* and also in the strict count.
