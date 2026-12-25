# Generation Replayability

Every committed procedural artifact should be reproducible in development from a compact identity packet while its historical generation version remains supported.

Packet:
- artifact identity/path;
- hash/RNG/generator/content/schema versions;
- master/domain seed information;
- frozen context/profile IDs;
- repair/attempt indices;
- expected state hash.

Development tools regenerate headlessly and compare state hash. A mismatch is a compatibility regression unless the artifact has been explicitly snapshot-preserved/migrated under policy.
