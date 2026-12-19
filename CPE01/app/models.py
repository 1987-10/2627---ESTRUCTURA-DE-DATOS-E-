"""Modelos POO con encapsulamiento y esquemas de entrada/salida para FastAPI."""

from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel, Field

from app.exceptions import ValidacionError
from app.structures import (
    CATEGORIAS_VALIDAS,
    ContactoRegistro,
    obtener_codigo_categoria,
    obtener_indice_categoria,
)

_PATRON_CORREO = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
_PATRON_NOMBRE = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\s.'-]{2,80}$")


def convertir_a_entero(valor: Any, nombre_campo: str) -> int:
    """Convierte explícitamente una entrada a `int`, controlando errores de formato."""
    if isinstance(valor, bool):
        raise ValidacionError(f"El campo '{nombre_campo}' debe ser un número entero, no lógico.")
    try:
        if isinstance(valor, str):
            texto = valor.strip()
            if not texto:
                raise ValueError("cadena vacía")
            return int(texto)
        if isinstance(valor, float):
            if not valor.is_integer():
                raise ValueError("número decimal no entero")
            return int(valor)
        return int(valor)
    except (ValueError, TypeError) as exc:
        raise ValidacionError(
            f"El campo '{nombre_campo}' no pudo convertirse a entero (`int`): '{valor}'."
        ) from exc


def convertir_a_real(valor: Any, nombre_campo: str) -> float:
    """Convierte explícitamente una entrada a `float`, controlando errores de formato."""
    if isinstance(valor, bool):
        raise ValidacionError(f"El campo '{nombre_campo}' debe ser un número real, no lógico.")
    try:
        if isinstance(valor, str):
            texto = valor.strip().replace(",", ".")
            if not texto:
                raise ValueError("cadena vacía")
            return float(texto)
        return float(valor)
    except (ValueError, TypeError) as exc:
        raise ValidacionError(
            f"El campo '{nombre_campo}' no pudo convertirse a real (`float`): '{valor}'."
        ) from exc


def convertir_a_booleano(valor: Any, nombre_campo: str) -> bool:
    """Convierte explícitamente distintos formatos de entrada a `bool`."""
    if isinstance(valor, bool):
        return valor
    if isinstance(valor, int) and valor in (0, 1):
        return bool(valor)
    if isinstance(valor, str):
        texto = valor.strip().lower()
        if texto in ("true", "1", "si", "sí", "s", "yes", "y"):
            return True
        if texto in ("false", "0", "no", "n"):
            return False
    raise ValidacionError(
        f"El campo '{nombre_campo}' debe ser un valor lógico (`true`/`false` o `si`/`no`): '{valor}'."
    )


