# RowFoundry Buyer Quick Start

> This guide assumes a Linux desktop and Python 3.11. RowFoundry 1.0.3 is
> verified on that setup. Windows and macOS buyer flows are not yet verified.

You do not need to understand the whole codebase. Follow the steps in order.

## 1. Download and extract

1. Download `RowFoundry-1.0.3.zip` from Gumroad.
2. Extract it with your file manager.
3. Open a terminal in the extracted `RowFoundry-1.0.3` folder.

The command below should show files such as `README.md`, `pyproject.toml`,
and `examples`:

```bash
ls
```

## 2. Check Python

RowFoundry needs Python 3.11 or newer:

```bash
python3.11 --version
```

If the command is missing, install Python 3.11 and its virtual-environment
package using your Linux distribution's package manager, then return here.

## 3. Create a private project environment

Copy and run these commands one at a time:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip "setuptools>=68"
python -m pip install --no-build-isolation -e .
rowfoundry doctor
```

The final command should report that Python, SQLite, and the package are
available.

## 4. Run the included demo

This starts a private local database and browser interface:

```bash
rowfoundry init-db \
  --config examples/personal_records_manager/app_config.json \
  --database demo.sqlite3

rowfoundry serve \
  --config examples/personal_records_manager/app_config.json \
  --database demo.sqlite3
```

Open the address printed in the terminal, normally
[http://127.0.0.1:8000](http://127.0.0.1:8000).

The browser server is only for Your own computer. Do **not** add
`--allow-remote` unless You understand and accept the security boundary: the
built-in interface has no user accounts or permissions.

## 5. Try three things

1. Select **Record**, then click **New** and save a record.
2. Edit that record and upload a document or image.
3. Use the search box to find the record again.

Your local data is in `demo.sqlite3` and its accompanying attachment folder.
Keep backups before making important changes.

## 6. Stop and restart later

Press `Ctrl+C` in the terminal to stop the browser server. To start again:

```bash
cd /path/to/RowFoundry-1.0.3
source .venv/bin/activate
rowfoundry serve \
  --config examples/personal_records_manager/app_config.json \
  --database demo.sqlite3
```

## If something goes wrong

- **`rowfoundry: command not found`**: run
  `source .venv/bin/activate` again, then retry.
- **Python 3.11 is missing**: install Python 3.11 and the matching
  virtual-environment package for Your Linux distribution.
- **Port 8000 is in use**: add `--port 8010` to the `rowfoundry serve`
  command and open the address it prints.
- **Need help**: reply to Your Gumroad purchase receipt with Your Linux
  distribution, Python version, command, and complete error output.

For customization, read [the application definition reference](documentation/06_APPLICATION_DEFINITION_REFERENCE.md) and [how to build a custom app](documentation/10_BUILD_A_CUSTOM_APP_FROM_SCRATCH.md).
