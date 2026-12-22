# Contributing

This is reference code, so a clearer or smaller version of a pattern is worth more than a new option.

Run these before you open a pull request:

```sh
cd python && python3 -m unittest discover -s tests && mypy govkit tests
cd typescript && npm ci --ignore-scripts && npm run typecheck && npm test
python3 tools/hygiene_check.py
```

- Python uses the standard library only. TypeScript has no runtime dependencies.
- A rule in the docs has a test that fails when the rule is broken.
- Use a GitHub noreply address, and leave out co-author and generator trailers.
