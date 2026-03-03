"""
job_manager.py
--------------
Lightweight job ID utility.

Generates a unique UUID for each validation request so that
responses can be correlated with their originating call.
No persistence is required at this stage (batch / synchronous mode).
"""

import uuid


def create_job_id() -> str:
    """
    Generate and return a new UUID4 string.

    Returns
    -------
    str
        A unique job identifier, e.g. '3d6f0a1e-8c2b-4b5d-9f3a-1e2c3d4e5f6a'.
    """
    return str(uuid.uuid4())
