class ReconciliationError(Exception):
    """Base class error: the run cannot continue and the user can fix the cause."""


class ExtractionError(ReconciliationError):
    """An input file cannot be read or is missing required columns."""


class ReferenceDataError(ReconciliationError):
    """A lookup table (clients, product mapping) is invalid, e.g. has duplicate keys."""
