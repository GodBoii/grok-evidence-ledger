# Contributing

Thanks for considering a contribution. Start with ROADMAP.md or open an issue explaining the problem, a small example, and expected behavior. Please avoid duplicating an existing task.

1. Fork and clone the public repository. Create a focused branch.
2. Run the existing tests: `python -m unittest discover -s tests -v` (Python 3.10+).
3. Implement one change with synthetic fixtures and a regression test. Keep the standard-library-only, offline workflow.
4. Run the tests again and the CLI example in README.md. Document any changed interface, limits or exit code.
5. Open a pull request describing before/after behavior, test commands and results, and the related issue. Keep the diff reviewable.

Do not submit API keys, personal data, proprietary prompts or generated content without permission. Never claim affiliation with the model provider. Respect other contributors; review is based on code and reproducible evidence.
