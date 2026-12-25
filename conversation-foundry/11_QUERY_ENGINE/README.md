# Query Engine

Status: **PASS 03 BOUNDED DEVELOPMENT IMPLEMENTATION ACTIVE**

Current executable query behavior lives in `51_PRODUCT_SOURCE/src/conversation_foundry/search.py`.

Pass 03 retains the bounded Pass 02 literal-token local title/message search contract and adds organization-aware filtering by tag, folder, and favorites. The query engine still deliberately avoids exposing raw advanced FTS syntax.
