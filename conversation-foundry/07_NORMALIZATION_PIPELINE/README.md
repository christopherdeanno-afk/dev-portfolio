# Normalization Pipeline

Status: **PASS 01 MINIMAL NORMALIZATION IMPLEMENTED**

The controlled ChatGPT-style parsed records are converted into canonical
conversation/message dataclasses. Unix timestamps are normalized to UTC ISO-8601;
raw source records are retained as canonical JSON strings for provenance.
