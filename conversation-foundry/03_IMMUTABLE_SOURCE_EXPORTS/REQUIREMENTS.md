# Requirements

## Pass 01

- regular-file source only;
- reject symlink source;
- hash source before/after copy;
- copied payload hash and byte size must match;
- custody manifest must avoid absolute source directory paths;
- provider/format values in custody are route hints until parser acceptance;
- parse the preserved copy, not the caller's original path.
