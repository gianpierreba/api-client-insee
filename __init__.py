"""
INSEE API Python Client for accessing French data
from INSEE - Institut national de la statistique et des études économiques

Features:
- Clean, modular architecture
- Comprehensive error handling
- Input validation (SIREN/SIRET)
- Environment variable configuration
- Type hints throughout
- Context manager support

Quick Start:
    from dotenv import load_dotenv
    load_dotenv()

    from api_client_insee import UniteLegaleClient

    # INSEE company data
    with UniteLegaleClient(siren="552032534") as client:
        print(client.date_creation())

For more information, see README.md
"""

__version__ = "2.0.0"
__author__ = "Gianpierre Benites"
__license__ = "MIT"

# Configuration and utilities
from .config import Config
from .exceptions import (
    ApiClientError,
    ApiRequestError,
    AuthenticationError,
    DataNotFoundError,
    InvalidSirenError,
    InvalidSiretError,
    ValidationError,
)

# INSEE modules
from .insee.api_sirene import (
    EtablissementsClient,
    InseeUrlBuilder,
    UniteLegaleClient,
)
from .utils.validators import SirenSiretValidator

__all__ = [
    # Version info
    "__version__",
    # INSEE clients
    "UniteLegaleClient",
    "EtablissementsClient",
    "InseeUrlBuilder",
    # Configuration & Utilities
    "Config",
    "SirenSiretValidator",
    # Exceptions
    "ApiClientError",
    "AuthenticationError",
    "ValidationError",
    "ApiRequestError",
    "DataNotFoundError",
    "InvalidSirenError",
    "InvalidSiretError",
]
