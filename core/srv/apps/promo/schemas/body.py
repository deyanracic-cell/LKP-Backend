from pydantic import BaseModel, Field


class PromoProposalApproval(BaseModel):
    feature: str = Field(description="Признак", alias="feature")


class PromoProposalCreate(BaseModel):
    feature: str = Field(description="Признак", alias="feature")


class PromoProposalChange(BaseModel):
    feature: str = Field(description="Признак", alias="feature")
