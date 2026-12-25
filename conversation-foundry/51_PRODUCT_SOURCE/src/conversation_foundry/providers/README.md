# Provider Parsers

Current verified parser scope: `chatgpt.py` accepts only the controlled synthetic
ChatGPT-style text profile exercised by pass-01 fixtures. The filename/provider
name is not evidence of broad real-world provider support.


## Pass 06 observed ChatGPT profile

The ChatGPT provider boundary now accepts raw `conversations.json` or an export ZIP containing exactly one such member. One private old real export is verified. Supported content types are declared in `chatgpt.py`; unknown future types fail closed. Rich provider nodes remain preserved raw, while the current canonical model stores a deterministic searchable text projection. This is not a universal/current ChatGPT format guarantee and does not materialize referenced attachment/media bytes.
