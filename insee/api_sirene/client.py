"""
INSEE API Sirene client for SIREN and SIRET data.

This module provides access to INSEE -
Institut national de la statistique et des études économiques
data for French companies.
"""

from typing import Any, Dict, Optional

from requests.exceptions import RequestException

from base.http_client import BaseHttpClient
from config import Config
from utils.validators import SirenSiretValidator

from .builders import InseeUrlBuilder


class UniteLegaleClient:
    """
    Client for INSEE Unité Légale (Legal Unit) data.

    Provides access to company information via SIREN codes.
    """

    def __init__(
        self,
        siren: str,
    ):
        """
        Initialize UniteLegale client.

        Parameters:
            siren (str):
                SIREN code (9 digits).

        Raises:
            InvalidSirenError:
                If SIREN format is invalid.
        """
        # Validate and store SIREN
        self.siren = SirenSiretValidator.validate_siren(
            siren=siren,
        )

        # Initialize HTTP client
        self.http_client = BaseHttpClient(
            base_url=Config.INSEE_API_SIRENE,
        )

        # Get INSEE token and set up headers
        token = Config.get_insee_token()
        self.headers = {
            "accept": "application/json",
            "X-INSEE-Api-Key-Integration": f"{token}",
        }

        # Fetch data
        self.output_basic_data = self._fetch_basic_data()
        self.output_metadata = self._fetch_metadata()

    def _request_api(
        self,
        url: str,
    ) -> Dict[str, Any]:
        """
        Make API request.

        Parameters:
            url (str):
                Full URL to request.

        Returns:
            dict:
                JSON response.
        """
        return self.http_client.get_json(
            endpoint=url,
            headers=self.headers,
        )

    def _fetch_basic_data(self) -> Dict[str, Any]:
        """Fetch basic company data."""
        url = InseeUrlBuilder.siren_basic_data_url(
            siren=self.siren,
        )
        return self._request_api(
            url=url,
        )

    def _fetch_metadata(self) -> Dict[str, Any]:
        """Fetch metadata."""
        url = InseeUrlBuilder.siren_metadata_url(
            siren=self.siren,
        )
        return self._request_api(
            url=url,
        )

    def _get_nested_value(
        self,
        data: Dict[str, Any],
        *keys,
        default=None,
    ):
        """Safely get nested value from dictionary."""
        current = data
        for key in keys:
            if current is None:
                return default
            if isinstance(current, dict):
                current = current.get(key)
            elif isinstance(current, list) and isinstance(key, int):
                try:
                    current = current[key]
                except IndexError:
                    return default
            else:
                return default
        return current if current is not None else default

    # Metadata Methods

    def statut_diffusion(self) -> Optional[str]:
        """
        Get diffusion status (O or N).

        Metadata info

        Statut de diffusion

        Variable indiquant le statut de diffusion de l'unité légale.
        Sont accessibles uniquement les unités
        - légales diffusibles : statutDiffusionUniteLegale=O, ou
        - les unités légales non diffusibles : statutDiffusionUniteLegale=N
        sont identifiables grâce au service siren nonDiffusibles.

        Returns:
            str|None:
                diffusion status (O or N).
        """

        return self._get_nested_value(
            self.output_metadata,
            "uniteLegale",
            "statutDiffusionUniteLegale",
        )

    def tranche_effectifs(self) -> Optional[str]:
        """
        Get employee count range.

        Metadata info

        Tranche Effectifs Unite Legale

        Variable correspondant à la tranche
        d'effectif salarié de l'unité légale.
        C'est une variable statistique, millésimée
        au 31/12 d'une année donnée.

        NN : Unités non employeuses
        00 : 0 salarié
        01 : 1 ou 2 salariés
        02 : 3 à 5 salariés
        03 : 6 à 9 salariés
        11 : 10 à 19 salariés
        12 : 20 à 49 salariés
        21 : 50 à 99 salariés
        22 : 100 à 199 salariés
        31 : 200 à 249 salariés
        32 : 250 à 499 salariés

        Returns:
            str|None:
                Employee count range.
        """

        return self._get_nested_value(
            self.output_metadata,
            "uniteLegale",
            "trancheEffectifsUniteLegale",
        )

    def tranche_annee_effectifs(self) -> Optional[str]:
        """
        Get year for employee count.

        Metadata info

        Annee Effectifs Unite Legale

        C'est l'année de validité correspondant
        à la tranche d'effectif salarié diffusée.
        Pour les services d'interrogation ws/siren
        et ws/siret seule la dernière année de
        mise à jour de l'effectif salarié de l'unité
        légale est donnée si celle-ci est inférieure
        ou égale à l'année d'interrogation-3. Ainsi
        une interrogation en 2018 ne renverra la
        dernière année de mise à jour de l'effectif
        que si cette année est supérieure ou égale à 2015.

        Returns:
            str|None:
                Employee count.
        """

        return self._get_nested_value(
            self.output_metadata,
            "uniteLegale",
            "anneeEffectifsUniteLegale",
        )

    def employeuse_non_employeuse(self) -> Optional[str]:
        """
        Get employer status (O or N).

        Metadata info

        Unité légale employeuse ou non employeuse

        Lors de sa formalité de création, le déclarant
        indique si l'unité légale aura ou non des employés.
        Par la suite, le déclarant peut également faire
        des déclarations de prise d'emploi et de fin d'emploi.
        La prise en compte d'une déclaration de prise d'emploi
        bascule immédiatement l'unité légale en « Employeuse ».
        Inversement, lorsqu'une déclaration de fin d'emploi
        est traitée, l'unité légale devient « Non employeuse ».
        Le caractère employeur est oui si au moins l'un des
        établissements actifs de l'unité légale emploie
        des salariés.

        Modalités :
        O : unité légale employeuse
        N : unité légale non employeuse
        null : sans objet

        Le caractère employeur de l'unité légale est historisé.

        Returns:
            str|None:
                employer status (O or N).
        """

        return self._get_nested_value(
            self.output_metadata,
            "uniteLegale",
            "periodesUniteLegale",
            0,
            "caractereEmployeurUniteLegale",
        )

    def nom_societe(
        self,
        denomination_usuelle: bool = False,
    ) -> Optional[str]:
        """
        Get company name.

        Nom de la société

        - denominationUniteLegale :
            C'est la raison sociale pour les personnes morales.
            Il s'agit du nom sous lequel s'est déclarée l'unité légale.
            Cette variable est à null pour les personnes physiques.
            Le répertoire Sirene gère des caractères majuscules non
            accentués avec caractères spéciaux (- & + @ ! ? * ° . % : € #).
            La dénomination peut parfois contenir la mention de la
            forme de la société (SA, SAS, SARL, etc.)

        - denominationUsuelle1UniteLegale :
            C'est le nom (ou les noms) sous lequel l'entreprise est
            connue du grand public. Cet élément d'identification de
            l'entreprise (sur trois champs) a été enregistré au
            niveau unité légale avant l'application de la norme
            d'échanges CFE de 2008. A partir de la norme 2008
            la dénomination usuelle est enregistrée
            au niveau de l'établissement sur un seul champ.

        Parameters:
            denomination_usuelle (bool):
                Use commercial name instead of legal name. Default to False.

        Returns:
            str|None:
                Company name or None.
        """

        output = self._get_nested_value(
            self.output_basic_data,
            "uniteLegale",
            "periodesUniteLegale",
            0,
        )
        if output is None:
            return None

        field = (
            "denominationUsuelle1UniteLegale" if denomination_usuelle else "denominationUniteLegale"
        )
        return output.get(field)

    def siret_siege(self) -> Optional[str]:
        """
        Get SIRET of headquarters.

        SIRET siège

        Le siège d'une unité légale est le lieu où sont
        centralisées l'administration et la direction
        effective de l'unité légale. À un instant donné,
        chaque unité légale a un seul siège. Mais,
        au cours de la vie de l'unité légale, le siège
        peut être différent. Chaque siège est identifié
        par un numéro Nic (Numéro Interne de Classement
        de l'établissement) qui respecte les règles d'attribution
        des numéros d'établissement. Le Nic est composé de quatre
        chiffres et d'un cinquième qui permet de contrôler
        la validité du numéro Siret (concaténation du numéro
        Siren et du Nic).

        Returns:
            str|None:
                Headquarters SIRET.
        """

        nic = self._get_nested_value(
            self.output_basic_data,
            "uniteLegale",
            "periodesUniteLegale",
            0,
            "nicSiegeUniteLegale",
        )
        if nic:
            return f"{self.siren}{nic}"
        return None

    def tva_intracommunautaire(self) -> str:
        """
        Calculate and return TVA intracommunautaire.

        TVA intracommunautaire

        Returns:
            str:
                TVA intracommunautaire.
        """

        clef = (12 + 3 * int(self.siren) % 97) % 97
        return f"FR{str(clef).zfill(2)}{self.siren}"

    def code_naf(self) -> Optional[str]:
        """
        Get NAF code (APE).

        Code NAF

        Lors de son inscription au répertoire, l'Insee
        attribue à toute unité légale un code dit « APEN »
        sur la base de la description de l'activité
        principale faite par le déclarant.

        Ce code est modifiable au cours de la vie
        de l'unité légale en fonction des déclarations
        de l'exploitant. Pour chaque unité légale,
        il existe à un instant donné un seul code « APEN ».
        Il est attribué selon la nomenclature en vigueur.
        La nomenclature en vigueur à la date de la mise
        en place d'API-Sirene est la Naf Rév2 et ce depuis
        le 01 Janvier 2008. Chaque code comporte 4 chiffres
        et une lettre. Toutes les unités légales actives au
        01/01/2008 ont eu leur code APE recodé dans la
        nouvelle nomenclature, ainsi de très nombreuses
        entreprises ont une période débutant à cette date.
        Au moment de la déclaration de l'entreprise,
        il peut arriver que l'Insee ne soit pas en mesure
        d'attribuer le bon code APE : la modalité 00.00Z
        peut alors être affectée provisoirement.

        Returns:
            str|None:
                NAF code (APE) or None.
        """

        return self._get_nested_value(
            self.output_basic_data,
            "uniteLegale",
            "periodesUniteLegale",
            0,
            "activitePrincipaleUniteLegale",
        )

    def nomenclature_activite_principale_unite_legale(self) -> Optional[str]:
        """
        Get nomenclature for main activity.

        Nomenclature Activite Principale Unite Legale

        Cette variable indique la nomenclature d'activité
        correspondant à la variable activitePrincipaleUniteLegale.

        NAFRev2 : Depuis le premier janvier 2008
        NAFRev1 : Du 1er janvier 2003 au 31 décembre 2007
        NAF1993 : Du 1er janvier 1993 au 31 décembre 2002
        NAP : Du 1er janvier 1973 au 31 décembre 1992

        Returns:
            str|None:
                Nomenclature for main activity or None.
        """

        return self._get_nested_value(
            self.output_metadata,
            "uniteLegale",
            "periodesUniteLegale",
            0,
            "nomenclatureActivitePrincipaleUniteLegale",
        )

    def categorie_juridique(self) -> Optional[str]:
        """
        Get legal category code.

        Catégorie juridique

        La catégorie juridique est un attribut des unités légales.
        Cette variable est à 1000 pour les personnes physiques.
        Lors de son dépôt de demande de création, le déclarant indique
        la forme juridique de l'unité légale qu'il crée,
        qui est ensuite traduite en code.

        Ce code est modifiable, à la marge, au cours de la vie de
        l'unité légale (pour les personnes morales) en fonction
        des déclarations de l'exploitant.

        Pour chaque unité légale, il existe à un instant donné
        un seul code Catégorie juridique.

        Il est attribué selon la nomenclature en vigueur.

        La nomenclature est disponible sur insee.fr :
        https://www.insee.fr/fr/information/2028129

        Returns:
            str|None:
                Legal category code.
        """

        return self._get_nested_value(
            self.output_basic_data,
            "uniteLegale",
            "periodesUniteLegale",
            0,
            "categorieJuridiqueUniteLegale",
        )

    def etat_administratif_unite_legale(self) -> Optional[str]:
        """
        Get administrative status (A=Active, C=Ceased).

        État Administratif Unite Legale

        L'état administratif d'une unité légale regroupe deux modalités :
        - A : Active
        - C : Cessée.

        Returns:
            str|None:
                Administrative status (A=Active, C=Ceased).
        """

        return self._get_nested_value(
            self.output_basic_data,
            "uniteLegale",
            "periodesUniteLegale",
            0,
            "etatAdministratifUniteLegale",
        )

    def date_creation(self) -> Optional[str]:
        """
        Get creation date (YYYY-MM-DD format).

        Date de création

        Date de création de l'unité légale
        Type : date
        Format AAAA-MM-JJ

        Returns:
            str|None:
                Creation date.
        """

        return self._get_nested_value(
            self.output_basic_data,
            "uniteLegale",
            "dateCreationUniteLegale",
        )

    def categorie_societe(self) -> Optional[str]:
        """
        Get company category (PME, ETI, GE).

        Catégorie de la société

        Cette variable indique la catégorie à laquelle appartient l'entreprise.
        Cette variable statistique n'est pas une variable du répertoire
        Sirene et est calculée par l'Insee.

        - Sur la définition de la catégorie d'entreprise :
            https://www.insee.fr/fr/metadonnees/definition/c1057
        - Sur la méthodologie de calcul et la diffusion de cette variable :
            https://www.insee.fr/fr/information/1730869

        Modalités :
        - PME : petite ou moyenne entreprise
        - ETI : entreprise de taille intermédiaire
        - GE : grande entreprise

        6 400 000 entreprises ont une catégorie d'entreprise renseignée.

        Returns:
            str|None:
                Company category (PME, ETI, GE).
        """

        return self._get_nested_value(
            self.output_basic_data,
            "uniteLegale",
            "categorieEntreprise",
        )

    def date_dernier_traitement_etablissement_unite_legale(self) -> Optional[str]:
        """
        Get last update date.

        Metadata info

        Date du Dernier Traitement de l'Unité Legale

        Date du dernier traitement de l'unité légale dans le répertoire Sirene.
        Cette date peut concerner des mises à jour de données du répertoire
        Sirene qui ne sont pas diffusées par API Sirene.

        De la forme AAAA-MM-JJTHH:MM:SS

        Cette variable peut être à null : 5 000 000 UL dont 4 000 000 unités purgées.

        Returns:
            str|None:
                Last update date.
        """

        return self._get_nested_value(
            self.output_metadata,
            "uniteLegale",
            "dateDernierTraitementUniteLegale",
        )

    def close(self):
        """Close HTTP client."""
        self.http_client.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(
        self,
        exc_type,
        exc_val,
        exc_tb,
    ):
        """Context manager exit."""
        self.close()


