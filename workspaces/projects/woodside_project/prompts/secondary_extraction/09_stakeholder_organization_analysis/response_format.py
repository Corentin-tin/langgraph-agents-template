from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class Expectation(BaseModel):
    expectation: str = Field(description="Concise expectation that [THE STAKEHOLDER] has of [THE COMPANY].")
    priority: Optional[int] = Field(description="Priority level assigned by [THE STAKEHOLDER] to this expectation (1-10, where 10 is highest). Score guidance: 10=Absolutely vital/non-negotiable; 9=Critical to relationship; 8=Very high importance; 7=High importance; 6=Above average importance; 5=Moderate importance; 4=Somewhat important; 3=Limited importance; 2=Low importance; 1=Minimal importance/nice-to-have.")

class Criticality(BaseModel):
    score: int = Field(description="Criticality score (1-10) indicating how important [THE STAKEHOLDER] is to [THE COMPANY]. Score guidance: 10=Vital/Indispensable, operations impossible without them; 9=Crucial to business success; 8=Highly critical to strategy; 7=Very important to operations; 6=Important for competitive advantage; 5=Moderately important; 4=Relevant but limited impact; 3=Some minor influence; 2=Limited relevance; 1=Minimal importance.")
    justification: str = Field(description="Short rationale, citing article evidence, for why this criticality score was assigned.")

class Power(BaseModel):
    score: int = Field(description="Power score (1-10) indicating how much direct influence [THE STAKEHOLDER] has over [THE COMPANY]'s decisions or operations. Score guidance: 10=Absolute control over company decisions; 9=Near-complete authority over major decisions; 8=Significant veto power; 7=Strong influence on strategy; 6=Considerable influence on operations; 5=Moderate decision influence; 4=Some ability to affect specific areas; 3=Limited influence on narrow issues; 2=Minimal direct influence; 1=Virtually no direct power.")
    justification: str = Field(description="Short rationale, citing article evidence, for why this power score was assigned.")

class Influence(BaseModel):
    score: int = Field(description="Influence score (1-10) measuring [THE STAKEHOLDER]'s ability to impact public opinion or other stakeholders relevant to [THE COMPANY]. Score guidance: 10=Industry-defining influence, shapes entire market; 9=Dominant influencer across all stakeholders; 8=Major influence on multiple stakeholder groups; 7=Strong influence on key stakeholder segments; 6=Significant sectoral influence; 5=Moderate influence on select stakeholders; 4=Notable but limited influence scope; 3=Some influence on specific groups; 2=Minor influence on few stakeholders; 1=Minimal external influence.")
    justification: str = Field(description="Short rationale, citing article evidence, for why this influence score was assigned.")

class Salience(BaseModel):
    score: int = Field(description="Salience score (1-10) indicating [THE STAKEHOLDER]'s willingness or incentive to act on matters related to [THE COMPANY], in the context of the article. Score guidance: 10=Fully engaged on all company matters; 9=Highly proactive with consistent action; 8=Very motivated to engage regularly; 7=Actively involved on important issues; 6=Frequently takes action; 5=Moderately engaged on specific matters; 4=Occasionally acts on selected issues; 3=Limited engagement patterns; 2=Rarely takes action; 1=Minimal interest in acting.")
    justification: str = Field(description="Short rationale, citing article evidence, for why this salience score was assigned.")

class Stakeholder(BaseModel):
    relationship_types: List[str] = Field(description="Array describing HOW [THE COMPANY] RELATES TO [THE STAKEHOLDER]: choose any that apply from 'Internal', 'Customer/Client', 'Supplier/Vendor', 'Competitor', 'Regulator/Authority', 'Investor/Shareholder', 'Partner/Ally', 'Industry Peer', 'Critic/Opponent', 'Beneficiary', 'Research/Innovation Partner', 'Community Stakeholder', 'Media/Influencer', 'Industry Association', 'Distribution Channel', or 'Other'.")
    criticality: Criticality = Field(description="Assessment of how critical [THE STAKEHOLDER] is to [THE COMPANY].")
    power: Power = Field(description="Assessment of how much direct power [THE STAKEHOLDER] has over [THE COMPANY].")
    influence: Influence = Field(description="Assessment of how much external influence [THE STAKEHOLDER] has on public opinion or other stakeholders relevant to [THE COMPANY].")
    salience: Salience = Field(description="Assessment of [THE STAKEHOLDER]'s willingness or incentive to act on matters related to [THE COMPANY].")
    interest_alignment: Literal["Aligned", "Differing", "Neutral"] = Field(description="Whether [THE STAKEHOLDER]'s interests align with [THE COMPANY]'s interests.")
    interest_justification: str = Field(description="1-2 sentences explaining WHY the chosen interest alignment applies between [THE COMPANY] AND [THE STAKEHOLDER].")
    dependency_direction: Literal["Company depends on stakeholder", "Stakeholder depends on company", "Mutual dependency", "No significant dependency"] = Field(description="Direction of dependency BETWEEN [THE COMPANY] AND [THE STAKEHOLDER]. Select 'Company depends on stakeholder' if [THE COMPANY] relies on [THE STAKEHOLDER] for critical inputs, approvals, or support. Select 'Stakeholder depends on company' if [THE STAKEHOLDER] relies on [THE COMPANY] for business, services, or outcomes. Select 'Mutual dependency' when both parties significantly depend on each other. Select 'No significant dependency' when neither party heavily relies on the other.")
    dependency_justification: str = Field(description="Brief text justifying the selected dependency direction with reference to [THE COMPANY] AND [THE STAKEHOLDER].")
    expectations: List[Expectation] = Field(description="Array of expectations that [THE STAKEHOLDER] holds toward [THE COMPANY].")
    company_expectations: str = Field(description="What [THE COMPANY] seeks to gain from its relationship with [THE STAKEHOLDER]; leave empty if not specified in the article.")
    influence_mechanism: str = Field(description="Explanation of HOW [THE STAKEHOLDER] INFLUENCES OR IS INFLUENCED BY [THE COMPANY] according to the article, or common sense; leave empty if not specified or hard to tell.")