from pydantic import BaseModel, Field
from typing import List, Optional

class CodingRule(BaseModel):
    scope: str = Field(description="The architectural layer like Controller, Service, or Repository")
    rule_action: str = Field(description="The specific task or coding pattern described")
    rule_status: str = Field(description="Is it Mandatory, Forbidden, or Recommended?")
    code_example: Optional[str] = Field(description="A code snippet if provided in the text")
    justification: str = Field(description="The reason or security justification for this rule")

class ExtractionResult(BaseModel):
    extracted_rules: List[CodingRule]