class EtablissementsClient(UniteLegaleClient):
    """
    Client for INSEE Établissements data.

    Extends UniteLegaleClient to add establishment-specific methods.
    """

    def __init__(
        self,
        siren: Optional[str] = None,
        siret: Optional[str] = None,
    ):
        """
        Initialize Etablissements client.

        Parameters:
            siren (str|None):
                SIREN code (9 digits).
            siret (str|None):
                SIRET code (14 digits).

        Raises:
            InvalidSirenError:
                If SIREN format is invalid.
            InvalidSiretError:
                If SIRET format is invalid.
        """

        # Validate SIRET if provided
        if siret:
            self.siret = SirenSiretValidator.validate_siret(siret)
            # Extract SIREN from SIRET if not provided
            if not siren:
                siren = self.siret[:9]
        else:
            self.siret = None

        # Initialize parent if SIREN provided
        if siren:
            super().__init__(siren)

        # Fetch establishment data if SIRET provided
        self.output_basic_data_etablissements: Optional[Dict[str, Any]] = None
        if self.siret:
            self.output_basic_data_etablissements = self._fetch_establishment_data()

    def _fetch_establishment_data(self) -> Dict[str, Any]:
        """Fetch establishment address data."""
        url = InseeUrlBuilder.siret_address_url(self.siret)
        return self._request_api(url)

    # Establishment Count Methods

    def nombre_etablissements(self) -> int:
        """
        Get total number of establishments.

        Nombre d'établissements

        Returns:
            int:
                Total number of establishments.
        """

        url = InseeUrlBuilder.siret_search_by_siren(self.siren)
        response = self._request_api(
            url=url,
        )
        return response.get(
            "header",
            {},
        ).get(
            "nombre",
            0,
        )

    def nombre_etablissements_actifs(self) -> int:
        """
        Get number of active establishments.

        Nombre d'établissements actifs.

        Returns:
            int:
                Number of active establishments.
        """

        url = InseeUrlBuilder.siret_search_by_siren(
            self.siren,
            champs=["etatAdministratifEtablissement", "siret"],
        )
        response = self._request_api(url)
        etablissements = response.get(
            "etablissements",
            [],
        )
        actifs = [
            etab
            for etab in etablissements
            if self._get_nested_value(
                etab,
                "periodesEtablissement",
                0,
                "etatAdministratifEtablissement",
            )
            == "A"
        ]
        return len(actifs)

    def sirets_etablissements_actifs(self) -> list:
        """
        Get list of active establishment SIRETs.

        SIRET des établissements actifs

        Returns:
            list:
                List of active establishment SIRETs
        """

        url = InseeUrlBuilder.siret_search_by_siren(
            self.siren,
            champs=["etatAdministratifEtablissement", "siret"],
        )
        response = self._request_api(url)
        etablissements = response.get("etablissements", [])
        return [
            etab.get("siret")
            for etab in etablissements
            if self._get_nested_value(
                etab,
                "periodesEtablissement",
                0,
                "etatAdministratifEtablissement",
            )
            == "A"
        ]

    def nombre_etablissements_fermes(self) -> int:
        """
        Get number of closed establishments.

        Nombre d'établissements fermés.

        Returns:
            int:
                Number of closed establishments.
        """

        url = InseeUrlBuilder.siret_search_by_siren(
            self.siren,
            champs=["etatAdministratifEtablissement", "siret"],
        )
        response = self._request_api(url)
        etablissements = response.get(
            "etablissements",
            [],
        )
        fermes = [
            etab
            for etab in etablissements
            if self._get_nested_value(
                etab,
                "periodesEtablissement",
                0,
                "etatAdministratifEtablissement",
            )
            == "F"
        ]
        return len(fermes)

    def sirets_etablissements_fermes(self) -> list:
        """
        Get list of closed establishment SIRETs.

        SIRET des établissements fermés

        Returns:
            list:
                List of closed establishment SIRETs.
        """

        url = InseeUrlBuilder.siret_search_by_siren(
            self.siren, champs=["etatAdministratifEtablissement", "siret"]
        )
        response = self._request_api(url=url)
        etablissements = response.get(
            "etablissements",
            [],
        )
        return [
            etab.get("siret")
            for etab in etablissements
            if self._get_nested_value(
                etab,
                "periodesEtablissement",
                0,
                "etatAdministratifEtablissement",
            )
            == "F"
        ]

    # Address Methods

    def complement_adresse_etablissement(self) -> Optional[str]:
        """
        Get address complement.

        Complement d'Adresse de l'Établissement

        Complément d'adresse de l'établissement, variable
        élémentaire constitutive de l'adresse.

        C'est une variable facultative qui précise l'adresse avec :
            - une indication d'étage, d'appartement, de porte, de N° de boîte à lettres,
            - la désignation d'un bâtiment, d'un escalier, d'une entrée, d'un bloc,
            - le nom d'une résidence, d'un ensemble...

        Returns:
            str|None:
                Address complement or None.
        """

        return self._get_nested_value(
            self.output_basic_data_etablissements,
            "etablissement",
            "adresseEtablissement",
            "complementAdresseEtablissement",
        )

    def voie_numero_etablissement(self) -> Optional[str]:
        """
        Get street number.

        Numéro de voie d'Établissement

        Numéro de voie, variable élémentaire constitutive de l'adresse.

        C'est une variable facultative. Si plusieurs N°s de voie
        sont indiqués (5-7, 5 à 7,...), l'information complète (5-7)
        ou (5 à 7) figure en complément d'adresse et le 1er des N°s
        (5 dans l'exemple) est porté dans la rubrique N° de voie.

        Returns:
            str|None:
                Street number or None.
        """

        return self._get_nested_value(
            self.output_basic_data_etablissements,
            "etablissement",
            "adresseEtablissement",
            "numeroVoieEtablissement",
        )

    def type_voie_etablissement(self) -> Optional[str]:
        """
        Get street type.

        Type de voie d'Établissement

        Le type de voie est un élément constitutif de l'adresse.
        Si le type de voie est d'une longueur inférieure ou
        égale à 4 caractères, le type de voie n'est pas abrégé.

        Ainsi, RUE ou QUAI sont écrits tels quels,
        alors que AVENUE est abrégée en AV.

        Returns:
            str|None:
                Street type or None.
        """

        return self._get_nested_value(
            self.output_basic_data_etablissements,
            "etablissement",
            "adresseEtablissement",
            "typeVoieEtablissement",
        )

    def voie_etablissement(self) -> Optional[str]:
        """
        Get street name.

        Voie d'Établissement

        Cette variable indique le libellé de voie de
        la commune de localisation de l'établissement,
        variable élémentaire constitutive de l'adresse.

        Cette variable n'est pas toujours renseignée en
        particulier dans les petites communes.

        Returns:
            str|None:
                Street name or None.
        """

        return self._get_nested_value(
            self.output_basic_data_etablissements,
            "etablissement",
            "adresseEtablissement",
            "libelleVoieEtablissement",
        )

    def code_postal_etablissement(self) -> Optional[str]:
        """
        Get postal code.

        Code Postal d'Établissement

        Cette variable indique le code postal de l'adresse
        de l'établissement. Pour les adresses à l'étranger
        (codeCommuneEtablissement commence par 99) le code
        postal est null.

        Returns:
            str|None:
                Postal code or None.
        """

        return self._get_nested_value(
            self.output_basic_data_etablissements,
            "etablissement",
            "adresseEtablissement",
            "codePostalEtablissement",
        )

    def ville_etablissement(self) -> Optional[str]:
        """
        Get city name.

        Ville d'Établissement

        Cette variable donne le libellé de la commune
        de localisation de l'établissementsi celui-ci
        n'est pas à l'étranger.

        Ce libellé est le libellé utilisé dans
        la ligne 6 d'adresse pour l'acheminement postal.

        Returns:
            str|None:
                City name or None.
        """

        return self._get_nested_value(
            self.output_basic_data_etablissements,
            "etablissement",
            "adresseEtablissement",
            "libelleCommuneEtablissement",
        )

    def departement_etablissement(self) -> Optional[str]:
        """
        Get department name.

        Departement (localisation) de l'établissement.

        Returns:
            str|None:
                Department name.
        """

        code_postal = self.code_postal_etablissement()
        if not code_postal:
            return None

        code_dept = code_postal[:2]
        url = InseeUrlBuilder.departement_url(
            code_departement=code_dept,
        )
        try:
            response = self._request_api(url)
            return response.get("intituleSansArticle")
        except RequestException:
            return None

    def region_etablissement(self) -> Optional[str]:
        """
        Get region name.

        Région (localisation) de de l'établissement

        Returns:
            str|None:
                Region name.
        """

        code_postal = self.code_postal_etablissement()
        if not code_postal:
            return None

        code_dept = code_postal[:2]
        url = InseeUrlBuilder.region_from_departement_url(code_dept)
        try:
            response = self._request_api(url)
            if response and len(response) > 0:
                return response[0].get("intituleSansArticle")
        except RequestException:
            return None

        return None

    # Additional CEDEX and Special Distribution Methods

    def code_cedex_etablissement(self) -> Optional[str]:
        """
        Get CEDEX code.

        Code CEDEX de l'Établissement.

        Cedex lié à l'établissement.

        Variable facultative constitutive de l'adresse.

        Returns:
            str|None:
                CODEX code.
        """

        url = InseeUrlBuilder.siret_url(
            self.siret,
            champs=["codeCedexEtablissement"],
            masquer_nulles=True,
        )
        response = self._request_api(url)
        return self._get_nested_value(
            response,
            "etablissement",
            "adresseEtablissement",
            "codeCedexEtablissement",
        )

    def cedex(self) -> Optional[str]:
        """
        Get CEDEX label.

        CEDEX

        Cette variable donne le libellé correspondant
        au code Cedex de l'établissement si celui-ci
        est non null.

        Ce libellé est le libellé utilisé dans la ligne
        6 d'adresse pour l'acheminement postal.

        Returns:
            str|None:
                CEDEX label.
        """

        url = InseeUrlBuilder.siret_url(
            self.siret,
            champs=["libelleCedexEtablissement"],
            masquer_nulles=True,
        )
        response = self._request_api(url)
        return self._get_nested_value(
            response,
            "etablissement",
            "adresseEtablissement",
            "libelleCedexEtablissement",
        )

    def distribution_speciale(self) -> Optional[str]:
        """
        Get special distribution info (BP, TSA, etc.).

        Distribution spéciale

        Cette variable reprend les éléments particuliers
        qui accompagnent une adresse de distribution spéciale.

        Variable facultative constitutive de l'adresse

        Exemples de début de modalités attendues :
        - BP : Boîte postale
        - TSA : Tri par service à l'arrivée
        - LP : Local postal
        - RP : Référence postale
        - SP : Secteur postal
        - CP : Case postale
        - CE : Case entreprise
        - CS : Course spéciale
        - CEDEX : Courrier d'entreprise à distribution exceptionnelle
        - CIDEX : Courrier individuel à distribution exceptionnelle

        Returns:
            str|None:
                Special distribution info (BP, TSA, etc.).
        """

        url = InseeUrlBuilder.siret_url(
            self.siret,
            champs=["distributionSpecialeEtablissement"],
            masquer_nulles=True,
        )
        response = self._request_api(url)
        return self._get_nested_value(
            response,
            "etablissement",
            "adresseEtablissement",
            "distributionSpecialeEtablissement",
        )
