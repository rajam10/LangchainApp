from pydantic import BaseModel
from typing import List

class ResumeAnalysis(BaseModel):
    name: str
    experience: str
    technical_skills: List[str]
    missing_skills: List[str]
    recommendations: List[str]


structured_llm = llm.with_structured_output(
    ResumeAnalysis
)

result = structured_llm.invoke(
    "Analyze this resume: ..."
)