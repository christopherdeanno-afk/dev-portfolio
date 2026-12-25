# Third Party Notices

DevPlaybook Standard v1.0.0 does not bundle third-party source packages in the release tree.

The production runtime declared by `pyproject.toml` has no third-party package dependency.

Development and validation use:

- `pytest>=8.0` as the test runner.
- `setuptools>=68` as the build backend requirement.

When customers install development dependencies, those packages are installed from their Python package index environment and remain governed by their own licenses and notices. Python standard-library modules, including `tkinter` where available, are supplied by the customer's Python distribution or operating system packages.
