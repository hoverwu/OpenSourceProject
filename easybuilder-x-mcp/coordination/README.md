# CMTP intermediate contract

This directory contains the authoritative `cmtp-intermediate-1.0` JSON Schema and a sample fixture used by `tools/validate_cmtp_intermediate.py` and its tests.

- `schemas/cmtp-intermediate-1.0.schema.json` — machine-readable contract for the source-side intermediate model.
- `fixtures/cmtp-intermediate-1.0.sample.json` — valid sample used for regression tests.

It contains no runtime state, lock files or evidence. UI coordination is a workspace convention, not part of this package.
