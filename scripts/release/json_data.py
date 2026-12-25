"""Reject ambiguous JSON records before using them in release decisions."""
import json
from .core import GateError, require


def strict_json(text):
    def pairs(values):
        result = {}
        for key, value in values:
            require(key not in result, 'Duplicate JSON key')
            result[key] = value
        return result

    def reject_constant(_):
        raise GateError('Nonfinite JSON value')

    return json.loads(text, object_pairs_hook=pairs, parse_constant=reject_constant)
