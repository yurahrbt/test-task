from typing import List
from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas import AddressRecognitionRequest, AddressRecognitionResponse, ParsedAddress
from app.core.logger import logger
from app.api.dependencies import get_database_session
from app.services.address_service import AddressService

router = APIRouter(prefix="/addresses", tags=["addresses"])


@router.post(
    "/recognize",
    response_model=AddressRecognitionResponse,
    status_code=status.HTTP_200_OK,
    summary="Parse an address from unstructured text"
)
async def recognize_address(
    request: AddressRecognitionRequest,
    db: AsyncSession = Depends(get_database_session),
) -> AddressRecognitionResponse:
    logger.info(f"Received address recognition request for text: {request.text[:50]}...")
    
    try:
        result = await AddressService.recognize_and_save(db, request)
        logger.info(f"Address recognition and save successful (score: {result.score})")
        return result
    except Exception as e:
        logger.error(f"Address recognition request failed: {str(e)}", exc_info=True)
        raise


@router.get(
    "",
    response_model=List[ParsedAddress],
    status_code=status.HTTP_200_OK,
    summary="Get addresses by postal code"
)
async def get_addresses(
    postal_code: str,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_database_session),
) -> List[ParsedAddress]:
    """Get addresses by postal code"""
    return await AddressService.get_by_postal_code(
        db=db,
        postal_code=postal_code,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/{address_id}",
    response_model=ParsedAddress,
    status_code=status.HTTP_200_OK,
    summary="Get address by ID"
)
async def get_address(
    address_id: int,
    db: AsyncSession = Depends(get_database_session),
) -> ParsedAddress:
    logger.info(f"Getting address with ID: {address_id}")

    address = await AddressService.get_by_id(db=db, address_id=address_id)
    if not address:
        logger.warning(f"Address with ID {address_id} not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with ID {address_id} not found"
        )

    logger.info(f"Address with ID {address_id} retrieved successfully")
    return address


@router.put(
    "/{address_id}",
    response_model=ParsedAddress,
    status_code=status.HTTP_200_OK,
    summary="Update address by ID"
)
async def update_address(
    address_id: int,
    address_data: ParsedAddress,
    db: AsyncSession = Depends(get_database_session),
) -> ParsedAddress:
    logger.info(f"Updating address with ID: {address_id}")

    updated_address = await AddressService.update(
        db=db,
        address_id=address_id,
        address_data=address_data
    )

    if not updated_address:
        logger.warning(f"Address with ID {address_id} not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with ID {address_id} not found"
        )

    logger.info(f"Address with ID {address_id} updated successfully")
    return updated_address


@router.delete(
    "/{address_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete address by ID"
)
async def delete_address(
    address_id: int,
    db: AsyncSession = Depends(get_database_session),
):
    """Delete a specific address by its ID"""
    logger.info(f"Deleting address with ID: {address_id}")

    deleted = await AddressService.delete(db=db, address_id=address_id)
    if not deleted:
        logger.warning(f"Address with ID {address_id} not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with ID {address_id} not found"
        )

    logger.info(f"Address with ID {address_id} deleted successfully")

