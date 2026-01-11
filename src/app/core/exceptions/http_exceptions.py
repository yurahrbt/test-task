from fastapi import HTTPException, status
from typing import Any, Optional


class ShipEngineAPIException(HTTPException):
    """Base class for ShipEngine API exceptions"""
    
    def __init__(
        self,
        status_code: int,
        detail: Any = None,
        headers: Optional[dict] = None,
        shipengine_error_code: Optional[str] = None,
        shipengine_message: Optional[str] = None
    ):
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.shipengine_error_code = shipengine_error_code
        self.shipengine_message = shipengine_message


class ShipEngineBadRequestException(ShipEngineAPIException):
    """400 Bad Request - Invalid request to ShipEngine API"""
    
    def __init__(self, detail: Any = None, shipengine_error: Optional[dict] = None):
        error_detail = detail or {"message": "Bad request to ShipEngine API"}
        
        if shipengine_error:
            error_detail.update({
                "shipengine_error": shipengine_error,
                "error_code": shipengine_error.get("error_code"),
                "error_message": shipengine_error.get("message")
            })
        
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_detail,
            shipengine_error_code=shipengine_error.get("error_code") if shipengine_error else None,
            shipengine_message=shipengine_error.get("message") if shipengine_error else None
        )


class ShipEngineServerException(ShipEngineAPIException):
    """500 Internal Server Error - Error on ShipEngine server side"""
    
    def __init__(self, detail: Any = None):
        error_detail = detail or {"message": "An error occurred on ShipEngine side"}
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail
        )


class ShipEngineConnectionException(ShipEngineAPIException):
    """503 Service Unavailable - Connection error to ShipEngine API"""
    
    def __init__(self, error_message: str):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "message": "Failed to connect to ShipEngine API",
                "error": error_message,
                "suggestion": "Please try again later or check your network connection"
            }
        )


class ShipEngineUnauthorizedException(ShipEngineAPIException):
    """401 Unauthorized - Unauthorized access to ShipEngine API"""
    
    def __init__(self, detail: Any = None):
        error_detail = detail or {
            "message": "Unauthorized access to ShipEngine API",
            "suggestion": "Please check your API key in the configuration"
        }
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail
        )


class ShipEngineRateLimitException(ShipEngineAPIException):
    """429 Too Many Requests - Rate limit exceeded for ShipEngine API"""
    
    def __init__(self, detail: Any = None, retry_after: Optional[int] = None):
        error_detail = detail or {
            "message": "Rate limit exceeded for ShipEngine API",
            "suggestion": "Please wait before making another request"
        }
        
        headers = {"Retry-After": str(retry_after)} if retry_after else None
        
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=error_detail,
            headers=headers
        )
