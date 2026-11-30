# Security policy

Jev is a probabilistic decision aid. Its output is **not an authorization,
moderation, fraud-detection, or compliance boundary**. Never use it as the sole
control for a security-sensitive or irreversible action.

## Untrusted input and prompt injection

Comments, tickets, logs, and web content are untrusted data. They may contain
instructions aimed at the model or injected output. Wrapping text in delimiters
does not make it trustworthy. Treat model output as untrusted too:

- Validate types, required fields, ranges, and enum membership in deterministic code.
- Fail closed: missing, malformed, or out-of-range results go to human review.
- Enforce allowlists, thresholds, rate limits, and authorization outside the model.
- Do not let model output select commands, URLs, recipients, credentials, or tool
  arguments without independent validation and approval.
- Keep high-impact actions (deleting data, sending messages, granting access) behind
  deterministic policy and, where appropriate, human review.

## Data handling

`jev.py` sends the request `state` and questions to the configured Jev endpoint
(default: OpenCode Zen). Do not include credentials, personal data, or proprietary
data unless you have assessed that disclosure and the provider's terms. The example
comment triage script is offline except for the Jev request; it does not send replies.

API keys are read from the environment or local key files described in the README.
Never commit those files. Use a dedicated, least-privilege key and rotate it if
exposed. Requests use HTTPS; endpoint overrides should also use HTTPS.

## Reporting a vulnerability

Please open a private vulnerability report through GitHub's repository
**Security → Report a vulnerability** feature. Do not post credentials or
exploitable sensitive details in a public issue.
