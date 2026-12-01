class LibraryError(Exception):
    """Excepción base del dominio de la librería."""


class InvalidBookDataError(LibraryError):
    """Se lanza cuando los datos de un libro o movimiento son inválidos."""


class BookNotAvailableError(LibraryError):
    """Se lanza cuando un libro no tiene ejemplares disponibles o excede días permitidos."""


class ExternalCatalogTimeoutError(LibraryError):
    """Se lanza cuando el servicio externo de catálogo tarda demasiado."""