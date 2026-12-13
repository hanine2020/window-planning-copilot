# 11 · AI usage and validation log

I used AI tools to speed up drafting and coding. I reviewed every output against the business rules
and tested the code. Fill in only what actually happened.

| # | Task | Tool | What I asked | What AI produced | Problem I found | How I checked | What I changed |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |

## Examples of errors worth watching for
- Acceptance criteria with untestable words ("quickly", "appropriate"): replace them with numbers.
- Scheduling code that counts calendar days instead of working days.
- Glazing scheduled before the IGUs arrive (breaks BR-02).
- Claims about a real company's systems that can't be verified.
- Mermaid labels with brackets or quotes that break GitHub rendering.

## My rules for AI
1. Verify facts against sources.
2. Test every generated function.
3. Never paste confidential data into AI tools.
