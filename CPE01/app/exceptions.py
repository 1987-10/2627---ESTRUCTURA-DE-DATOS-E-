"""Excepciones personalizadas para el control de errores de la agenda telefónica."""


class AgendaError(Exception):
    """Excepción base del dominio de la agenda telefónica."""

    def __init__(self, mensaje: str, codigo_http: int = 400) -> None:
        super().__init__(mensaje)
        self._mensaje: str = mensaje
        self._codigo_http: int = codigo_http

    @property
    def mensaje(self) -> str:
        return self._mensaje

    @property
    def codigo_http(self) -> int:
        return self._codigo_http


class ValidacionError(AgendaError):
    """Error lanzado cuando una entrada o conversión de tipo no es válida."""

    def __init__(self, mensaje: str) -> None:
        super().__init__(mensaje, codigo_http=422)


class CapacidadLlenaError(AgendaError):
    """Error lanzado cuando el vector de contactos alcanza su capacidad máxima."""

    def __init__(self, capacidad: int) -> None:
        super().__init__(
            f"El vector de contactos alcanzó su capacidad máxima ({capacidad} registros).",
            codigo_http=409,
        )


class DuplicadoError(AgendaError):
    """Error lanzado cuando se intenta registrar un número telefónico ya existente."""

    def __init__(self, numero_telefonico: str) -> None:
        super().__init__(
            f"Ya existe un contacto registrado con el número telefónico '{numero_telefonico}'.",
            codigo_http=409,
        )


class ContactoNoEncontradoError(AgendaError):
    """Error lanzado cuando no se encuentra un contacto por su identificador o criterio."""

    def __init__(self, detalle: str) -> None:
        super().__init__(detalle, codigo_http=404)
