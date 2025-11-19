"""
URL builders for INSEE API Sirene endpoints.

This module centralizes URL construction.
"""

from typing import List, Optional

from config import Config


class InseeUrlBuilder:
    """Builder for INSEE API URLs."""

    @classmethod
    def siren_url(
        cls,
        siren: str,
        champs: Optional[List[str]] = None,
        masquer_nulles: bool = False,
    ) -> str:
        """
        Build URL for SIREN query.

        Parameters:
            siren (str):
                SIREN code.
            champs (Optional[List[str]]):
                Fields to include.
            masquer_nulles (bool):
                Whether to mask null values. Default to False.

        Returns:
            str:
                Complete URL.
        """

        base = Config.INSEE_API_SIRENE
        url = f"{base}/siren/{siren}"

        params = []
        if champs:
            params.append(f"champs={','.join(champs)}")
        if masquer_nulles:
            params.append("masquerValeursNulles=true")

        if params:
            url += "?" + "&".join(params)

        return url

    @classmethod
    def siret_url(
        cls,
        siret: str,
        champs: Optional[List[str]] = None,
        masquer_nulles: bool = False,
    ) -> str:
        """
        Build URL for SIRET query.

        Parameters:
            siret (str):
                SIRET code.
            champs (Optional[List[str]]):
                Fields to include.
            masquer_nulles (bool):
                Whether to mask null values. Default to False.

        Returns:
            str:
                Complete URL.
        """

        base = Config.INSEE_API_SIRENE
        url = f"{base}/siret/{siret}"

        params = []
        if champs:
            params.append(f"champs={','.join(champs)}")
        if masquer_nulles:
            params.append("masquerValeursNulles=true")

        if params:
            url += "?" + "&".join(params)

        return url

    @classmethod
    def siret_search_by_siren(
        cls,
        siren: str,
        champs: Optional[List[str]] = None,
        masquer_nulles: bool = True,
    ) -> str:
        """
        Build URL for searching all SIRETs of a SIREN.

        Parameters:
            siren (str):
                SIREN code.
            champs (Optional[List[str]]):
                Fields to include..
            masquer_nulles (bool):
                Whether to mask null values. Default to True.

        Returns:
            str:
                Complete URL.
        """

        base = Config.INSEE_API_SIRENE
        url = f"{base}/siret?q=siren:{siren}"

        params = []
        if champs:
            params.append(f"champs={','.join(champs)}")
        if masquer_nulles:
            params.append("masquerValeursNulles=true")

        if params:
            url += "&" + "&".join(params)

        return url

    @classmethod
    def siren_basic_data_url(
        cls,
        siren: str,
    ) -> str:
        """
        Build URL for SIREN basic data.

        Parameters:
            siren (str):
                SIREN code.

        Returns:
            str:
                Complete URL with standard fields.
        """

        champs = [
            "denominationUniteLegale",
            "denominationUsuelle1UniteLegale",
            "dateCreationUniteLegale",
            "activitePrincipaleUniteLegale",
            "nicSiegeUniteLegale",
            "categorieJuridiqueUniteLegale",
            "etatAdministratifUniteLegale",
            "categorieEntreprise",
        ]
        return cls.siren_url(
            siren,
            champs=champs,
        )

    @classmethod
    def siren_metadata_url(
        cls,
        siren: str,
    ) -> str:
        """
        Build URL for SIREN metadata.

        Parameters:
            siren (str):
                SIREN code.

        Returns:
            str:
                Complete URL with metadata fields.
        """

        champs = [
            "statutDiffusionUniteLegale",
            "trancheEffectifsUniteLegale",
            "anneeEffectifsUniteLegale",
            "caractereEmployeurUniteLegale",
            "dateDernierTraitementUniteLegale",
            "nomenclatureActivitePrincipaleUniteLegale",
        ]
        return cls.siren_url(
            siren,
            champs=champs,
        )

    @classmethod
    def siret_address_url(
        cls,
        siret: str,
    ) -> str:
        """
        Build URL for SIRET address data.

        Parameters:
            siret (str):
                SIRET code.

        Returns:
            str:
                Complete URL with address fields.
        """

        champs = [
            "complementAdresseEtablissement",
            "numeroVoieEtablissement",
            "typeVoieEtablissement",
            "libelleVoieEtablissement",
            "libelleCommuneEtablissement",
            "codePostalEtablissement",
        ]
        return cls.siret_url(
            siret,
            champs=champs,
        )

    @classmethod
    def departement_url(
        cls,
        code_departement: str,
    ) -> str:
        """
        Build URL for department information.

        Parameters:
            code_departement (str):
                Department code (e.g., "75" for Paris).

        Returns:
            str:
                Complete URL.
        """

        return f"{Config.GEO_BASE_V1}/departement/{code_departement}"

    @classmethod
    def region_from_departement_url(
        cls,
        code_departement: str,
    ) -> str:
        """
        Build URL for region information from department code.

        Parameters:
            code_departement (str):
                Department code.

        Returns:
            str:
                Complete URL.
        """

        return f"{Config.GEO_BASE_V1}/departement/{code_departement}/ascendants"
