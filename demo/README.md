# Independent Automation Engineering Demo

A standalone Python demonstration of generic automation
engineering patterns using synthetic inventory records.

## Features

- Allowlisted dynamic workflow loading
- SQLite batch state management
- Duplicate record removal
- Batch-level duplicate prevention
- Independent site state
- Transaction rollback
- Automated unit tests

## Requirements

Python 3.10 or newer. No third-party dependencies.

## Run

    python3 main.py

## Test

    python3 -m unittest discover -s tests -v

## Scope

This independently authored demonstration does not reproduce
the employer's production implementation or business rules.

It uses synthetic data and temporary local databases.
No external systems are contacted.

It demonstrates local transactional processing, not
exactly-once delivery to external services.
