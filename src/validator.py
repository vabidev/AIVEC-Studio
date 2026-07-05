"""Compatibility import for integrations that used the V1 validator module."""

from planning.edit_plan_validator import ValidationIssue, has_errors, validate_project

__all__ = ["ValidationIssue", "has_errors", "validate_project"]
