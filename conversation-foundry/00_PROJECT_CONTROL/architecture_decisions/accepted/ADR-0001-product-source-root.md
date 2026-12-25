# ADR-0001 — Add a Dedicated Product Source Root

Status: ACCEPTED
Date: 2026-08-09

## Context

The V4 blueprint defines conceptual subsystem ownership in numbered workspace
areas, but those directory names are not suitable as one coherent importable
Python package. The first implementation pass exposed the absence of a physical
home for executable product source.

## Decision

Add `51_PRODUCT_SOURCE/` as the executable product implementation boundary.
Python package source lives under `51_PRODUCT_SOURCE/src/conversation_foundry/`.
The numbered subsystem folders remain the architectural, requirements, evidence,
and lifecycle ownership map.

## Boundary

Russian Doll documents generated inside `51_PRODUCT_SOURCE/` remain private
workspace/navigation infrastructure and are not automatically customer runtime
material. No customer package exists yet.

## Consequences

- implementation can use normal Python package semantics;
- conceptual ownership remains visible in the original topology;
- packaging must later select executable product material explicitly and exclude
  Russian Doll/development documents;
- this topology addition raises the managed-folder count from 1,495 to 1,499.
