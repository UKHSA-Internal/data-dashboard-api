from enum import Enum

from validation.enums.helper_enum import BaseEnum


class _InfectiousDiseaseChildTheme(Enum):
    VACCINE_PREVENTABLE = "vaccine_preventable"
    RESPIRATORY = "respiratory"
    BLOODSTREAM_INFECTION = "bloodstream_infection"
    BLOODBORNE = "bloodborne"
    GASTROINTESTINAL = "gastrointestinal"
    ANTIMICROBIAL_RESISTANCE = "antimicrobial_resistance"
    CONTACT = "contact"
    CHILDHOOD_ILLNESS = "childhood_illness"
    INVASIVE_BACTERIAL_INFECTIONS = "invasive_bacterial_infections"
    VECTOR_BORNE = "vector_borne"
    PATHOGEN_GENOMICS = "pathogen_genomics"


class _ExtremeEventChildTheme(Enum):
    WEATHER_ALERT = "weather_alert"
    MORTALITY_REPORT = "mortality-report"


class _ImmunisationChildTheme(Enum):
    CHILDHOOD_VACCINES = "childhood-vaccines"


class _MedicinesChildTheme(Enum):
    ANTIMICROBIALS = "antimicrobials"


class _NonCommunicableChildTheme(Enum):
    RESPIRATORY = "respiratory"


class _ClimateAndEnvironmentChildTheme(Enum):
    VECTORS = "vectors"
    CHEMICAL_EXPOSURE = "chemical_exposure"
    SEASONAL_ENVIRONMENTAL = "seasonal_environmental"


class _VectorsTopic(Enum):
    TICKS = "ticks"


class _ChemicalExposureTopic(Enum):
    LEAD = "Lead"


class _SeasonalEnvironmentalTopic(Enum):
    HEAT_OR_SUNSTROKE = "heat-or-sunstroke"
    HEAT_OR_SUNBURN = "heat-or-sunburn"
    IMPACT_OF_COLD = "impact-of-cold"


class _VaccinePreventableTopic(Enum):
    MEASLES = "Measles"


class _ContactTopic(Enum):
    MPOX_CLADE_1B = "mpox-clade-1b"
    MPOX_CLADE_2B = "mpox-clade-2b"
    MPOX = "mpox"


class _ChildhoodIllnessTopic(Enum):
    SCARLET_FEVER = "Scarlet-fever"


class _BloodbourneTopic(Enum):
    HEPATITIS_B = "Hepatitis-B"
    HEPATITIS_C = "Hepatitis-C"
    HIV = "HIV"
    TRANSFUSION_SAFETY = "transfusion-safety"


class _MortalityReportTopic(Enum):
    HEAT_MORTALITY = "Heat-mortality"


class _WeatherAlertTopic(Enum):
    HEAT_ALERT = "Heat-alert"
    COLD_ALERT = "Cold-alert"


class _ChildhoodVaccinesTopic(Enum):
    MMR1 = "MMR1"
    MMR2 = "MMR2"
    FOUR_IN_ONE = "4-in-1"
    SIX_IN_ONE = "6-in-1"
    HIB_MEN_C = "Hib-MenC"
    MEN_B = "MenB"
    MEN_B_BOOSTER = "MenB-booster"
    PNEUMOCOCCAL = "pneumococcal"
    ROTAVIRUS = "rotavirus"
    VARICELLA = "varicella"
    SIX_IN_ONE_DOSE_TWO = "6-in-1-dose2"


class _VectorBorneTopic(Enum):
    LYME = "lyme"


