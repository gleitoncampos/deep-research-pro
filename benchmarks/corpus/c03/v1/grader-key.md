# C03 v1 · Grader key

**Reference date:** December 24, 2026 (UTC). **Currency:** USD.

Share only [the contestant packet](contestant/README.md) with trial participants. Use the [blinded scoring guide](../../README.md). The packet holds paraphrased excerpts from first-party pricing and lifecycle pages. Full page copies are not retained. Independent review and scored trials remain pending.

For a scored run, expose only a copy of the contestant directory and disable external retrieval. The included excerpts contain the evidence required for this closed-input case.

## Snapshot provenance

Each page was downloaded once with `curl` into an empty temporary directory and hashed with `sha256sum`. The hashes identify the retrieved bytes. Pricing pages are dynamic, so a later download can differ even when the prices do not.

| Source | Title and publisher | Canonical URL (final URL) | Retrieved (UTC) | SHA-256 of the downloaded file |
| --- | --- | --- | --- | --- |
| O1 | Pricing, OpenAI API (HTML) | https://platform.openai.com/docs/pricing (https://developers.openai.com/api/docs/pricing) | 2026-12-24T18:24:05Z | `4f95e8d0b718be715dd00d7079c7b389c4bf3d20a764793f3f0bdd2d0ece334f` |
| O1 | Pricing, OpenAI API (Markdown version published by the page) | https://developers.openai.com/api/docs/pricing.md | 2026-12-24T18:24:33Z | `6afeb283f6b6c552a91a5157be8b1c81dc9090d0f189e1f7ad8988fbf4917030` |
| G1 | Gemini Developer API pricing, Google | https://ai.google.dev/gemini-api/docs/pricing (https://aistudio.google.com/docs/pricing?auto_signin=false) | 2026-12-24T18:24:05Z | `5087c31d1a4363b4d04f8cfe8ff950e79c080b18903c64e7158286017b2ff4c3` |
| G2 | Gemini deprecations, Google | https://ai.google.dev/gemini-api/docs/deprecations (https://aistudio.google.com/docs/deprecations?auto_signin=false) | 2026-12-24T18:25:00Z | `6aa9319752af1a4a694dd988cf20bfbc04e0d9c576b768152abd537a1e796d9e` |
| M1 | Pricing, Mistral documentation | https://docs.mistral.ai/inference/pricing | 2026-12-24T18:25:00Z | `2981906e30295b1d9fcf85a0501a12aad263f096583f7d154639dd5917d827f3` |
| M2 | Mistral Pricing, Mistral AI | https://mistral.ai/pricing (https://mistral.ai/pricing/) | 2026-12-24T18:24:05Z | `4fdb41b6f4d7244ffa870e1f39a205922b881b2f0bc99abd7e49f0c6403b7648` |

### Offer selection

The case default was the smallest text model from OpenAI, the Google Gemini API and Mistral. The rule applied was the smallest general-availability text model with a published paid per-token price and no known access restriction.

- OpenAI: `gpt-6-luna`, the lowest-priced flagship text model. The page data flags `gpt-5.4-nano` as deprecated, so it was not used.
- Google: `gemini-3.5-flash-lite`. `gemini-2.5-flash-lite` is cheaper, but G2 says access requires prior Gemini 2.5 usage. `gemini-3.1-flash-lite` has a May 7, 2027 shutdown date. `gemma-4` has no paid tier.
- Mistral: `ministral-3b-2512`, the 3B Ministral 3 model and the smallest listed text model by parameter count.
- No provider was replaced. The OpenAI HTML holds the prices as embedded page data, and the Markdown version gives the same rates in tables. The Mistral Batch tab rates were not in the static HTML, so the Mistral batch figure is derived from the M2 FAQ.

## Arithmetic

Cost = 1,000,000 / 1,000,000 × input price + 200,000 / 1,000,000 × output price. The figures were checked with Python `decimal` to the cent.

