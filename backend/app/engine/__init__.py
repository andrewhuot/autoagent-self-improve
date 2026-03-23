"""Core optimization engine for the recursively self-improving agent system.

The engine implements the observe -> analyze -> propose -> test -> deploy
loop that drives autonomous agent improvement.

Quick start::

    from backend.app.engine import OptimizationLoop

    loop = OptimizationLoop()
    result = await loop.run_cycle(
        agent_id="my-agent",
        agent_config={"instruction": "You are a helpful assistant."},
        feedback_events=[...],
        eval_cases=[...],
    )
"""

from .ab_tester import ABTester
from .feedback_analyzer import FeedbackAnalyzer
from .improvement_memory import ImprovementMemory
from .llm_judge import LLMJudge
from .optimization_loop import OptimizationLoop
from .proposal_generator import (
    BaseProposer,
    LLMProposer,
    PlaceholderLLMBackend,
    ProposalGenerator,
    RuleBasedProposer,
)
from .safety_gate import SafetyGate

__all__ = [
    "ABTester",
    "BaseProposer",
    "FeedbackAnalyzer",
    "ImprovementMemory",
    "LLMJudge",
    "LLMProposer",
    "OptimizationLoop",
    "PlaceholderLLMBackend",
    "ProposalGenerator",
    "RuleBasedProposer",
    "SafetyGate",
]
