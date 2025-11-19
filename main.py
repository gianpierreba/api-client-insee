"""
Demonstration module for API Client INSEE.

This module shows how to fetch company data from INSEE.
It reads SIREN/SIRET codes from a text file and
retrieves information for each company.

Usage:
    python main.py

Requirements:
    - .env file with INSEE_API_TOKEN
    - sirens.txt file with one SIREN or SIRET per line (lines starting with '#' are ignored)
"""

import os
import traceback
from pathlib import Path
from typing import List, Optional

from dotenv import load_dotenv

from config import Config
from exceptions import (
    ApiRequestError,
    InvalidSirenError,
    InvalidSiretError,
)
from insee.api_sirene import EtablissementsClient, UniteLegaleClient
from utils.validators import SirenSiretValidator


class CompanyDataFetcher:
    """Demonstrates fetching company data from INSEE APIs"""

    def __init__(self):
        """Initialize the fetcher with credentials from environment"""

        # Load environment variables
        load_dotenv()

        # Validate configuration
        print("=" * 80)
        print("🔧 Configuration Status")
        print("=" * 80)
        config_status = Config.validate_configuration()
        for key, value in config_status.items():
            status = "✓" if value else "✗"
            print(f"{status} {key}: {value}")
        print("----" * 9)

        # Get credentials
        try:
            self.insee_token = Config.get_insee_token()
            print("✓ All credentials loaded successfully\n")
        except ValueError as e:
            print(f"✗ Configuration Error: {e}")
            print("\nPlease create a .env file with your credentials.")
            print("See .env.example for the template.\n")
            raise

    def read_sirens_from_file(
        self,
        filepath: str,
    ) -> List[str]:
        """
        Read SIREN/SIRET codes from a text file.

        Parameters:
            filepath (str):
                Path to the text file (one SIREN/SIRET per line).

        Returns:
            List of SIREN/SIRET codes.
        """

        path = Path(filepath)
        if not path.exists():
            print(f"✗ File not found: {filepath}")
            return []

        with open(path, "r", encoding="utf-8") as f:
            codes = [line.strip() for line in f if line.strip()]

        print(f"✓ Read {len(codes)} SIREN/SIRET codes from {filepath}\n")
        return codes

    def fetch_insee_data(
        self,
        code: str,
    ) -> Optional[dict]:
        """
        Fetch company data from INSEE API.

        Parameters:
            code (str):
                SIREN (9 digits) or SIRET (14 digits).

        Returns:
            dict|None:
                dict with INSEE data or None if error.
        """

        try:
            if len(code) == 9:
                siren = SirenSiretValidator.validate_siren(code)
                siret = None
                print(f"  🏢 Fetching INSEE data for SIREN: {siren}")
            elif len(code) == 14:
                siret = SirenSiretValidator.validate_siret(code)
                siren = siret[:9]
                print(f"  🏢 Fetching INSEE data for SIRET: {siret}")
            else:
                print(f"  ✗ Invalid code length: {code}")
                return None

        except (
            InvalidSirenError,
            InvalidSiretError,
        ) as e:
            print(f"  ✗ Validation error: {e}")
            return None

        try:
            # Use UniteLegale for SIREN-level data
            with UniteLegaleClient(
                siren=siren,
            ) as client:
                data = {
                    "siren": siren,
                    "nom": client.nom_societe(),
                    "code_naf": client.code_naf(),
                    "categorie_juridique": client.categorie_juridique(),
                    "date_creation": client.date_creation(),
                    "siret_siege": client.siret_siege(),
                    "tva_intracommunautaire": client.tva_intracommunautaire(),
                    "etat_administratif": client.etat_administratif_unite_legale(),
                    "tranche_effectifs": client.tranche_effectifs(),
                }

                print(f"  ✓ Company: {data['nom']}")
                print(f"    NAF: {data['code_naf']}")
                print(f"    Created: {data['date_creation']}")
                print(f"    Status: {data['etat_administratif']}")

                # If SIRET provided, get establishment data
                if siret:
                    with EtablissementsClient(
                        siren=siren,
                        siret=siret,
                    ) as etab_client:
                        data["etablissement"] = {
                            "siret": siret,
                            "code_postal": etab_client.code_postal_etablissement(),
                            "ville": etab_client.ville_etablissement(),
                            "departement": etab_client.departement_etablissement(),
                            "region": etab_client.region_etablissement(),
                        }
                        print(f"    Location: {data['etablissement']['ville']}")
                        print(f"    Region: {data['etablissement']['region']}")

                return data

        except ApiRequestError as e:
            print(f"  ✗ INSEE API error: {e}")
            return None
        except Exception as e:  # pylint: disable=broad-exception-caught
            print(f"  ✗ Unexpected error: {e}")
            return None

    def process_companies(
        self,
        codes: List[str],
        max_count: Optional[int] = None,
    ) -> dict:
        """
        Process a list of SIREN/SIRET codes.

        Parameters:
            codes (List[str]):
                List of SIREN/SIRET codes to be processed.
            max_count (Optional[int]):
                Maximum number to process (None for all).

        Returns:
            dict:
                A dictionary containing the results of the processing.
        """

        if max_count:
            codes = codes[:max_count]

        print("=" * 80)
        print(f"📊 Processing {len(codes)} company code(s)")
        print("=" * 80)

        results = {"successful": 0, "failed": 0, "companies": []}

        for i, code in enumerate(codes, start=1):
            print(f"\n[{i}/{len(codes)}] Processing: {code}")
            print("-" * 80)

            company_data = {
                "code": code,
                "insee_data": None,
            }

            # Fetch INSEE data
            company_data["insee_data"] = self.fetch_insee_data(code)

            # Track results
            if any(
                [
                    company_data["insee_data"],
                ]
            ):

                results["successful"] += 1
                results["companies"].append(company_data)
            else:
                results["failed"] += 1

            print()

        # Summary
        print("=" * 80)
        print("📈 Summary")
        print("=" * 80)
        print(f"✓ Successful: {results['successful']}")
        print(f"✗ Failed: {results['failed']}")
        print(f"📊 Total: {len(codes)}")
        print()

        return results


