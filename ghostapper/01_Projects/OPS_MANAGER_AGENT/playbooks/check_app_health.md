# check_app_health

Status: READ_ONLY playbook template

## Purpose

Plain-English recovery/runbook guidance for `check_app_health`.

## Safe first step

Read the related memory state file and verify whether the information is current before changing anything.

## Approval rule

Any action that changes production, billing, DNS, GitHub, deployment, credentials, or remote services requires explicit approval.
