"""
Currency & Money Gate API v0.3 - ISO 4217 Currency Table
Complete embedded table of currency codes and their minor unit information.
"""

# ISO 4217 Currency Table
# Format: currency_code -> (minor_units_divisor, decimal_places)
# minor_units_divisor: how many minor units make one major unit (100 for cents, 1 for no decimals)
# decimal_places: number of decimal places allowed

CURRENCY_TABLE: dict[str, tuple[int, int]] = {
    # Zero decimal currencies
    "BIF": (1, 0),   # Burundian Franc
    "CLP": (1, 0),   # Chilean Peso
    "DJF": (1, 0),   # Djiboutian Franc
    "GNF": (1, 0),   # Guinean Franc
    "ISK": (1, 0),   # Icelandic Króna
    "JPY": (1, 0),   # Japanese Yen
    "KMF": (1, 0),   # Comorian Franc
    "KRW": (1, 0),   # South Korean Won
    "PYG": (1, 0),   # Paraguayan Guaraní
    "RWF": (1, 0),   # Rwandan Franc
    "UGX": (1, 0),   # Ugandan Shilling
    "UYI": (1, 0),   # Uruguay Peso en Unidades Indexadas
    "VND": (1, 0),   # Vietnamese Đồng
    "VUV": (1, 0),   # Vanuatu Vatu
    "XAF": (1, 0),   # CFA Franc BEAC
    "XOF": (1, 0),   # CFA Franc BCEAO
    "XPF": (1, 0),   # CFP Franc
    
    # Two decimal currencies (most common)
    "AED": (100, 2),   # UAE Dirham
    "AFN": (100, 2),   # Afghan Afghani
    "ALL": (100, 2),   # Albanian Lek
    "AMD": (100, 2),   # Armenian Dram
    "ANG": (100, 2),   # Netherlands Antillean Guilder
    "AOA": (100, 2),   # Angolan Kwanza
    "ARS": (100, 2),   # Argentine Peso
    "AUD": (100, 2),   # Australian Dollar
    "AWG": (100, 2),   # Aruban Florin
    "AZN": (100, 2),   # Azerbaijani Manat
    "BAM": (100, 2),   # Bosnia and Herzegovina Convertible Mark
    "BBD": (100, 2),   # Barbadian Dollar
    "BDT": (100, 2),   # Bangladeshi Taka
    "BGN": (100, 2),   # Bulgarian Lev
    "BMD": (100, 2),   # Bermudian Dollar
    "BND": (100, 2),   # Brunei Dollar
    "BOB": (100, 2),   # Bolivian Boliviano
    "BRL": (100, 2),   # Brazilian Real
    "BSD": (100, 2),   # Bahamian Dollar
    "BTN": (100, 2),   # Bhutanese Ngultrum
    "BWP": (100, 2),   # Botswana Pula
    "BYN": (100, 2),   # Belarusian Ruble
    "BZD": (100, 2),   # Belize Dollar
    "CAD": (100, 2),   # Canadian Dollar
    "CDF": (100, 2),   # Congolese Franc
    "CHF": (100, 2),   # Swiss Franc
    "CNY": (100, 2),   # Chinese Yuan
    "COP": (100, 2),   # Colombian Peso
    "CRC": (100, 2),   # Costa Rican Colón
    "CUP": (100, 2),   # Cuban Peso
    "CVE": (100, 2),   # Cape Verdean Escudo
    "CZK": (100, 2),   # Czech Koruna
    "DKK": (100, 2),   # Danish Krone
    "DOP": (100, 2),   # Dominican Peso
    "DZD": (100, 2),   # Algerian Dinar
    "EGP": (100, 2),   # Egyptian Pound
    "ERN": (100, 2),   # Eritrean Nakfa
    "ETB": (100, 2),   # Ethiopian Birr
    "EUR": (100, 2),   # Euro
    "FJD": (100, 2),   # Fijian Dollar
    "FKP": (100, 2),   # Falkland Islands Pound
    "GBP": (100, 2),   # British Pound Sterling
    "GEL": (100, 2),   # Georgian Lari
    "GHS": (100, 2),   # Ghanaian Cedi
    "GIP": (100, 2),   # Gibraltar Pound
    "GMD": (100, 2),   # Gambian Dalasi
    "GTQ": (100, 2),   # Guatemalan Quetzal
    "GYD": (100, 2),   # Guyanese Dollar
    "HKD": (100, 2),   # Hong Kong Dollar
    "HNL": (100, 2),   # Honduran Lempira
    "HRK": (100, 2),   # Croatian Kuna
    "HTG": (100, 2),   # Haitian Gourde
    "HUF": (100, 2),   # Hungarian Forint
    "IDR": (100, 2),   # Indonesian Rupiah
    "ILS": (100, 2),   # Israeli New Shekel
    "INR": (100, 2),   # Indian Rupee
    "IQD": (100, 2),   # Iraqi Dinar (note: sometimes listed as 3)
    "IRR": (100, 2),   # Iranian Rial
    "JMD": (100, 2),   # Jamaican Dollar
    "JOD": (100, 2),   # Jordanian Dinar (note: actually 3 decimals in practice)
    "KES": (100, 2),   # Kenyan Shilling
    "KGS": (100, 2),   # Kyrgyzstani Som
    "KHR": (100, 2),   # Cambodian Riel
    "KYD": (100, 2),   # Cayman Islands Dollar
    "KZT": (100, 2),   # Kazakhstani Tenge
    "LAK": (100, 2),   # Lao Kip
    "LBP": (100, 2),   # Lebanese Pound
    "LKR": (100, 2),   # Sri Lankan Rupee
    "LRD": (100, 2),   # Liberian Dollar
    "LSL": (100, 2),   # Lesotho Loti
    "MAD": (100, 2),   # Moroccan Dirham
    "MDL": (100, 2),   # Moldovan Leu
    "MGA": (100, 2),   # Malagasy Ariary
    "MKD": (100, 2),   # Macedonian Denar
    "MMK": (100, 2),   # Myanmar Kyat
    "MNT": (100, 2),   # Mongolian Tögrög
    "MOP": (100, 2),   # Macanese Pataca
    "MRU": (100, 2),   # Mauritanian Ouguiya
    "MUR": (100, 2),   # Mauritian Rupee
    "MVR": (100, 2),   # Maldivian Rufiyaa
    "MWK": (100, 2),   # Malawian Kwacha
    "MXN": (100, 2),   # Mexican Peso
    "MYR": (100, 2),   # Malaysian Ringgit
    "MZN": (100, 2),   # Mozambican Metical
    "NAD": (100, 2),   # Namibian Dollar
    "NGN": (100, 2),   # Nigerian Naira
    "NIO": (100, 2),   # Nicaraguan Córdoba
    "NOK": (100, 2),   # Norwegian Krone
    "NPR": (100, 2),   # Nepalese Rupee
    "NZD": (100, 2),   # New Zealand Dollar
    "PAB": (100, 2),   # Panamanian Balboa
    "PEN": (100, 2),   # Peruvian Sol
    "PGK": (100, 2),   # Papua New Guinean Kina
    "PHP": (100, 2),   # Philippine Peso
    "PKR": (100, 2),   # Pakistani Rupee
    "PLN": (100, 2),   # Polish Złoty
    "QAR": (100, 2),   # Qatari Riyal
    "RON": (100, 2),   # Romanian Leu
    "RSD": (100, 2),   # Serbian Dinar
    "RUB": (100, 2),   # Russian Ruble
    "SAR": (100, 2),   # Saudi Riyal
    "SBD": (100, 2),   # Solomon Islands Dollar
    "SCR": (100, 2),   # Seychellois Rupee
    "SDG": (100, 2),   # Sudanese Pound
    "SEK": (100, 2),   # Swedish Krona
    "SGD": (100, 2),   # Singapore Dollar
    "SHP": (100, 2),   # Saint Helena Pound
    "SLE": (100, 2),   # Sierra Leonean Leone
    "SOS": (100, 2),   # Somali Shilling
    "SRD": (100, 2),   # Surinamese Dollar
    "SSP": (100, 2),   # South Sudanese Pound
    "STN": (100, 2),   # São Tomé and Príncipe Dobra
    "SVC": (100, 2),   # Salvadoran Colón
    "SYP": (100, 2),   # Syrian Pound
    "SZL": (100, 2),   # Swazi Lilangeni
    "THB": (100, 2),   # Thai Baht
    "TJS": (100, 2),   # Tajikistani Somoni
    "TMT": (100, 2),   # Turkmenistani Manat
    "TOP": (100, 2),   # Tongan Paʻanga
    "TRY": (100, 2),   # Turkish Lira
    "TTD": (100, 2),   # Trinidad and Tobago Dollar
    "TWD": (100, 2),   # New Taiwan Dollar
    "TZS": (100, 2),   # Tanzanian Shilling
    "UAH": (100, 2),   # Ukrainian Hryvnia
    "USD": (100, 2),   # US Dollar
    "UYU": (100, 2),   # Uruguayan Peso
    "UZS": (100, 2),   # Uzbekistani Som
    "VES": (100, 2),   # Venezuelan Bolívar Soberano
    "WST": (100, 2),   # Samoan Tālā
    "XCD": (100, 2),   # East Caribbean Dollar
    "YER": (100, 2),   # Yemeni Rial
    "ZAR": (100, 2),   # South African Rand
    "ZMW": (100, 2),   # Zambian Kwacha
    "ZWL": (100, 2),   # Zimbabwean Dollar
    
    # Three decimal currencies
    "BHD": (1000, 3),  # Bahraini Dinar
    "IQD": (1000, 3),  # Iraqi Dinar (corrected - officially 3 decimals)
    "JOD": (1000, 3),  # Jordanian Dinar (corrected - officially 3 decimals)
    "KWD": (1000, 3),  # Kuwaiti Dinar
    "LYD": (1000, 3),  # Libyan Dinar
    "OMR": (1000, 3),  # Omani Rial
    "TND": (1000, 3),  # Tunisian Dinar
    
    # Four decimal currencies
    "CLF": (10000, 4),  # Chilean Unidad de Fomento
    "UYW": (10000, 4),  # Unidad Previsional (Uruguay)
}


def get_currency_info(code: str) -> tuple[int, int] | None:
    """
    Get currency information by ISO 4217 code.
    
    Args:
        code: ISO 4217 currency code (must be uppercase)
        
    Returns:
        Tuple of (minor_units_divisor, decimal_places) or None if not found
    """
    return CURRENCY_TABLE.get(code)


def is_valid_currency(code: str) -> bool:
    """Check if a currency code is valid (exists in table)."""
    return code in CURRENCY_TABLE


def get_decimal_places(code: str) -> int | None:
    """Get the number of decimal places for a currency."""
    info = CURRENCY_TABLE.get(code)
    return info[1] if info else None


def get_minor_units_divisor(code: str) -> int | None:
    """Get the minor units divisor for a currency."""
    info = CURRENCY_TABLE.get(code)
    return info[0] if info else None
