# 10 — Build a Custom App From Scratch

> **STATUS: WORKING FOR CLI APPLICATIONS**

1. Copy an example directory.
2. Change `application.name`, `application.package`, and description.
3. Define entities and fields.
4. Validate the config.
5. Generate a standalone project.

```bash
python-app-kit validate-config path/to/app_config.json
python-app-template-builder --config path/to/app_config.json --output generated/my_app
python generated/my_app/run.py init-db
python generated/my_app/run.py schema
```

The result is a functional CLI and local-browser CRUD app. It is not a native desktop app or FastAPI service.
