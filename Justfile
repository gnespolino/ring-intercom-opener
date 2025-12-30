set shell := ["bash", "-c"]

default:
    @just --list

# Install dependencies
setup:
    poetry install

# Run formatting and linting
format:
    poetry run ruff format .
    poetry run ruff check --fix .

# Run static analysis
lint:
    poetry run ruff check .
    poetry run mypy src

# Run tests
test:
    PYTHONPATH=src poetry run pytest

# Authenticate with Ring (Interactive)
auth:
    PYTHONPATH=src poetry run python -m ring_intercom.infra.ring.auth

# Run the main application (auto-unlock daemon - console logging)
run:
    PYTHONPATH=src poetry run python -m ring_intercom.cli.main

# Run with KDE desktop notifications (shows popup with "Apri" button)
notify:
    PYTHONPATH=src poetry run python -m ring_intercom.cli.notify

# Test KDE notifications without Ring connection (simulated call)
test-notify:
    PYTHONPATH=src poetry run python -m ring_intercom.cli.test_notify

# Manually unlock the door
unlock:
    PYTHONPATH=src poetry run python -m ring_intercom.cli.unlock

