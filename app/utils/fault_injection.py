"""Deliberate failures for the Lab 9 incident drill.

A request fails only if the server runs with ENABLE_FAULT_INJECTION=true AND
the request carries the header "X-Inject-Error: true".
"""
import os

from fastapi import Header


class InjectedFaultError(RuntimeError):
    """Raised on purpose to simulate a backend crash."""


def maybe_inject_fault(
    x_inject_error: str | None = Header(default=None, include_in_schema=False)
):
    enabled = os.getenv("ENABLE_FAULT_INJECTION", "false").lower() == "true"

    if enabled and x_inject_error == "true":
        raise InjectedFaultError("Simulated backend failure (Lab 9 drill)")
