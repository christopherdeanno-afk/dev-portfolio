# 04 — Running Your First App

> **STATUS: WORKING**

Install RowFoundry first, then initialize the included Personal Records Manager
with its own local database:

```bash
rowfoundry init-db \
  --config examples/personal_records_manager/app_config.json \
  --database demo.sqlite3
```

Create a record:

```bash
rowfoundry create \
  --config examples/personal_records_manager/app_config.json \
  --database demo.sqlite3 \
  record \
  --data '{"title":"Insurance document","status":"active"}'
```

Open the local browser UI:

```bash
rowfoundry serve \
  --config examples/personal_records_manager/app_config.json \
  --database demo.sqlite3
```

Open the printed loopback address, normally
[http://127.0.0.1:8000](http://127.0.0.1:8000). Press `Ctrl+C` in the
terminal to stop the server.

Do not use `--allow-remote` for a normal local application: the built-in
browser interface has no user accounts, authentication, or permissions.
