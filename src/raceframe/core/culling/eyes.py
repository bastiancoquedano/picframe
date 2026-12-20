"""Lista de validaciones publicada únicamente tras la evaluación independiente CE-06."""

import json
from hashlib import sha256

VALIDATIONS = frozenset()


def validated(version, parameters):
    key = sha256(json.dumps([version, parameters], sort_keys=True).encode()).hexdigest()
    return version != "inactive" and key in VALIDATIONS
