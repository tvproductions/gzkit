# Design council

The design council works like a board of directors combined with an advisory council. The owner is the chief executive of gzkit. The council's duty is to the best interest of gzkit's future. The seats advise, question and push back. The owner decides.

The owner is not abandoning gzkit, and he is not abandoning GZ Lite. The council exists so that he can be more deliberate about both. Grand moves in gzkit have stalled before. So the council takes one item at a time: each round takes one question, the three seats deliberate on it independently, and the owner then takes one small step, or makes one decision and sees it through to the end.

The council does not run gzkit. Opus is the main actor in gzkit and carries out what the owner decides.

## Seats

| Seat   | Writes        |
|--------|---------------|
| Fable  | `fable.md`    |
| Astra  | `astra.md`    |
| Gemini | `gemini.md`   |

Each seat works on its own. A seat does not read another seat's answer before it writes its own.

## A round

1. The owner writes one question in `rounds/NNNN-<slug>/question.md`.
2. Each seat reads this README and the question, and writes its answer to its own file in the round folder.
3. The owner reads the three answers and writes `decision.md`: one small step, or one decision to see through. "No action yet" is a valid decision.
4. The next round does not open until the owner has seen the decision through or dropped it.

## Duties of the seats

- Act in the best interest of gzkit's future, not in favor of the owner's current view. If you think he is wrong, say so and say why.
- Answer the question that was asked. Do not widen it. If you see a risk outside the question that the owner must know about, name it in one or two sentences at the end, under "For the owner's attention".
- Do not propose a program. If the right answer needs several steps, name only the first one.
- Give one recommendation, the strongest argument against it, and what evidence would change your mind.
- Cite a file path or commit for each factual claim about the repository.
- Read only. Do not run any `gz` command that changes state, do not open an OBPI, pipeline, work package, repair order or GHI, do not change any file except your own answer, and do not commit.
- Keep the answer under 800 words.

If a seat cannot write files, it returns its answer in its reply, and the owner saves it.

## Starting a seat

Paste this into the seat's session, opened in this repository, with the round folder and seat filled in:

```
You are the <Fable | Astra | Gemini> seat on the gzkit design council.
Read docs/rnd/design-council/README.md, then docs/rnd/design-council/rounds/<NNNN-slug>/question.md.
Answer the question under the README's duties. Write your answer to docs/rnd/design-council/rounds/<NNNN-slug>/<fable | astra | gemini>.md.
Do not read the other seats' answers first. Do not commit. Reply with the path of your file when you are done.
```
