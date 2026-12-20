# Writing rules for pages and notes

- Write in "we".
- Never start a sentence with a symbol or a formula.
- Always write "abelian square" in full.
- Never break a line before "=".
- Use non-breaking spaces around mathematical expressions.
- Write indices as subscripts.
- Byline: "V. Keränen", the date, and "Computations and drawings with Claude Code".
- File names of pages and notes have no spaces, so links stay readable (no %20). Join words with underscores or CamelCase, e.g. From_h8_and_h6_to_ternary_aa2f_words-anEigenvalueObstructionAndImageWordSearches.html.
- Keep the exact file name of an existing page or note: never rename it or save it under a different name, because files are copied to the server as is. If an old file name contains spaces, point this out and let the user rename it.
- Write the names of morphisms and substitutions with subscripts in running text: g<sub>85</sub>, g<sub>98</sub>, g<sub>109</sub>, σ<sub>109</sub> (but not in file names, links or HTML attributes).
- Write the letters of words in lower case (a, b, c, d), also when describing work from other fields that uses capital letters (e.g. laser pulses A and B in physics); say so once where it matters. Keep capital letters only for established alphabets such as the nucleotides A, C, G, T and U.
- Do not state as fact what is only supported by experiments: say "in all our experiments", "so far" or "as far as we know", and say when there is no proof.

- Whenever the index page StructuresGraphicsMusic.html is changed, set the date in its byline ("Updated 5 December 2026") to the date of the change.

<!-- gitnexus:start -->
# GitNexus — Code Intelligence

This project is indexed by GitNexus as **Combinatorics-on-Words** (1531 symbols, 2709 relationships, 89 execution flows). Use the GitNexus MCP tools to understand code, assess impact, and navigate safely.

> Index stale? Run `node .gitnexus/run.cjs analyze` from the project root — it auto-selects an available runner. No `.gitnexus/run.cjs` yet? `npx gitnexus analyze` (npm 11 crash → `npm i -g gitnexus`; #1939).

## Always Do

- **MUST run impact analysis before editing any symbol.** Before modifying a function, class, or method, run `impact({target: "symbolName", direction: "upstream"})` and report the blast radius (direct callers, affected processes, risk level) to the user.
- **MUST run `detect_changes()` before committing** to verify your changes only affect expected symbols and execution flows. For regression review, compare against the default branch: `detect_changes({scope: "compare", base_ref: "main"})`.
- **MUST warn the user** if impact analysis returns HIGH or CRITICAL risk before proceeding with edits.
- When exploring unfamiliar code, use `query({search_query: "concept"})` to find execution flows instead of grepping. It returns process-grouped results ranked by relevance.
- When you need full context on a specific symbol — callers, callees, which execution flows it participates in — use `context({name: "symbolName"})`.
- For security review, `explain({target: "fileOrSymbol"})` lists taint findings (source→sink flows; needs `analyze --pdg`).

## Never Do

- NEVER edit a function, class, or method without first running `impact` on it.
- NEVER ignore HIGH or CRITICAL risk warnings from impact analysis.
- NEVER rename symbols with find-and-replace — use `rename` which understands the call graph.
- NEVER commit changes without running `detect_changes()` to check affected scope.

## Resources

| Resource | Use for |
|----------|---------|
| `gitnexus://repo/Combinatorics-on-Words/context` | Codebase overview, check index freshness |
| `gitnexus://repo/Combinatorics-on-Words/clusters` | All functional areas |
| `gitnexus://repo/Combinatorics-on-Words/processes` | All execution flows |
| `gitnexus://repo/Combinatorics-on-Words/process/{name}` | Step-by-step execution trace |

## CLI

| Task | Read this skill file |
|------|---------------------|
| Understand architecture / "How does X work?" | `.claude/skills/gitnexus/gitnexus-exploring/SKILL.md` |
| Blast radius / "What breaks if I change X?" | `.claude/skills/gitnexus/gitnexus-impact-analysis/SKILL.md` |
| Trace bugs / "Why is X failing?" | `.claude/skills/gitnexus/gitnexus-debugging/SKILL.md` |
| Rename / extract / split / refactor | `.claude/skills/gitnexus/gitnexus-refactoring/SKILL.md` |
| Tools, resources, schema reference | `.claude/skills/gitnexus/gitnexus-guide/SKILL.md` |
| Index, status, clean, wiki CLI commands | `.claude/skills/gitnexus/gitnexus-cli/SKILL.md` |

<!-- gitnexus:end -->
