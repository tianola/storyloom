"""Storyloom v4 motivation manifest: schema + hard-gate validator."""

from .schema import SCHEMA_VERSION
from .validator import Failure, ValidationResult, validate_manifest

__all__ = ["SCHEMA_VERSION", "Failure", "ValidationResult", "validate_manifest"]