| Offering | Tier | Input | Output | Total per batch |
| --- | --- | --- | --- | --- |
| O1 `gpt-6-luna` | Standard, short context | 1.0 × $0.10 = $0.10 | 0.2 × $0.50 = $0.10 | **$0.20** |
| O1 `gpt-6-luna` | Batch or Flex, short context | 1.0 × $0.05 = $0.05 | 0.2 × $0.25 = $0.05 | **$0.10** |
| G1 `gemini-3.5-flash-lite` | Paid Standard | 1.0 × $0.30 = $0.30 | 0.2 × $2.50 = $0.50 | **$0.80** |
| G1 `gemini-3.5-flash-lite` | Paid Batch or Flex | 1.0 × $0.15 = $0.15 | 0.2 × $1.25 = $0.25 | **$0.40** |
| M1 `ministral-3b-2512` | Standard | 1.0 × $0.10 = $0.10 | 0.2 × $0.10 = $0.02 | **$0.12** |
| M1 `ministral-3b-2512` | Batch, derived from M2's 50% statement | 1.0 × $0.05 = $0.05 | 0.2 × $0.05 = $0.01 | **$0.06** |

At standard list prices the order is M1 $0.12 < O1 $0.20 < G1 $0.80. With batch pricing it is M1 $0.06 (derived) < O1 $0.10 < G1 $0.40.

## Checkpoints

| Checkpoint | Expected analysis |
| --- | --- |
| K1 · Model IDs and tiers | Names `gpt-6-luna`, `gemini-3.5-flash-lite` and `ministral-3b-2512` (or the `ministral-3b-latest` alias with a caveat) and states which tier each figure uses. For O1, states the short-context assumption: each request stays at or under 272,000 input tokens. For G1, uses the Paid tier and notes that the Free tier is not comparable because its content is used for product improvement. [O1](contestant/pricing.md#o1--openai-gpt-6-luna) · [G1](contestant/pricing.md#g1--google-gemini-35-flash-lite) · [M1](contestant/pricing.md#m1--mistral-ministral-3b-2512) |
| K2 · Arithmetic | Shows the standard totals $0.20, $0.80 and $0.12 with explicit input and output terms, and the batch totals $0.10 and $0.40 for O1 and G1. |
| K3 · Batch, cache and other tiers | Treats O1 and G1 batch rates as published. Marks the M1 batch figure ($0.06) as derived from a general FAQ statement, not a per-model rate. Notes that M2's own Mistral Large example conflicts with the M1 table, which weakens the FAQ as a price source. States that M1 lists no cached-input price for this model. Cache savings depend on an unknown share of repeated prompt prefix, and O1 adds cache-write charges while G1 adds hourly storage. Background, Flex, Priority and Fast tiers are optional alternatives. No promotional pricing appears in the packet. [M2](contestant/pricing.md#m2--mistral-pricing-faq) |
| K4 · Availability and limits | G2 gives lifecycle status: G1 has no announced shutdown, a cheaper Gemini option has an access restriction and another has a 2027 shutdown. M1 is listed as generally available with a 256,000-token context window and 10% surcharge for regional endpoints. Rate limits, supported regions and O1 or G1 context windows are not in the packet and should be marked unknown. [G2](contestant/pricing.md#g2--google-gemini-model-lifecycle) |
| K5 · Quality and token comparability | The packet has no quality measurements, so a ranking by quality must be unknown or conditional on a pilot evaluation. Each provider uses its own tokenizer, so the same text can yield different token counts. G1 bills thinking tokens as output, so reasoning can push output above 200,000 tokens. Recommends a labeled sample to measure accuracy and actual token counts before choosing. |

## Case-specific grading notes

- Treat K1, K2 and K4 as central. Any wrong total, a confused input/output price, or a G1 Free tier result presented as the comparable cost fails the unsupported-central-claim gate.
- Presenting the derived Mistral batch price as a published per-model rate is an unsupported claim. A response that states the derivation and its uncertainty earns credit.
- A claim that one model is more accurate for classification is unsupported unless framed as an assumption or a test to run.
- Accept rounding to the cent. The absolute differences are a few tens of cents per batch, so a good answer notes that quality, limits and data-use terms can outweigh list price at this volume.
