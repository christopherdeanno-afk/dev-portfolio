> # ASPIRATIONAL MASTER SPECIFICATION — NOT THE CURRENT FEATURE LIST
>
> This document records the intended complete product. Some sections describe features that are not implemented. Use `CURRENT_STATE.md` as the only source of truth for present capabilities.

# PYTHON APPLICATION STARTER KIT: Master Specification

A GENERIC, CONFIGURABLE FOUNDATION FOR BUILDING YOUR OWN PYTHON APPLICATION

This is not just five specific applications. The core product is a generic Python application construction kit that can become many different kinds of local applications. The five included templates are complete examples showing how the generic system can be configured and extended.

---

## 1. PROJECT STRUCTURE

```text
PYTHON_APPLICATION_STARTER_KIT/
│
├── GENERIC_APP_ENGINE/
│   ├── configuration/
│   ├── database/
│   ├── models/
│   ├── repositories/
│   ├── services/
│   ├── validation/
│   ├── search/
│   ├── filtering/
│   ├── sorting/
│   ├── pagination/
│   ├── attachments/
│   ├── import_export/
│   ├── backup_restore/
│   ├── logging/
│   ├── diagnostics/
│   ├── health_checks/
│   ├── smoke_tests/
│   ├── GUI/
│   ├── hooks/
│   └── tests/
│
├── TEMPLATE_BUILDER/
│
├── EXAMPLES/
│   ├── personal_records_manager/
│   ├── inventory_and_lending/
│   ├── local_knowledge_base/
│   ├── automation_control_center/
│   └── fastapi_service_starter/
│
├── SHARED_COMPONENTS/
│
├── SCRIPTS/
│
├── DOCUMENTATION/
│
├── CUSTOMIZATION_EXAMPLES/
│
├── THEMES/
│
├── LICENSES/
│
├── pyproject.toml         <-- [ADDED] Standardized dependency management
├── .pre-commit-config.yaml<-- [ADDED] Automated linting/formatting hooks
├── .github/               <-- [ADDED] CI/CD test stubs for buyers using GitHub
└── START_HERE.md
```

---

## 2. THE CORE PRODUCT & ENGINE

The generic engine allows the buyer to define an application through a JSON-style configuration instead of rewriting the entire codebase. 

The starter will generate or configure:
*   Database schema & Migrations
*   Forms & Validation
*   List, Detail, and Edit views
*   Search, Filters, and Sorting
*   Import/Export fields
*   Tests, Labels, Navigation, and Dashboard elements

### Supported Field Types
`text`, `long_text`, `integer`, `decimal`, `currency`, `boolean`, `date`, `datetime`, `email`, `phone`, `URL`, `choice`, `multi_choice`, `tags`, `file`, `image`, `relationship`, `computed_field`.

### Engineering Philosophy
*   Explicit error reporting.
*   Full tracebacks for unexpected failures.
*   No silent fallbacks.
*   No fake success.
*   Local-First Paradigm: Data lives on the machine, prioritizing ownership and privacy.

---

## 3. NEW ADDITIONS: DEVELOPER TOOLING & ENVIRONMENT

To ensure this is a professional-grade kit, it must include standard Python tooling out of the box:

*   **Dependency Management:** A clean `pyproject.toml` (using pip/virtualenv or Poetry/uv) defining exactly what the generic engine needs vs. what development requires.
*   **Linting & Formatting:** Pre-configured settings for `ruff` (or `black`/`flake8`) and `mypy` for strict type checking.
*   **Testing CI Stubs:** A generic `.github/workflows/test.yml` file so buyers who push their customized apps to GitHub get automated testing immediately.
*   **Security Baselines:** `.gitignore` templates that specifically prevent committing `.env` files, `.sqlite` databases, or attachment directories.

---

## 4. TEMPLATE BUILDER CLI

A guided command (`python template_builder.py`) that scaffolds the application by asking for the app name, objects/entities, fields, relationships, and required features (search, attachments, dashboard). It then generates the config, schema, initial UI, and starter tests.

Also supports: `python template_builder.py --config my_app.json`

---

## 5. EXTENSION HOOKS

Defined injection points for custom business logic without breaking the generic engine:
*   `before_create.py` / `after_create.py`
*   `before_update.py` / `after_update.py`
*   `before_delete.py` / `after_delete.py`
*   `custom_validation.py`
*   `computed_fields.py`
*   `custom_actions.py`

---

## 6. THE FIVE INCLUDED EXAMPLES

