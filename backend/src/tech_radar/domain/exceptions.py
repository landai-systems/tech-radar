class DomainError(Exception):
    """Base class for errors raised by domain logic."""


class InvalidTopicProfileError(DomainError):
    pass
