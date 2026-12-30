from app.core.exceptions.base import ServiceUnavailableError


class ThirdPartyServiceError(ServiceUnavailableError):
    def __init__(self, service_name: str, internal_detail: str | None = None) -> None:
        self.service_name = service_name
        self.internal_detail = internal_detail

        super().__init__(f"The external service '{service_name}' is currently unavailable. Please try again later.")


class EmailDeliveryError(ThirdPartyServiceError):
    def __init__(self, internal_detail: str | None = None) -> None:
        super().__init__(service_name="Email Provider", internal_detail=internal_detail)
