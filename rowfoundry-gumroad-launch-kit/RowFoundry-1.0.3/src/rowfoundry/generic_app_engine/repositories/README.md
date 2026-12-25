# Repositories

> **STATUS: WORKING GENERIC CRUD WITH RELATIONSHIP VALIDATION**

`GenericRepository` implements create, get, update, delete, clear, count, list, search, exact filters, sorting, limits, and offsets.

Relationship targets are checked before insert/update. Missing targets and restricted deletes produce explicit errors. Browser helpers provide target options and readable labels.

Joins, many-to-many helpers, nested writes, and relationship reports are not implemented.
