import httpx
from typing import Optional
from fastapi import status
from app.core.config import settings
from app.core.logger import logger
from app.schemas import AddressRecognitionRequest, AddressRecognitionResponse
from app.core.exceptions import (
    ShipEngineAPIException,
    ShipEngineBadRequestException,
    ShipEngineServerException,
    ShipEngineConnectionException,
    ShipEngineUnauthorizedException,
    ShipEngineRateLimitException,
)
from app.core.utils import create_shipengine_retry_decorator, handle_retry_error
from tenacity import RetryError


class ShipEngineClient:
    """Client for interacting with ShipEngine API"""
    
    def __init__(self):
        self.base_url = settings.shipengine_base_url
        self.api_key = settings.shipengine_api_key
        self.headers = {
            "API-Key": self.api_key,
            "Content-Type": "application/json"
        }
    
    def _handle_error_response(self, response: httpx.Response) -> None:
        if response.content:
            try:
                error_data = response.json()
            except Exception:
                error_data = {"message": response.text}
        else:
            error_data = None
        
        if response.status_code == status.HTTP_400_BAD_REQUEST:
            raise ShipEngineBadRequestException(
                detail=error_data,
                shipengine_error=error_data
            )
        elif response.status_code == status.HTTP_401_UNAUTHORIZED:
            raise ShipEngineUnauthorizedException(detail=error_data)
        elif response.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
            retry_after = response.headers.get("Retry-After")
            raise ShipEngineRateLimitException(
                detail=error_data,
                retry_after=int(retry_after) if retry_after else None
            )
        elif response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR:
            raise ShipEngineServerException(detail=error_data)
        else:
            raise ShipEngineAPIException(
                status_code=response.status_code,
                detail=error_data or {"message": f"ShipEngine API error: {response.text}"}
            )
    
    async def _make_request_with_retry(
        self,
        url: str,
        payload: dict
    ) -> AddressRecognitionResponse:
        logger.debug(f"Making request to ShipEngine API: {url}")
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    url,
                    json=payload,
                    headers=self.headers
                )
                
                if response.status_code == status.HTTP_200_OK:
                    logger.info("Successfully parsed address from ShipEngine API")
                    return AddressRecognitionResponse(**response.json())
                
                logger.warning(f"ShipEngine API returned error: {response.status_code}")
                self._handle_error_response(response)
                
        except httpx.RequestError as e:
            logger.error(f"Connection error to ShipEngine API: {str(e)}")
            raise ShipEngineConnectionException(str(e))
        
        except Exception as e:
            logger.error(f"Unexpected error in ShipEngine client: {str(e)}", exc_info=True)
            raise ShipEngineAPIException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "message": "Internal server error",
                    "error": str(e)
                }
            )
    
    async def recognize_address(
        self,
        request: AddressRecognitionRequest
    ) -> AddressRecognitionResponse:
        logger.info(f"Recognizing address from text (length: {len(request.text)} chars)")
       
        url = f"{self.base_url}/v1/addresses/recognize"
        payload = {"text": request.text}
        
        if request.address:
            address_dict = request.address.model_dump(exclude_none=True)
            if address_dict:
                payload["address"] = address_dict
        
        try:
            retry_decorator = create_shipengine_retry_decorator()
            result = await retry_decorator(self._make_request_with_retry)(url, payload)
            logger.info(f"Address recognition successful (score: {result.score})")
            return result
        except RetryError as e:
            logger.error("All retry attempts exhausted for address recognition")
            handle_retry_error(e, ShipEngineConnectionException(
                "All retry attempts exhausted. Please try again later"
            ))


shipengine_client = ShipEngineClient()

