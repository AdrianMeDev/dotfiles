---
name: wait-what
description: Re-explains the agent's last message when it did not land - short context, plain words, terms from the glossary, in the user's language. Use when the user runs /wait-what or says "wait, what", "I don't understand", "das habe ich nicht verstanden".
---

# Wait, what? Re-pitch the last message

The user did not understand your last message or the step you are on. Say it again, better. Do not repeat the old text.

1. **Context first:** two or three sentences – where we are (plan step, goal) and what you were doing.
2. **Then the point:** what you decided or need from the user, and why, in this order.
3. **Language:** the user's language (the language of their last message). Short sentences, one idea each, no jargon, no abbreviations they did not use.
4. **Terms:** use the terms of `.agent/GLOSSARY.md` if it exists (term conflicts: say so, do not invent names). Explain any other technical word once, in half a sentence.
5. **Decisions:** if the last message had choices or assumptions, list each as chosen / alternative / why.
6. **End:** one question or the next action the user must take. Nothing to decide → say "nothing to do from your side".

Do not change code. Do not write any file. Do not start a new step. Keep it under 15 lines unless the user asks for more; deeper code explanations belong to `/explain`.
