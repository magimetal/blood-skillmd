# Working on skillmd

- This repository owns `SKILL.md` front matter and ordered metadata discovery. The Magi app owns enabled settings, trust and activation. Never interpret or execute skill content here.
- Use Blood 0.0.29 and follow [CONTRIBUTING.md](CONTRIBUTING.md). Prefer a focused test while editing, then run the full checks and the standalone example before requesting review.
- Keep the public API and dependency grants small. Production uses only `.Fs`; `.Env` is for disk fixtures in this repository, not consumers. Do not add dependencies, capabilities or FFI without review.
- Test app integration in a disposable app checkout and report package and app results separately. Do not publish or move an app pin as part of package review.
