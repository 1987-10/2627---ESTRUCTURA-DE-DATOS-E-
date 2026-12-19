"""Estructuras de datos de la Unidad I: Registros, Vectores y Matrices.

En este módulo se implementan explícitamente las estructuras requeridas por la guía:
1. Registro (`ContactoRegistro`): estructura heterogénea que agrupa los tipos primitivos.
2. Vector (`VectorContactos`): arreglo unidimensional de capacidad fija gestionado por índice.
3. Matriz (`MatrizResumen`): arreglo bidimensional (3 categorías x 2 condiciones de favorito).

No se utilizan diccionarios (`dict`) ni conjuntos (`set`) para almacenar ni indexar contactos.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from app.exceptions import CapacidadLlenaError, ValidacionError

if TYPE_CHECKING:
    from app.models import Contacto

# Vectores constantes paralelos para mapear categorías sin recurrir a diccionarios
CATEGORIAS_VALIDAS: tuple[str, ...] = ("familia", "trabajo", "otro")
CODIGOS_CATEGORIA: tuple[str, ...] = ("F", "T", "O")
ETIQUETAS_FAVORITO: tuple[str, ...] = ("Favorito", "No favorito")


def obtener_indice_categoria(categoria: str) -> int:
    """Busca secuencialmente el índice (0..2) de una categoría en el vector constante."""
    categoria_normalizada: str = str(categoria).strip().lower()
    for indice in range(len(CATEGORIAS_VALIDAS)):
        if CATEGORIAS_VALIDAS[indice] == categoria_normalizada:
            return indice
    raise ValidacionError(
        f"Categoría inválida: '{categoria}'. Valores permitidos: familia, trabajo u otro."
    )


def obtener_codigo_categoria(categoria: str) -> str:
    """Devuelve el carácter identificador ('F', 'T' u 'O') asociado a la categoría."""
    indice: int = obtener_indice_categoria(categoria)
    return CODIGOS_CATEGORIA[indice]


@dataclass(frozen=True)
class ContactoRegistro:
    """Registro (estructura) inmutable que agrupa todos los campos de un contacto.

    Tipos primitivos representados:
    - Entero (`int`): `id_contacto`, `edad`
    - Real (`float`): `minutos_llamada_promedio`
    - Carácter (`str` de longitud 1): `codigo_categoria` ('F', 'T', 'O')
    - Texto (`str`): `nombres`, `numero_telefonico`, `correo`, `categoria`
    - Lógico (`bool`): `favorito`
    """

    id_contacto: int
    nombres: str
    numero_telefonico: str
    correo: str
    categoria: str
    codigo_categoria: str
    edad: int
    minutos_llamada_promedio: float
    favorito: bool


class VectorContactos:
    """Estructura de datos tipo Vector (arreglo unidimensional de capacidad fija).

    Encapsula un arreglo contiguo predimensionado con tamaño lógico controlado
    manualmente por índice, sin usar colecciones asociativas ni redimensionamiento oculto.
    """

    def __init__(self, capacidad: int = 100) -> None:
        if capacidad <= 0:
            raise ValidacionError("La capacidad del vector debe ser un entero positivo.")
        self._capacidad: int = int(capacidad)
        self._tamano: int = 0
        self._datos: list[Contacto | None] = [None] * self._capacidad

    @property
    def capacidad(self) -> int:
        return self._capacidad

    @property
    def tamano(self) -> int:
        return self._tamano

    def esta_vacio(self) -> bool:
        return self._tamano == 0

    def esta_lleno(self) -> bool:
        return self._tamano >= self._capacidad

    def insertar(self, contacto: Contacto) -> int:
        """Inserta un contacto al final del vector y retorna su posición (índice)."""
        if self.esta_lleno():
            raise CapacidadLlenaError(self._capacidad)
        indice: int = self._tamano
        self._datos[indice] = contacto
        self._tamano += 1
        return indice

    def obtener_en(self, indice: int) -> Contacto:
        """Retorna el elemento almacenado en el índice indicado."""
        if indice < 0 or indice >= self._tamano:
            raise IndexError(f"Índice fuera de rango en el vector: {indice}.")
        elemento = self._datos[indice]
        assert elemento is not None
        return elemento

    def eliminar_en(self, indice: int) -> Contacto:
        """Elimina el contacto en `indice` desplazando los elementos posteriores a la izquierda."""
        if indice < 0 or indice >= self._tamano:
            raise IndexError(f"Índice fuera de rango en el vector: {indice}.")
        eliminado = self._datos[indice]
        assert eliminado is not None
        for pos in range(indice, self._tamano - 1):
            self._datos[pos] = self._datos[pos + 1]
        self._datos[self._tamano - 1] = None
        self._tamano -= 1
        return eliminado

    def obtener_registros(self) -> list[ContactoRegistro]:
        """Recorre secuencialmente el vector y devuelve un vector de registros."""
        registros: list[ContactoRegistro] = [None] * self._tamano  # type: ignore[list-item]
        for idx in range(self._tamano):
            elemento = self._datos[idx]
            assert elemento is not None
            registros[idx] = elemento.a_registro()
        return registros


class MatrizResumen:
    """Estructura de datos tipo Matriz bidimensional (3 filas x 2 columnas).

    Filas (categorías):
      - Fila 0: familia
      - Fila 1: trabajo
      - Fila 2: otro

    Columnas (condición de favorito):
      - Columna 0: Favorito (True)
      - Columna 1: No favorito (False)
    """

    def __init__(self) -> None:
        self._filas: int = len(CATEGORIAS_VALIDAS)
        self._columnas: int = len(ETIQUETAS_FAVORITO)
        self._conteos: list[list[int]] = [
            [0 for _ in range(self._columnas)] for _ in range(self._filas)
        ]
        self._porcentajes: list[list[float]] = [
            [0.0 for _ in range(self._columnas)] for _ in range(self._filas)
        ]
        self._totales_fila: list[int] = [0 for _ in range(self._filas)]
        self._totales_columna: list[int] = [0 for _ in range(self._columnas)]
        self._total_general: int = 0

    @property
    def filas(self) -> int:
        return self._filas

    @property
    def columnas(self) -> int:
        return self._columnas

    @property
    def total_general(self) -> int:
        return self._total_general

    def reiniciar(self) -> None:
        """Restablece todas las celdas de conteo, porcentajes y totales a cero."""
        for f in range(self._filas):
            self._totales_fila[f] = 0
            for c in range(self._columnas):
                self._conteos[f][c] = 0
                self._porcentajes[f][c] = 0.0
        for c in range(self._columnas):
            self._totales_columna[c] = 0
        self._total_general = 0

    def registrar_contacto(self, categoria: str, favorito: bool) -> None:
        """Incrementa la celda correspondiente (fila=categoría, columna=favorito)."""
        fila: int = obtener_indice_categoria(categoria)
        columna: int = 0 if bool(favorito) else 1
        self._conteos[fila][columna] += 1
        self._totales_fila[fila] += 1
        self._totales_columna[columna] += 1
        self._total_general += 1

    def calcular_porcentajes(self) -> None:
        """Calcula la matriz de porcentajes (`float`) respecto al total general."""
        for f in range(self._filas):
            for c in range(self._columnas):
                if self._total_general == 0:
                    self._porcentajes[f][c] = 0.0
                else:
                    # Conversión explícita a float para el cálculo porcentual
                    valor: float = (float(self._conteos[f][c]) / float(self._total_general)) * 100.0
                    self._porcentajes[f][c] = round(valor, 2)

    def obtener_conteo(self, fila: int, columna: int) -> int:
        return self._conteos[fila][columna]

    def obtener_porcentaje(self, fila: int, columna: int) -> float:
        return self._porcentajes[fila][columna]

    def obtener_total_fila(self, fila: int) -> int:
        return self._totales_fila[fila]

    def obtener_total_columna(self, columna: int) -> int:
        return self._totales_columna[columna]

    def obtener_matriz_conteos_copia(self) -> list[list[int]]:
        """Devuelve una copia segura de la matriz bidimensional de conteos."""
        return [[self._conteos[f][c] for c in range(self._columnas)] for f in range(self._filas)]

    def obtener_matriz_porcentajes_copia(self) -> list[list[float]]:
        """Devuelve una copia segura de la matriz bidimensional de porcentajes."""
        return [
            [self._porcentajes[f][c] for c in range(self._columnas)] for f in range(self._filas)
        ]

    def a_tabla_reporte(self) -> list[dict[str, Any]]:
        """Construye la vista tabular serializable por filas para la API REST."""
        self.calcular_porcentajes()
        filas_reporte: list[dict[str, Any]] = []
        for f in range(self._filas):
            filas_reporte.append(
                {
                    "categoria": CATEGORIAS_VALIDAS[f],
                    "codigo_categoria": CODIGOS_CATEGORIA[f],
                    "favoritos": self._conteos[f][0],
                    "no_favoritos": self._conteos[f][1],
                    "total_categoria": self._totales_fila[f],
                    "porcentaje_favoritos": self._porcentajes[f][0],
                    "porcentaje_no_favoritos": self._porcentajes[f][1],
                }
            )
        return filas_reporte