class Contacto:
    """Clase POO que representa un contacto telefónico con atributos privados encapsulados."""

    def __init__(
        self,
        id_contacto: int,
        nombres: str,
        numero_telefonico: str,
        correo: str,
        categoria: str,
        edad: int | str,
        favorito: bool | str | int = False,
        minutos_llamada_promedio: float | int | str = 0.0,
    ) -> None:
        self.__id_contacto: int = convertir_a_entero(id_contacto, "id_contacto")
        self.__nombres: str = ""
        self.__numero_telefonico: str = ""
        self.__correo: str = ""
        self.__categoria: str = ""
        self.__codigo_categoria: str = "O"
        self.__edad: int = 0
        self.__minutos_llamada_promedio: float = 0.0
        self.__favorito: bool = False

        # Asignación mediante setters encapsulados para validar cada atributo
        self.nombres = nombres
        self.numero_telefonico = numero_telefonico
        self.correo = correo
        self.categoria = categoria
        self.edad = edad  # type: ignore[assignment]
        self.minutos_llamada_promedio = minutos_llamada_promedio  # type: ignore[assignment]
        self.favorito = favorito  # type: ignore[assignment]

    @property
    def id_contacto(self) -> int:
        return self.__id_contacto

    @property
    def nombres(self) -> str:
        return self.__nombres

    @nombres.setter
    def nombres(self, valor: str) -> None:
        texto = str(valor).strip()
        if not _PATRON_NOMBRE.match(texto):
            raise ValidacionError(
                "El nombre debe tener entre 2 y 80 caracteres y contener solo letras y espacios válidos."
            )
        self.__nombres = " ".join(texto.split())

    @property
    def numero_telefonico(self) -> str:
        return self.__numero_telefonico

    @numero_telefonico.setter
    def numero_telefonico(self, valor: str) -> None:
        limpio = str(valor).strip().replace(" ", "").replace("-", "")
        if not limpio.isdigit() or not (7 <= len(limpio) <= 15):
            raise ValidacionError(
                "El número telefónico debe contener únicamente entre 7 y 15 dígitos numéricos."
            )
        self.__numero_telefonico = limpio

    @property
    def correo(self) -> str:
        return self.__correo

    @correo.setter
    def correo(self, valor: str) -> None:
        texto = str(valor).strip().lower()
        if not _PATRON_CORREO.match(texto):
            raise ValidacionError(f"El correo electrónico '{valor}' no tiene un formato válido.")
        self.__correo = texto

    @property
    def categoria(self) -> str:
        return self.__categoria

    @categoria.setter
    def categoria(self, valor: str) -> None:
        indice = obtener_indice_categoria(valor)
        self.__categoria = CATEGORIAS_VALIDAS[indice]
        self.__codigo_categoria = obtener_codigo_categoria(self.__categoria)

    @property
    def codigo_categoria(self) -> str:
        """Tipo carácter (cadena de longitud 1: 'F', 'T', 'O')."""
        return self.__codigo_categoria

    @property
    def edad(self) -> int:
        return self.__edad

    @edad.setter
    def edad(self, valor: int | str) -> None:
        edad_entera = convertir_a_entero(valor, "edad")
        if edad_entera < 1 or edad_entera > 120:
            raise ValidacionError("La edad debe estar comprendida entre 1 y 120 años.")
        self.__edad = edad_entera

    @property
    def minutos_llamada_promedio(self) -> float:
        return self.__minutos_llamada_promedio

    @minutos_llamada_promedio.setter
    def minutos_llamada_promedio(self, valor: float | int | str) -> None:
        minutos = convertir_a_real(valor, "minutos_llamada_promedio")
        if minutos < 0.0 or minutos > 1440.0:
            raise ValidacionError(
                "Los minutos promedio de llamada deben estar entre 0.0 y 1440.0."
            )
        self.__minutos_llamada_promedio = round(minutos, 2)

    @property
    def favorito(self) -> bool:
        return self.__favorito

    @favorito.setter
    def favorito(self, valor: bool | str | int) -> None:
        self.__favorito = convertir_a_booleano(valor, "favorito")

    def a_registro(self) -> ContactoRegistro:
        """Convierte la entidad POO en un `ContactoRegistro` (estructura inmutable)."""
        return ContactoRegistro(
            id_contacto=self.__id_contacto,
            nombres=self.__nombres,
            numero_telefonico=self.__numero_telefonico,
            correo=self.__correo,
            categoria=self.__categoria,
            codigo_categoria=self.__codigo_categoria,
            edad=self.__edad,
            minutos_llamada_promedio=self.__minutos_llamada_promedio,
            favorito=self.__favorito,
        )

    def resumen_texto(self) -> str:
        """Ejemplo explícito de conversión de int/float/bool a texto (`str`)."""
        estado_fav = "Favorito" if self.__favorito else "Estándar"
        return (
            f"[{self.__codigo_categoria}] {self.__nombres} | Tel: {self.__numero_telefonico} | "
            f"Edad: {str(self.__edad)} años | Promedio llamada: {str(self.__minutos_llamada_promedio)} min | "
            f"{estado_fav}"
        )


# --- Esquemas Pydantic para FastAPI ---


class ContactoCrear(BaseModel):
    """Esquema de entrada para registrar un nuevo contacto."""

    nombres: str = Field(..., examples=["María Elena Torres"])
    numero_telefonico: str = Field(..., examples=["0991234567"])
    correo: str = Field(..., examples=["maria.torres@uea.edu.ec"])
    categoria: str = Field(..., examples=["familia"])
    edad: int | str = Field(..., examples=[24])
    minutos_llamada_promedio: float | int | str = Field(default=0.0, examples=[12.5])
    favorito: bool | str | int = Field(default=False, examples=[True])


class ContactoRespuesta(BaseModel):
    """Esquema de salida con los datos tipados del contacto."""

    id_contacto: int
    nombres: str
    numero_telefonico: str
    correo: str
    categoria: str
    codigo_categoria: str
    edad: int
    minutos_llamada_promedio: float
    favorito: bool
    resumen_texto: str


class ListaContactosRespuesta(BaseModel):
    """Esquema de respuesta para listados y consultas sobre el vector."""

    total: int
    capacidad_vector: int
    contactos: list[ContactoRespuesta]


class FilaReporteRespuesta(BaseModel):
    """Fila de la matriz de resumen (categoría vs condición de favorito)."""

    categoria: str
    codigo_categoria: str
    favoritos: int
    no_favoritos: int
    total_categoria: int
    porcentaje_favoritos: float
    porcentaje_no_favoritos: float


class ReporteResumenRespuesta(BaseModel):
    """Reporte completo generado desde la MatrizResumen (3x2) y el VectorContactos."""

    total_contactos: int
    capacidad_vector: int
    total_favoritos: int
    total_no_favoritos: int
    edad_promedio: float
    minutos_llamada_general_promedio: float
    matriz_conteos: list[list[int]]
    matriz_porcentajes: list[list[float]]
    filas: list[FilaReporteRespuesta]


class MensajeSalirRespuesta(BaseModel):
    """Respuesta al ejecutar la opción Salir del menú."""

    mensaje: str
    total_contactos_en_sesion: int
    estado: str
