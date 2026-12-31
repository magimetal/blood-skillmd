# Contributing

Use Blood 0.0.27 and work from the repository root. Run these checks before requesting review:

```sh
blood pkg fetch
blood check --frozen
blood lint
blood test .
BLOOD_NO_VERDICT_CACHE=1 blood test . --release --guard
git diff --exit-code HEAD -- package.lock
git diff --check
git diff --cached --check
git diff --check origin/main...HEAD
```

Blood 0.0.27 does not have a formatter. After committing, run `python3 -B scripts/check-readme.py --local` to test the committed README in a separate project against a disposable Git copy. Run `python3 -B scripts/check-readme.py --public` from a clean copy of a pushed commit to repeat it against the canonical GitHub URL with a fresh package cache. A candidate check does not verify a release.

Keep app policy out of this library. Test parsing and discovery here; test skill settings, trust and activation in the app. Explain public API or grant changes in the PR. When changing dependency declarations, regenerate and review `package.lock`.
