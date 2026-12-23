"""Storyloom v3 pipeline QC — κοινός πυρήνας short+long, όλα hard gates.

Χρήση: python3 -m qc check fixtures/good-short.json
       python3 -m qc registry
       python3 -m qc measure <master.mp4>
"""
from .engine import SchemaError, evaluate, format_report_el, load_json
from .gates import CATEGORIES, GATES, GATES_BY_ID

__all__ = ["CATEGORIES", "GATES", "GATES_BY_ID", "SchemaError",
           "evaluate", "format_report_el", "load_json"]
