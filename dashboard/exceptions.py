"""Typed application errors.

Every error raised by the domain or I/O layers derives from
:class:`DashboardError`, so the UI can render one friendly message and
keep the technical detail in the log instead of a raw traceback.
"""
from __future__ import annotations


class DashboardError(Exception):
    """Base class for all recoverable application errors."""


class FileLoadError(DashboardError):
    """The uploaded file could not be read."""


class UnsupportedFormatError(FileLoadError):
    """The uploaded file extension is not supported."""


class SchemaError(DashboardError):
    """A required column or sheet is missing."""


class BomFormatError(DashboardError):
    """The BOM reference sheet does not follow the expected layout."""


class EmptyDatasetError(DashboardError):
    """No usable rows were found after cleaning."""


class EmptySelectionError(DashboardError):
    """The active filter produced an empty dataset."""
