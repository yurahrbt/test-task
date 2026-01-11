from typing import Optional, List
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, update, delete

from app.models.address import Address
from app.schemas.address import ParsedAddress


async def create_address(
    db: AsyncSession,
    address_data: ParsedAddress,
    original_text: Optional[str] = None,
    recognition_score: Optional[float] = None,
) -> Address:

    address = Address(
        name=address_data.name,
        address_line1=address_data.address_line1,
        address_line2=address_data.address_line2,
        city_locality=address_data.city_locality,
        state_province=address_data.state_province,
        postal_code=address_data.postal_code,
        country_code=address_data.country_code,
        address_residential_indicator=address_data.address_residential_indicator,
        original_text=original_text,
        recognition_score=recognition_score,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(address)
    await db.flush()
    await db.refresh(address)
    return address


async def get_addresses_by_postal_code(
    db: AsyncSession,
    postal_code: str,
    skip: int = 0,
    limit: int = 100,
) -> List[Address]:

    query = select(Address).where(
        Address.postal_code == postal_code
    ).order_by(desc(Address.created_at)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_address_by_id(
    db: AsyncSession,
    address_id: int,
) -> Optional[Address]:

    query = select(Address).where(Address.id == address_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def update_address(
    db: AsyncSession,
    address_id: int,
    address_data: ParsedAddress,
) -> Optional[Address]:

    update_stmt = (
        update(Address)
        .where(Address.id == address_id)
        .values(
            name=address_data.name,
            address_line1=address_data.address_line1,
            address_line2=address_data.address_line2,
            city_locality=address_data.city_locality,
            state_province=address_data.state_province,
            postal_code=address_data.postal_code,
            country_code=address_data.country_code,
            address_residential_indicator=address_data.address_residential_indicator,
            updated_at=datetime.utcnow(),
        )
    )

    await db.execute(update_stmt)

    return await get_address_by_id(db, address_id)


async def delete_address(
    db: AsyncSession,
    address_id: int,
) -> bool:

    delete_stmt = delete(Address).where(Address.id == address_id)
    result = await db.execute(delete_stmt)
    return result.rowcount > 0

