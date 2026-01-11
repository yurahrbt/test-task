from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import AddressRecognitionRequest, AddressRecognitionResponse, ParsedAddress
from app.core.utils import shipengine_client
from app.crud.address import create_address, get_addresses_by_postal_code, get_address_by_id, update_address, delete_address
from app.models.address import Address


class AddressService:
    
    @staticmethod
    async def recognize_and_save(
        db: AsyncSession,
        request: AddressRecognitionRequest,
    ) -> AddressRecognitionResponse:

        result = await shipengine_client.recognize_address(request)
        
        try:
            address = await create_address(
                db=db,
                address_data=result.address,
                original_text=request.text,
                recognition_score=result.score,
            )
            await db.commit()
        except Exception:
            await db.rollback()
            raise
        
        return result
    
    @staticmethod
    async def get_by_postal_code(
        db: AsyncSession,
        postal_code: str,
        skip: int = 0,
        limit: int = 100,
    ) -> list[ParsedAddress]:

        addresses = await get_addresses_by_postal_code(
            db=db,
            postal_code=postal_code,
            skip=skip,
            limit=limit,
        )
        
        return [AddressService._map_to_parsed_address(addr) for addr in addresses]
    
    @staticmethod
    async def get_by_id(
        db: AsyncSession,
        address_id: int,
    ) -> Optional[ParsedAddress]:

        address = await get_address_by_id(db=db, address_id=address_id)
        return AddressService._map_to_parsed_address(address) if address else None

    @staticmethod
    async def update(
        db: AsyncSession,
        address_id: int,
        address_data: ParsedAddress,
    ) -> Optional[ParsedAddress]:

        try:
            address = await update_address(
                db=db,
                address_id=address_id,
                address_data=address_data,
            )
            await db.commit()
            return AddressService._map_to_parsed_address(address) if address else None
        except Exception:
            await db.rollback()
            raise

    @staticmethod
    async def delete(
        db: AsyncSession,
        address_id: int,
    ) -> bool:

        try:
            result = await delete_address(db=db, address_id=address_id)
            await db.commit()
            return result
        except Exception:
            await db.rollback()
            raise

    @staticmethod
    def _map_to_parsed_address(address: Address) -> ParsedAddress:
        return ParsedAddress(
            name=address.name,
            address_line1=address.address_line1,
            address_line2=address.address_line2,
            city_locality=address.city_locality,
            state_province=address.state_province,
            postal_code=address.postal_code,
            country_code=address.country_code,
            address_residential_indicator=address.address_residential_indicator,
        )

