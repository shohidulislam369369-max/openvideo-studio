# Provider adapters

Included adapters: `demo` and `replicate`.

The Replicate adapter targets the standard predictions REST API. Model input schemas vary. Configure the prompt/aspect/duration field names in the backend environment and verify supported values against the exact model version before using paid generation. Do not claim a model is supported until an end-to-end generation test passes.

Future adapters can implement `VideoProvider`. Recommended contract additions for production: cost quote, normalized model capabilities, submit, poll/webhook, cancel, output normalization, idempotency, retry classification, and provider error mapping.
