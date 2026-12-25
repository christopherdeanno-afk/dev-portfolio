# QA TEST PLAN — Private Tools

For Pass 09.5 navigation-regression changes:

1. `python3 -m py_compile tools/test_navigation_integrity.py`
2. `python3 tools/russian_doll.py refresh`
3. `python3 tools/russian_doll.py verify`
4. `python3 tools/russian_doll.py doctor`
5. `python3 tools/documentation_audit.py`
6. `python3 tools/test_navigation_integrity.py --fast` and confirm it prints `FULL NAVIGATION REGRESSION: NOT RUN`
7. `python3 tools/test_navigation_integrity.py --full` and require `FULL NAVIGATION REGRESSION: PASS`
8. Check `tools/russian_doll.py` SHA-256 is unchanged from Pass 09 base.
9. Retain phase timings and no unsupported numerical speedup claim.
