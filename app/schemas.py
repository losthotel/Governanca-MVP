from pydantic import BaseModel, Field, model_validator

class RiskIn(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    probability: int = Field(ge=1, le=5)
    impact: int = Field(ge=1, le=5)
    response: str = Field(min_length=3)
    owner: str = Field(min_length=2)
    status: str = "Aberto"
    trigger: str = Field(min_length=2)

class Criterion(BaseModel):
    name: str
    weight: float = Field(gt=0, le=100)

class SupplierInput(BaseModel):
    name: str
    scores: dict[str, float]

class ScorecardInput(BaseModel):
    criteria: list[Criterion]
    suppliers: list[SupplierInput]
    @model_validator(mode="after")
    def validate_weights(self):
        if abs(sum(c.weight for c in self.criteria) - 100) > 0.001:
            raise ValueError("Os pesos devem totalizar 100")
        names = {c.name for c in self.criteria}
        for s in self.suppliers:
            if set(s.scores) != names:
                raise ValueError(f"Fornecedor {s.name} deve possuir notas para todos os criterios")
            if any(v < 0 or v > 10 for v in s.scores.values()):
                raise ValueError("As notas devem estar entre 0 e 10")
        return self

class Scenario(BaseModel):
    name: str
    transition_cost: float = Field(ge=0)
    annual_service_cost: float = Field(ge=0)
    annual_tool_cost: float = Field(ge=0)
    annual_ticket_volume: int = Field(gt=0)
    risk_score: float = Field(ge=0, le=25)

class ScenarioComparisonInput(BaseModel):
    scenarios: list[Scenario] = Field(min_length=2)
    baseline_annual_cost: float = Field(gt=0)

class EvidenceIn(BaseModel):
    type: str
    reference: str
    description: str
    value: str | None = None

class RecommendationIn(BaseModel):
    scenario_name: str
    summary: str = Field(min_length=20)
    status: str = "PUBLISHED"
    evidences: list[EvidenceIn] = Field(min_length=1)
