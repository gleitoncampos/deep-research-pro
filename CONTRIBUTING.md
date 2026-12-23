# Contributing

Use the [issue tracker](https://github.com/gleitoncampos/deep-research-pro/issues) to find current work and its acceptance criteria. In a pull request, link the issue, summarize the change and include the checks you ran.

With Python 3.11 or later, run the same offline suite as CI from the repository root:

```sh
python -m unittest discover -s tests -v
```

Keep core changes provider-neutral. If you change a workflow option, update the skill instructions, config and affected references together. Keep fixtures public or synthetic and record live checks separately, with the host version, revision and capability limits. See the [validation record](docs/VALIDATION.md) for the distinction between offline checks and live evidence.

Follow the [security policy](SECURITY.md) for sensitive findings.
