# Forward Compatibility

Older executables are not expected to understand arbitrary future saves.

If a save declares an unsupported future format or required feature, the older build fails read-only with a clear diagnostic and preserves the file unchanged.

Unknown optional fields may be ignored only when schema policy explicitly marks them forward-compatible and semantics remain safe.
