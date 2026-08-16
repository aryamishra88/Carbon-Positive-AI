"""State and Administrative Boundary Mappings for CarbonPositive AI.

================================================================================
IMPORTANT NOTICE:
Initial application administrative codes; not an authoritative LGD identifier.
Source object IDs and Survey of India official names are preserved separately.
================================================================================
"""

import re
from typing import Dict, Optional, Tuple

# Mapping from Survey of India STATE name to deterministic application administrative code
STATE_CODE_MAPPINGS: Dict[str, str] = {
    "DADRA & NAGAR HAVELI & DAMAN & DIU": "IN-DH",
    "JAMMU AND KASHMIR": "IN-JK",
    "LADAKH": "IN-LA",
    "HIMACHAL PRADESH": "IN-HP",
    "ARUNACHAL PRADESH": "IN-AR",
    "ASSAM": "IN-AS",
    "MANIPUR": "IN-MN",
    "MEGHALAYA": "IN-ML",
    "MIZORAM": "IN-MZ",
    "NAGALAND": "IN-NL",
    "SIKKIM": "IN-SK",
    "LAKSHADWEEP": "IN-LD",
    "ANDAMAN & NICOBAR": "IN-AN",
    "WEST BENGAL": "IN-WB",
    "KERALA": "IN-KL",
    "CHHATTISGARH": "IN-CG",
    "ODISHA": "IN-OD",
    "CHANDIGARH": "IN-CH",
    "DELHI": "IN-DL",
    "GUJARAT": "IN-GJ",
    "HARYANA": "IN-HR",
    "PUNJAB": "IN-PB",
    "UTTAR PRADESH": "IN-UP",
    "KARNATAKA": "IN-KA",
    "ANDHRA PRADESH": "IN-AP",
    "BIHAR": "IN-BR",
    "GOA": "IN-GA",
    "JHARKHAND": "IN-JH",
    "MADHYA PRADESH": "IN-MP",
    "MAHARASHTRA": "IN-MH",
    "PUDUCHERRY": "IN-PY",
    "RAJASTHAN": "IN-RJ",
    "TAMIL NADU": "IN-TN",
    "TELANGANA": "IN-TS",
    "TRIPURA": "IN-TR",
    "UTTARAKHAND": "IN-UK",
}

# Mapping for inter-state disputed territorial polygons (segregated from normal states table)
DISPUTED_FEATURE_MAPPINGS: Dict[str, str] = {
    "DISPUTED (MADHYA PRADESH & GUJARAT)": "DISP_MP_GJ",
    "DISPUTED (MADHYA PRADESH & RAJASTHAN)": "DISP_MP_RJ",
    "DISPUTED (RAJATHAN & GUJARAT)": "DISP_RJ_GJ",
    "DISPUTED (WEST BENGAL , BIHAR & JHARKHAND)": "DISP_WB_BR_JH",
}

# Set of Union Territory names
UNION_TERRITORIES = {
    "DADRA & NAGAR HAVELI & DAMAN & DIU",
    "JAMMU AND KASHMIR",
    "LADAKH",
    "LAKSHADWEEP",
    "ANDAMAN & NICOBAR",
    "CHANDIGARH",
    "DELHI",
    "PUDUCHERRY",
}


def normalize_name(name: str) -> str:
    """Normalizes whitespace in administrative names."""
    if not name:
        return ""
    # Collapse multiple consecutive whitespace characters into a single space
    return " ".join(name.strip().split())


def resolve_state_record(source_name: str) -> Tuple[str, str, bool, bool]:
    """Resolves a raw source STATE name to (normalized_name, code, is_ut, is_disputed).

    Args:
        source_name: Raw STATE attribute string from shapefile.

    Returns:
        tuple: (normalized_name, code, is_union_territory, is_disputed)

    Raises:
        ValueError: If state name is unmapped or unknown.
    """
    clean_name = normalize_name(source_name)

    # 1. Check Disputed mapping
    if clean_name in DISPUTED_FEATURE_MAPPINGS:
        code = DISPUTED_FEATURE_MAPPINGS[clean_name]
        return clean_name, code, False, True

    # 2. Check Standard State/UT mapping
    if clean_name in STATE_CODE_MAPPINGS:
        code = STATE_CODE_MAPPINGS[clean_name]
        is_ut = clean_name in UNION_TERRITORIES
        return clean_name, code, is_ut, False

    # Fail explicitly — never guess or auto-generate code
    raise ValueError(
        f"Unmapped administrative STATE name encountered in dataset: '{source_name}'. "
        f"Import rejected under strict no-guessing policy."
    )