class _RespiratoryTopic(Enum):
    COVID_19 = "COVID-19"
    COVID_19_LIKE = "COVID-19-like"
    INFLUENZA = "Influenza"
    INFLUENZA_LIKE = "influenza-like"
    RSV = "RSV"
    ACUTE_BRONCHIOLITIS = "acute-bronchiolitis"
    ACUTE_RESPIRATORY_INFECTION = "acute-respiratory-infection"
    HMPV = "hMPV"
    PARAINFLUENZA = "Parainfluenza"
    RHINOVIRUS = "Rhinovirus"
    ADENOVIRUS = "Adenovirus"
    ASTHMA = "asthma"
    UPPER_RESPIRATORY_TRACT_INFECTION = "upper-respiratory-tract-infection"
    LOWER_RESPIRATORY_TRACT_INFECTION = "lower-respiratory-tract-infection"
    MYCOPLASMA = "mycoplasma"


class _InvasiveBacterialInfectionsTopic(Enum):
    IGAS = "iGAS"
    MENINGOCOCCAL_DISEASE = "Meningococcal-disease"


class _BloodstreamInfectionTopic(Enum):
    MRSA = "MRSA"
    MSSA = "MSSA"
    E_COLI = "E-coli"
    KLEBSIELLA_SPP = "Klebsiella-spp"
    PSEUDOMONAS_AERUGINOSA = "Pseudomonas-aeruginosa"


class _GastrointestinalTopic(Enum):
    C_DIFFICILE = "C-difficile"
    NOROVIRUS = "norovirus"


class _AntimicrobialResistanceTopic(Enum):
    E_COLI = "E-coli"
    S_PNEUMONIAE = "S-pneumoniae"
    P_AERUGINOSA = "P-aeruginosa"
    K_PNEUMONIAE = "K-pneumoniae"
    E_FAECIUM = "E-faecium"
    E_FAECALIS = "E-faecalis"
    CARBAPENAMASE_PRODUCING_ORGANISMS = "carbapenamase-producing-organisms"


class _AntimicrobialsTopic(Enum):
    ANTIBIOTICS = "antibiotics"


class _PathogenGenomicsTopic(Enum):
    PATHOGENS = "pathogens"


class ParentTheme(Enum):
    INFECTIOUS_DISEASE = "infectious_disease"
    EXTREME_EVENT = "extreme_event"
    NON_COMMUNICABLE = "non-communicable"
    CLIMATE_AND_ENVIRONMENT = "climate_and_environment"
    IMMUNISATION = "immunisation"
    MEDICINES = "medicines"


class ChildTheme(BaseEnum):
    INFECTIOUS_DISEASE = _InfectiousDiseaseChildTheme
    EXTREME_EVENT = _ExtremeEventChildTheme
    NON_COMMUNICABLE = _NonCommunicableChildTheme
    CLIMATE_AND_ENVIRONMENT = _ClimateAndEnvironmentChildTheme
    CHILDHOOD_ILLNESS = _ChildhoodIllnessTopic
    IMMUNISATION = _ImmunisationChildTheme
    MEDICINES = _MedicinesChildTheme


class Topic(BaseEnum):
    WEATHER_ALERT = _WeatherAlertTopic
    MORTALITY_REPORT = _MortalityReportTopic
    VACCINE_PREVENTABLE = _VaccinePreventableTopic
    RESPIRATORY = _RespiratoryTopic
    VECTOR_BORNE = _VectorBorneTopic
    BLOODSTREAM_INFECTION = _BloodstreamInfectionTopic
    BLOODBORNE = _BloodbourneTopic
    GASTROINTESTINAL = _GastrointestinalTopic
    ANTIMICROBIAL_RESISTANCE = _AntimicrobialResistanceTopic
    ANTIMICROBIALS = _AntimicrobialsTopic
    CONTACT = _ContactTopic
    VECTORS = _VectorsTopic
    INVASIVE_BACTERIAL_INFECTIONS = _InvasiveBacterialInfectionsTopic
    CHILDHOOD_ILLNESS = _ChildhoodIllnessTopic
    CHEMICAL_EXPOSURE = _ChemicalExposureTopic
    SEASONAL_ENVIRONMENTAL = _SeasonalEnvironmentalTopic
    CHILDHOOD_VACCINES = _ChildhoodVaccinesTopic
    PATHOGEN_GENOMICS = _PathogenGenomicsTopic
