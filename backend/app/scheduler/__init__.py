"""Scheduler for continuous self-improvement loops.

Manages background optimization cycles for agents, enforcing daily
experiment limits and supporting start/stop/status operations.

Quick start::

    from backend.app.scheduler import ContinuousImprover

    improver = ContinuousImprover()
    status = await improver.start("agent-123", config={"cycle_interval_seconds": 60})
"""

from .continuous_loop import ContinuousImprover

__all__ = ["ContinuousImprover"]
