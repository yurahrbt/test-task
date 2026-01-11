from typing import Optional, Any
from pydantic import BaseModel, Field


class AddressInput(BaseModel):
    """Optional address fields that may already be known"""
    name: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city_locality: Optional[str] = None
    state_province: Optional[str] = None
    postal_code: Optional[str] = None
    country_code: Optional[str] = Field(None, max_length=2, description="ISO country code (2 characters)")


class AddressRecognitionRequest(BaseModel):
    """Request schema for address recognition"""
    text: str = Field(..., min_length=5, description="The unstructured text that contains address-related entities")
    address: Optional[AddressInput] = Field(
        None,
        description="Optional already-known address values"
    )


class ParsedAddress(BaseModel):
    """Parsed address response"""
    name: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city_locality: Optional[str] = None
    state_province: Optional[str] = None
    postal_code: Optional[str] = None
    country_code: Optional[str] = Field(None, max_length=2, description="ISO country code (2 characters)")
    address_residential_indicator: Optional[str] = None


class Entity(BaseModel):
    """Recognized entity from the text"""
    text: str
    type: str
    start_index: int
    end_index: int
    result: Optional[Any]


class AddressRecognitionResponse(BaseModel):
    """Response schema for address recognition"""
    score: float = Field(..., description="Confidence score for the parsed address")
    address: ParsedAddress
    entities: list[Entity]

