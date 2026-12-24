# Pricing excerpts

These are paraphrased excerpts from first-party pricing and model pages, retrieved on December 24, 2026 between 18:23 and 18:26 UTC. Prices are list prices in USD per one million tokens unless stated otherwise. Each source gives the page URL and the section that supports the excerpt.

## O1 · OpenAI gpt-6-luna

**Source.** OpenAI, "Pricing | OpenAI API", [developers.openai.com/api/docs/pricing](https://developers.openai.com/api/docs/pricing), sections *Flagship models*, *Standard*, *Batch* and *Flex*. The legacy address `platform.openai.com/docs/pricing` redirects there. Retrieved 2026-12-24T18:24Z.

- `gpt-6-luna` is listed in the flagship text-token table. Standard rates for short context are $0.10 input, $0.50 output and $0.01 cached input. The table also lists cache writes at $0.125 for a 30-minute retention and $0.25 for a 12-hour retention.
- The page applies short-context rates to requests with up to 272,000 input tokens, including cached input. Above that threshold, long-context rates apply to all tokens in the request. For `gpt-6-luna`, long-context standard rates are $0.20 input, $0.75 output and $0.02 cached input.
- The Batch table lists `gpt-6-luna` at $0.05 input, $0.25 output and $0.005 cached input for short context. The Flex table lists the same rates.
- For `gpt-6-luna` and several other flagship models, eligible background requests are priced 30% below Standard with a 2-hour completion window and 40% below Standard with an 8-hour window.
- The page lists a Fast tier for `gpt-6-luna` at double the Standard short-context rates, $0.20 input and $1.00 output.

## G1 · Google gemini-3.5-flash-lite

**Source.** Google, "Gemini Developer API pricing", [ai.google.dev/gemini-api/docs/pricing](https://ai.google.dev/gemini-api/docs/pricing), section *Gemini 3.5 Flash-Lite* (`#gemini-3.5-flash-lite`) and the tier summary at the top of the page. The address redirected to `aistudio.google.com/docs/pricing`. Retrieved 2026-12-24T18:24Z.

- The page describes `gemini-3.5-flash-lite` as a cost-efficient model for high-volume agentic tasks, translation and simple data processing.
- Paid tier, Standard: $0.30 input for text, image, video or audio, and $2.50 output. The output price includes thinking tokens. Context caching costs $0.03 per million tokens plus $1.00 per million tokens per hour of storage.
- Paid tier, Batch: $0.15 input and $1.25 output, including thinking tokens. Context caching costs $0.015 plus the same hourly storage price.
- Paid tier, Flex: $0.15 input and $1.25 output. Paid tier, Priority: $0.54 input and $4.50 output.
- The Free tier lists input and output as free of charge for this model. The page states that Free tier content is used to improve Google's products and Paid tier content is not. The Paid tier summary advertises the Batch API at a 50% cost reduction and higher rate limits. Specific rate limits are not on this page.

## G2 · Google Gemini model lifecycle

**Source.** Google, "Gemini deprecations", [ai.google.dev/gemini-api/docs/deprecations](https://ai.google.dev/gemini-api/docs/deprecations), sections *Gemini 3 models* (`#gemini-3-models`) and *Gemini 2.5 Flash models* (`#gemini-2.5-flash-models`). The address redirected to `aistudio.google.com/docs/deprecations`. Retrieved 2026-12-24T18:25Z.

- `gemini-3.5-flash-lite` was released July 21, 2026 and has no announced shutdown date.
- `gemini-3.1-flash-lite` has a shutdown date of May 7, 2027, with `gemini-3.5-flash-lite` as its recommended replacement.
- `gemini-2.5-flash-lite` is not deprecated, but access to it requires prior Gemini 2.5 model usage. Since December 1, 2026, requests to the deprecated `gemini-2.5-flash` route automatically to `gemini-3.5-flash-lite` at its rates.

## M1 · Mistral ministral-3b-2512

**Source.** Mistral AI, "Pricing" in the Mistral documentation, [docs.mistral.ai/inference/pricing](https://docs.mistral.ai/inference/pricing), table *Text and multimodal models*, Standard tab, and the embedded model record for Ministral 3 (3B). Retrieved 2026-12-24T18:25Z.

- Ministral 3 (3B) is listed at $0.10 input and $0.10 output on the Standard tab. The cached input column shows no price for this model.
- The model record gives the API model IDs `ministral-3b-2512` and `ministral-3b-latest`, a release date of December 2, 2025, a general-availability status with no deprecation or retirement date, and a 256,000-token context window. It describes the model as a tiny text and vision model and lists batching among its supported features.
- The table also has Batch and Priority tabs. Their per-model rates were not present in the retrieved page without running its scripts.
- The page offers EU or global regional inference endpoints for supported models at a 10% surcharge.

## M2 · Mistral pricing FAQ

**Source.** Mistral AI, "Mistral Pricing", [mistral.ai/pricing](https://mistral.ai/pricing), FAQ entry *How is API pricing calculated?* Retrieved 2026-12-24T18:24Z.

- Most models are priced per million tokens, with input and output counted separately.
- Batch processing reduces the price by 50%. Cached input tokens reduce input cost by up to 90% for repeated prompts.
- The same answer gives Mistral Large as an example at $0.5 input and $1.5 output per million tokens. The M1 table lists Mistral Large 4 at $0.7 input and $2.1 output.
