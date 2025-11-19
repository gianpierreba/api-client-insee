"""
INSEE API Sirene client modules.

This module provides access to INSEE
(Institut national de la statistique et des études économiques)
data for French companies including:
- Unité Légale (SIREN) data
- Établissements (SIRET) data
"""

from .builders import InseeUrlBuilder
from .client import EtablissementsClient, UniteLegaleClient

__all__ = [
    "UniteLegaleClient",
    "EtablissementsClient",
    "InseeUrlBuilder",
]
