## Summary

<!-- What does this PR do? One or two sentences. -->

## Root Cause

<!-- What was broken and why? Be specific — file names, line numbers, logic error. -->

## Fix Applied

<!-- What exact change was made to resolve the issue? -->

## How to Test

<!-- Steps to verify the fix works as expected. Include curl commands if applicable. -->

```bash
# Example: verify /health returns correct status
curl https://app-proddemo-prod.azurewebsites.net/health
```

## Rollback Plan

<!-- If this change causes issues in production, how do we revert? -->

- **Immediate**: Revert this PR (`git revert`) and re-deploy via `App Build & Deploy` workflow
- **Manual**: `az webapp deploy` with the previous zip artifact

## Checklist

- [ ] Root cause identified and documented above
- [ ] Fix is minimal and scoped to the incident
- [ ] Tests added or updated
- [ ] Rollback plan documented
- [ ] No hardcoded credentials or secrets
