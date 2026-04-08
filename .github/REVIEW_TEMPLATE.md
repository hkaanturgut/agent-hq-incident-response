# Agent PR Review Template

When posting your review comment, use this exact structure.
Replace every `[placeholder]` with your findings. Do not add or remove sections.

---

## [Agent Name] Code Review

### [PASS/FAIL] Threshold Consistency
`[file]:[line]` — [value found] | `[file]:[line]` — [value found]
> [One sentence on whether they match and what the values are]

### [PASS/FAIL] Health Logic
`[file]:[line]` — [what the logic does]
> [One sentence on whether the status derivation is correct]

### [PASS/FAIL] HTTP Status Codes
`[file]:[line]` — [what status codes are returned and when]
> [One sentence on whether 503/200 mapping is correct]

### [PASS/FAIL] Test Coverage
- `[test name]` — [file]:[line] — [what it covers]
- `[test name]` — [file]:[line] — [what it covers]
> [One sentence on whether all required states and thresholds are tested]

### [PASS/FAIL] Secrets / Credentials
> [One sentence on what was checked and whether anything was found]

### [PASS/FAIL] Rollback Plan
> [One sentence on whether the PR description contains a rollback plan]

---

**Score: [X]/10** — [One sentence justification referencing which sections passed or failed]
