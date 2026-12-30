# Install and activate Deep Research Pro

Use the method your host supports. The skill is the [skills/deep-research-pro](../skills/deep-research-pro) directory: [SKILL.md](../skills/deep-research-pro/SKILL.md) and its companion files. Benchmarks, tests and documentation stay outside it and are not installed. Preserve the directory structure so relative references continue to resolve. Python 3.11 or later is needed only for the optional helpers and offline tests.

## Skill loader

Copy the `skills/deep-research-pro` directory into your host's documented skills directory, or use the installer if your host is supported and you authorize downloading and running the installer:

```sh
npx skills add https://github.com/gleitoncampos/deep-research-pro
```

Review the target host and install location when prompted. For reproducible validation, record the installer and host versions and the exact revision installed. Use a pinned checkout for the copy method when you need to select a specific revision.

Kiro CLI reads skills only from `.kiro/skills` (workspace) and `~/.kiro/skills` (user). `npx skills` 1.13.1 installs the Kiro CLI copy in `.agents/skills`, which Kiro CLI 2.34.0 does not list. For Kiro CLI, copy `skills/deep-research-pro` to one of its directories.

Check these stages independently:

1. **Installation.** Verify the target directory contains `SKILL.md`, `config.json` and the referenced files.
2. **Discovery.** Verify the host lists `deep-research-pro` in its skill inventory. Record separately whether a local scanner can see it.
3. **Invocation.** Open a fresh session after installation and select Deep Research Pro through the host's skill mechanism. Try a narrow fact-check with a supplied source and the Light profile in Native mode. Record whether the host loaded the installed skill and used the requested profile and runtime. If you pointed it to the source files, record manual activation.

In the [Codex Cloud pilots](https://github.com/gleitoncampos/deep-research-pro/issues/18), the installer and local scanner succeeded in the Standard pilot, which used manual loading for the research run. The Light pilot loaded pinned source after persistent installation was unavailable to that session. Fresh-session invocation of the installed skill remains a separate [validation task](https://github.com/gleitoncampos/deep-research-pro/issues/4).

## Manual loading

From a trusted checkout or authorized library, ask the host to read [SKILL.md](../skills/deep-research-pro/SKILL.md), [config.json](../skills/deep-research-pro/config.json) and the relative references required by the chosen workflow. Provide the question, any profile or runtime overrides, and output requirements. Record the source revision and activation method.

If broad search or documentation hosts are blocked, use authorized supplied documents, native retrieval or HTTPS access to the maintainer's repository at a pinned revision when permitted. The pinned repository can provide the skill instructions and evidence about the repository itself. Use relevant evidence for external claims. Record the revision, attempt dates, blocked destinations or missing documents, and resulting coverage gaps. Respect the host's network policy and label the report partial if available evidence cannot support central claims. See [runtime compatibility](../skills/deep-research-pro/references/runtime-compatibility.md) for other capability limits.

## Runtime and providers

Automatic runtime uses real Multiagent execution when the host can dispatch separate agent contexts and retrieve results. Otherwise it announces Native and runs the phases sequentially. If explicit Multiagent or required isolation is unavailable, report the blocker and follow the workflow's partial-result rules.

[Firecrawl](../skills/deep-research-pro/providers/firecrawl.md) is optional. Continue with authorized native retrieval, other supported providers or supplied documents when Firecrawl is absent. Use a connector, CLI or API only when the host provides it and the operation is authorized. See the [provider contract](../skills/deep-research-pro/providers/capability-contract.md) for choosing tools and handling coverage gaps.
