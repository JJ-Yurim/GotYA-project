# Production Security Settings Design

## Goal

Remove committed secrets and make Django refuse unsafe production configuration while keeping local configuration explicit and reproducible.

## Configuration

- Load one untracked `.env` file from the repository root.
- Publish `.env.example` containing variable names and non-secret examples only.
- Require `DJANGO_SECRET_KEY`; do not provide an insecure fallback.
- Default `DJANGO_DEBUG` to `false` and accept only explicit boolean values.
- Parse `DJANGO_ALLOWED_HOSTS` as a comma-separated list. Require at least one host when debug mode is disabled.
- Continue reading GMS configuration from environment variables, without legacy committed environment files.
- Validate numeric GMS settings during startup and report configuration errors clearly.

## Repository Changes

- Stop tracking `backend/tastes/env` and ensure environment files remain ignored.
- Update `backend/config/settings.py` to use strict environment parsing.
- Add focused settings tests for required values, boolean parsing, allowed-host parsing, and invalid configuration.
- Document local and production environment setup in the README.

## Security Boundary

Removing the file from the current tree does not invalidate a credential already exposed in Git history. The existing GMS key must be revoked and replaced outside the repository. History rewriting is intentionally excluded because it is disruptive to collaborators.

## Verification

- Run the focused settings tests.
- Run the complete Django test suite.
- Run `python manage.py check --deploy` with production-like environment variables.
- Search tracked files for the removed credential and common secret assignments.
- Confirm `.env` is ignored and `.env.example` is tracked.

