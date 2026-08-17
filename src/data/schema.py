from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

@dataclass
class ICSRRecord:
    safetyreportid: int
    safetyreportversion: Optional[int]
    primarysourcecountry: Optional[str]
    occurcountry: Optional[str]
    primarysource_reportercountry: Optional[str]
    receivedate: int  # YYYYMMDD format
    receiptdate: Optional[int]
    serious: str  # 'serious' or 'not serious'
    seriousnessdeath: str  # 'yes' / 'no'
    seriousnesslifethreatening: str
    seriousnesshospitalization: str
    seriousnessdisabling: str
    seriousnesscongenitalanomali: str
    seriousnessother: str
    fulfillexpeditecriteria: str
    patient_patientonsetage: Optional[float]
    patient_patientonsetageunit: Optional[str]
    patient_patientsex: Optional[str]
    patient_reaction_reactionmeddrapt: str
    patient_reaction_reactionoutcome: Optional[str]
    drugs: Optional[str]
    patient_summary_narrativeincludeclinical: Optional[str]
    raw_row: Dict[str, Any] = field(default_factory=dict)
