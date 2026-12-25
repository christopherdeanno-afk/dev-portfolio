# Remote Storage Boundary

Pass 07 deliberately implements **no remote storage connector**.

Reserved hooks: Google Drive, OneDrive, Dropbox, iCloud Drive, Box, WebDAV, S3-compatible storage, Backblaze B2, network shares/NAS, and removable storage.

A future connector must keep credentials/secrets outside customer-exportable metadata, expose explicit availability/auth states, fail closed on ambiguity, avoid turning a remote reference into an ownership claim, and remain optional so the local core can operate without provider SDKs or network access.
