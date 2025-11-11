from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum


class KAMStage(str, Enum):
    DISCOVERY = "discovery"
    DEVELOPMENT = "development"
    EXPANSION = "expansion"
    RETENTION = "retention"


class OpportunityStatus(str, Enum):
    LEAD = "lead"
    QUALIFIED = "qualified"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    WON = "won"
    LOST = "lost"


class InMemoryDatabase:
    def __init__(self):
        self.users: Dict[str, dict] = {}
        self.accounts: Dict[str, dict] = {}
        self.contacts: Dict[str, dict] = {}
        self.meetings: Dict[str, dict] = {}
        self.opportunities: Dict[str, dict] = {}
        self.ai_insights: Dict[str, dict] = {}
        
    def reset(self):
        self.__init__()


db = InMemoryDatabase()