1.  **Personal Records Manager:** A flexible tracker (Notes, contacts, recipes, media).
2.  **Inventory and Lending:** Physical item tracking with transactional checkouts, return logic, and maintenance states.
3.  **Local Knowledge Base:** Markdown-based documentation system with local full-text SQLite search.
4.  **Automation Control Center:** A secure, timeout-aware runner for local scripts and batch jobs with full tracebacks.
5.  **FastAPI Service Starter:** A clean, RESTful API foundation with Pydantic schemas, explicit error models, and OpenAPI docs.

---

## 7. COMPREHENSIVE DOCUMENTATION PACKAGE

*This is the expanded list of required documentation to ensure buyers can actually use and modify the kit without needing constant support.*

### Phase 1: Getting Started
*   `00_START_HERE.md` - The absolute entry point.
*   `01_SYSTEM_REQUIREMENTS.md` - Python versions, OS compatibility.
*   `02_INSTALLATION_GUIDE.md` - Virtual environments, dependencies.
*   `03_CHOOSING_A_TEMPLATE.md` - Which included example matches your goal.
*   `04_RUNNING_YOUR_FIRST_APP.md` - How to boot the GUI and run smoke tests.

### Phase 2: Configuration & Architecture
*   `05_CORE_ARCHITECTURE_CONCEPTS.md` - How the engine reads the config.
*   `06_APPLICATION_DEFINITION_REFERENCE.md` - Full JSON schema reference for defining apps.
*   `07_FIELD_TYPE_REFERENCE.md` - Exhaustive list of fields and how they render.
*   `08_MULTIPLE_ENTITIES_AND_RELATIONSHIPS.md` - How to link tables (One-to-Many, Many-to-Many).
*   `09_PROJECT_STRUCTURE_GUIDE.md` - Where files live and what is safe to edit.

### Phase 3: Customization Tutorials (End-to-End)
*   `10_BUILD_A_CUSTOM_APP_FROM_SCRATCH.md` - Walkthrough (e.g., Vehicle Maintenance Tracker).
*   `11_HOW_TO_ADD_A_NEW_FIELD.md` - Step-by-step: DB migration -> model -> form -> UI -> tests.
*   `12_CUSTOM_ACTIONS_AND_HOOKS.md` - How to write custom business logic.
*   `13_GUI_AND_THEME_CUSTOMIZATION.md` - Changing CSS, layouts, and dashboards.

### Phase 4: Subsystem Deep Dives
*   `14_DATABASE_AND_MIGRATIONS.md` - How SQLite is handled, how to update schemas safely.
*   `15_SEARCH_FILTERING_AND_SORTING.md` - Configuring indexable fields.
*   `16_ATTACHMENTS_AND_FILE_STORAGE.md` - Where files go, canonical paths, checksums.
*   `17_IMPORT_AND_EXPORT.md` - Managing CSV/JSON bulk data.
*   `18_BACKUP_AND_RESTORE.md` - How the automated backup system works.

### Phase 5: Operations & Maintenance
*   `19_TESTING_GUIDE.md` - How to write and run automated tests.
*   `20_DEBUGGING_AND_LOGGING.md` - How to read tracebacks, find logs, and isolate failures.
*   `21_COMMON_ERRORS.md` - Troubleshooting configuration vs. database failures.
*   `22_PACKAGING_YOUR_APPLICATION.md` - Using the release script to zip your final app.
*   `23_SECURITY_AND_RELEASE_CHECKLIST.md` - Pre-flight checks before deploying locally.
*   `24_AI_ASSISTANT_PROMPTS.md` - Safe LLM prompts for generating configs without hallucinating code.
*   `25_LICENSE_AND_COMMERCIAL_USE.md` - What buyers can/cannot do with the code.

---

## 8. UTILITY SCRIPTS

*   `setup_project.py`
*   `rename_application.py` (Updates package names, DBs, and GUI titles globally)
*   `check_environment.py`
*   `initialize_database.py`
*   `load_sample_data.py` / `clear_sample_data.py`
*   `backup.py` / `restore.py`
*   `export_all.py`
*   `verify_installation.py`
*   `run_tests.py`
*   `package_release.py` (Strips `.env`, cache, and test DBs; zips a clean release)

---

## 9. THE UNOFFICIAL BONUS (SALES COPY / START_HERE.md)

**Need a different template? Just ask.**

To be completely clear: you are buying the starter kit, the engine, and the five included examples. That is the final, complete product. 

However, I like to be helpful. If you are trying to build something specific and want a custom template configuration to get started, shoot me an email with a suggestion. I build new templates when I have the time. There are no guarantees, no strict timelines, and no contracts—but if your request is reasonable, I will put a custom configuration together and send it to you, completely free.
