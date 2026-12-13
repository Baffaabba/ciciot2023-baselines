"""Label handling for CICIoT2023.

The dataset has 34 classes (33 attacks plus benign traffic). The paper that
introduced it also groups them into 8 classes and into 2 classes. This module
maps the raw label to all three schemes.
"""

BENIGN = "BenignTraffic"

GROUPS_8 = {
    "DDoS": [
        "DDoS-ACK_Fragmentation", "DDoS-UDP_Flood", "DDoS-SlowLoris",
        "DDoS-ICMP_Flood", "DDoS-RSTFINFlood", "DDoS-PSHACK_Flood",
        "DDoS-HTTP_Flood", "DDoS-UDP_Fragmentation", "DDoS-ICMP_Fragmentation",
        "DDoS-TCP_Flood", "DDoS-SYN_Flood", "DDoS-SynonymousIP_Flood",
    ],
    "DoS": ["DoS-TCP_Flood", "DoS-HTTP_Flood", "DoS-SYN_Flood", "DoS-UDP_Flood"],
    "Recon": [
        "Recon-PingSweep", "Recon-OSScan", "VulnerabilityScan",
        "Recon-PortScan", "Recon-HostDiscovery",
    ],
    "Web": [
        "SqlInjection", "CommandInjection", "Backdoor_Malware",
        "Uploading_Attack", "XSS", "BrowserHijacking",
    ],
    "BruteForce": ["DictionaryBruteForce"],
    "Spoofing": ["DNS_Spoofing", "MITM-ArpSpoofing"],
    "Mirai": ["Mirai-greip_flood", "Mirai-greeth_flood", "Mirai-udpplain"],
    "Benign": [BENIGN],
}

_LOOKUP = {lab.lower(): grp for grp, labs in GROUPS_8.items() for lab in labs}

# Used only when a label is not in the list above (for example a spelling
# variant in a later release of the files).
_PREFIXES = [
    ("ddos", "DDoS"), ("dos", "DoS"), ("recon", "Recon"),
    ("vulnerabilityscan", "Recon"), ("mirai", "Mirai"),
    ("dns_spoof", "Spoofing"), ("mitm", "Spoofing"),
    ("dictionarybruteforce", "BruteForce"), ("benign", "Benign"),
]


def to_8(label: str) -> str:
    key = str(label).strip().lower()
    if key in _LOOKUP:
        return _LOOKUP[key]
    for prefix, grp in _PREFIXES:
        if key.startswith(prefix):
            return grp
    return "Web"


def to_2(label: str) -> str:
    return "Benign" if to_8(label) == "Benign" else "Attack"


def to_34(label: str) -> str:
    return str(label).strip()


SCHEMES = {"34": to_34, "8": to_8, "2": to_2}


def unknown_labels(labels):
    """Return raw labels that are not in the official 34-class list."""
    return sorted({str(l).strip() for l in labels if str(l).strip().lower() not in _LOOKUP})
