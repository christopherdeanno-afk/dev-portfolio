# Data Model Truth

Verified runtime fields in pass 01:

Conversation:
- canonical conversation ID;
- provider;
- source conversation ID;
- title;
- created/updated UTC timestamps;
- current node ID;
- raw source record;
- ordered messages.

Message:
- canonical message ID;
- source message ID;
- source node ID;
- parent source node ID;
- sequence index;
- role;
- created UTC timestamp;
- accepted text content;
- raw source record.

The root JSON schema scaffolds are not yet verified implementations or stable
external contracts.
