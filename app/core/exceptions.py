from typing import Optional


class KAMOSException(Exception):
    def __init__(self, message: str, code: Optional[str] = None):
        self.message = message
        self.code = code
        super().__init__(self.message)


class DomainException(KAMOSException):
    pass


class ValidationException(DomainException):
    pass


class EntityNotFoundException(DomainException):
    pass


class UnauthorizedException(DomainException):
    pass


class ForbiddenException(DomainException):
    pass


class ConflictException(DomainException):
    pass


class InfrastructureException(KAMOSException):
    pass


class DatabaseException(InfrastructureException):
    pass


class ExternalServiceException(InfrastructureException):
    pass


class AIServiceException(ExternalServiceException):
    pass
