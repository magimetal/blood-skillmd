# Security

This library is experimental. Send reports for the current `main` branch, or include the older revision where you found the problem.

## Report a vulnerability

Use [GitHub's private vulnerability reporting form](https://github.com/magimetal/blood-skillmd/security/advisories/new). If the form is not available, open an issue asking for a private contact. Do not include the vulnerability details in that issue.

Include the affected commit, Blood version, operating system and steps to reproduce the problem with synthetic data. Remove credentials and private content from logs.

## Known limits

- The library reads `SKILL.md` files and returns the name, description and source path. It does not follow instructions, load supporting files or run commands.
- Skill names and descriptions are untrusted text. The caller owns trust, activation and display.
