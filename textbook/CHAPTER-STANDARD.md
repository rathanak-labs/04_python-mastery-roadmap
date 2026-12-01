# Textbook Chapter Standard

Every chapter should be independently teachable and contain:
1. Learning outcomes and a plain-language mental model.
2. Definition, motivation, and the concrete problem solved.
3. Runtime behavior, distinguishing language guarantees from CPython details.
4. Topic-specific runnable examples with clear output.
5. Line-by-line explanation for new or subtle constructs.
6. Memory/reference or resource-lifetime diagrams where relevant.
7. Ordered execution trace.
8. Common mistakes and debugging strategy.
9. Best practices, trade-offs, and when not to use the feature.
10. Complexity/performance discussion where meaningful.
11. Comparisons with C, Java, JavaScript, and PHP where useful.
12. Applications, labs, interview prompts, flashcards, quiz, and challenge.
13. Official documentation and completion evidence.

## Accuracy rules
- Never describe CPython details as universal Python guarantees.
- Do not invent benchmark numbers; teach profiling.
- Keep examples runnable and state version requirements.
- Prefer public APIs and official docs.
- Test ordinary, boundary, and failure cases.
- Type hints do not automatically validate runtime values; async does not automatically parallelize CPU work.

## Review checklist
- [ ] Topic-specific example is correct and runnable.
- [ ] Explanation distinguishes values, names, objects, and references.
- [ ] Memory and execution descriptions are accurate and qualified.
- [ ] Complexity claims state assumptions.
- [ ] Examples follow PEP 8 and are readable.
- [ ] Exercises build toward independent implementation.