def main():
    """
    Main demonstration function.
    """

    print("\n" + "=" * 80)
    print("🚀 French Companies API Client - Demonstration")
    print("=" * 80)
    print()

    try:
        # Initialize fetcher
        fetcher = CompanyDataFetcher()

        # Path to your SIREN/SIRET file
        # You can change this to match your file location
        test_file = "sirens.txt"

        # Check if file exists
        if not os.path.exists(test_file):
            print(f"ℹ️  Test file '{test_file}' not found.")
            print("   Creating a sample file with example SIRENs...\n")

            # Create sample file with some example SIRENs
            sample_sirens = [
                "# Sample SIREN codes for testing",
                "# Add your own SIREN or SIRET codes below (one per line)",
                "# Lines starting with # are ignored",
                "",
                "# Example: 552032534 (Total Energies)",
                "# Example: 542051180 (Carrefour)",
                "",
            ]

            with open(test_file, "w", encoding="utf-8") as f:
                f.write("\n".join(sample_sirens))

            print(f"✓ Created sample file: {test_file}")
            print("   Please add your SIREN/SIRET codes to this file and run again.\n")
            return

        # Read codes from file
        codes = fetcher.read_sirens_from_file(
            filepath=test_file,
        )
        fetcher.process_companies(
            codes=codes,
            max_count=2,  # Modify at will for demostration purpose.
        )

        if not codes:
            print("⚠️  No valid codes found in file.")
            print("   Please add SIREN or SIRET codes (one per line).\n")
            return
        print("✅ Demonstration complete!")
        print("\nNext steps:")
        print("1. Review the output above")
        print("2. Check that data is being fetched correctly")
        print("3. Modify this script for your specific needs")
        print("4. Integrate with your main workflow\n")

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user\n")
    except Exception as e:  # pylint: disable=broad-exception-caught
        print(f"\n❌ Fatal error: {e}\n")
        traceback.print_exc()


if __name__ == "__main__":
    main()
