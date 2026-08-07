"""
Rule Provider Interface

Projects implementing AI Health Screening System should extend this module
with their own domain-specific deterministic rules.

Examples:
- Healthcare
- Education
- Finance
- Legal

Business rules intentionally do not belong inside Starter.
"""


class RuleProvider:
    """
    Base extension point for deterministic rule execution.
    """

    def process(self, request: dict):
        raise NotImplementedError(
            "Projects should implement their own RuleProvider."
        )
