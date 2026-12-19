"""Servicio principal de la Agenda Telefónica (POO + Vector + Matriz)."""

from __future__ import annotations

from app.exceptions import ContactoNoEncontradoError, DuplicadoError, ValidacionError
from app.models import (
    Contacto,
    ContactoCrear,
    ContactoRespuesta,
    FilaReporteRespuesta,
    ListaContactosRespuesta,
    MensajeSalirRespuesta,
    ReporteResumenRespuesta,
    convertir_a_booleano,
    convertir_a_entero,
)
from app.structures import (
    ContactoRegistro,
    MatrizResumen,
    VectorContactos,
    obtener_indice_categoria,
)

CRITERIOS_BUSQUEDA_VALIDOS: tuple[str, ...] = (
    "nombres",
    "telefono",
    "categoria",
    "favorito",
    "edad",
)


class AgendaTelefonica:
    """Clase gestora que coordina el VectorContactos y la MatrizResumen."""

    def __init__(self, capacidad_maxima: int = 100) -> None:
        self._vector: VectorContactos = VectorContactos(capacidad=capacidad_maxima)
        self._matriz: MatrizResumen = MatrizResumen()
        self._siguiente_id: int = 1

    @property
    def capacidad(self) -> int:
        return self._vector.capacidad

    @property
    def total_contactos(self) -> int:
        return self._vector.tamano

    def _existe_telefono(self, numero_telefonico: str) -> bool:
        """Verifica secuencialmente en el vector si el número ya está registrado."""
        for i in range(self._vector.tamano):
            if self._vector.obtener_en(i).numero_telefonico == numero_telefonico:
                return True
        return False

    def _reconstruir_matriz(self) -> None:
        """Recalcula la MatrizResumen recorriendo secuencialmente el VectorContactos."""
        self._matriz.reiniciar()
        for i in range(self._vector.tamano):
            contacto = self._vector.obtener_en(i)
            self._matriz.registrar_contacto(contacto.categoria, contacto.favorito)
        self._matriz.calcular_porcentajes()

    @staticmethod
    def _a_respuesta(contacto: Contacto) -> ContactoRespuesta:
        reg: ContactoRegistro = contacto.a_registro()
        return ContactoRespuesta(
            id_contacto=reg.id_contacto,
            nombres=reg.nombres,
            numero_telefonico=reg.numero_telefonico,
            correo=reg.correo,
            categoria=reg.categoria,
            codigo_categoria=reg.codigo_categoria,
            edad=reg.edad,
            minutos_llamada_promedio=reg.minutos_llamada_promedio,
            favorito=reg.favorito,
            resumen_texto=contacto.resumen_texto(),
        )

    def registrar_contacto(self, datos: ContactoCrear) -> ContactoRespuesta:
        """Opción 1 del menú: Registrar un nuevo contacto validando tipos y duplicados."""
        nuevo = Contacto(
            id_contacto=self._siguiente_id,
            nombres=datos.nombres,
            numero_telefonico=datos.numero_telefonico,
            correo=datos.correo,
            categoria=datos.categoria,
            edad=datos.edad,
            favorito=datos.favorito,
            minutos_llamada_promedio=datos.minutos_llamada_promedio,
        )

        if self._existe_telefono(nuevo.numero_telefonico):
            raise DuplicadoError(nuevo.numero_telefonico)

        self._vector.insertar(nuevo)
        self._siguiente_id += 1
        self._reconstruir_matriz()
        return self._a_respuesta(nuevo)

    def visualizar_contactos(self) -> ListaContactosRespuesta:
        """Opción 2 del menú: Visualizar todos los contactos almacenados en el vector."""
        resultado: list[ContactoRespuesta] = []
        for i in range(self._vector.tamano):
            resultado.append(self._a_respuesta(self._vector.obtener_en(i)))
        return ListaContactosRespuesta(
            total=self._vector.tamano,
            capacidad_vector=self._vector.capacidad,
            contactos=resultado,
        )

    def consultar_por_criterio(self, criterio: str, valor: str) -> ListaContactosRespuesta:
        """Opción 3 del menú: Consultar contactos por un criterio específico."""
        criterio_norm = str(criterio).strip().lower()
        criterio_valido = False
        for c in CRITERIOS_BUSQUEDA_VALIDOS:
            if c == criterio_norm:
                criterio_valido = True
                break
        if not criterio_valido:
            raise ValidacionError(
                f"Criterio de búsqueda inválido: '{criterio}'. "
                f"Use uno de: {', '.join(CRITERIOS_BUSQUEDA_VALIDOS)}."
            )

        valor_limpio = str(valor).strip()
        if not valor_limpio:
            raise ValidacionError("Debe ingresar un valor para realizar la consulta.")

        coincidencias: list[ContactoRespuesta] = []

        if criterio_norm == "nombres":
            patron = valor_limpio.lower()
            for i in range(self._vector.tamano):
                contacto = self._vector.obtener_en(i)
                if patron in contacto.nombres.lower():
                    coincidencias.append(self._a_respuesta(contacto))

        elif criterio_norm == "telefono":
            telefono_buscado = valor_limpio.replace(" ", "").replace("-", "")
            for i in range(self._vector.tamano):
                contacto = self._vector.obtener_en(i)
                if telefono_buscado in contacto.numero_telefonico:
                    coincidencias.append(self._a_respuesta(contacto))

        elif criterio_norm == "categoria":
            obtener_indice_categoria(valor_limpio)
            cat_norm = valor_limpio.lower()
            for i in range(self._vector.tamano):
                contacto = self._vector.obtener_en(i)
                if contacto.categoria == cat_norm:
                    coincidencias.append(self._a_respuesta(contacto))

        elif criterio_norm == "favorito":
            fav_buscado = convertir_a_booleano(valor_limpio, "favorito")
            for i in range(self._vector.tamano):
                contacto = self._vector.obtener_en(i)
                if contacto.favorito == fav_buscado:
                    coincidencias.append(self._a_respuesta(contacto))

        elif criterio_norm == "edad":
            edad_buscada = convertir_a_entero(valor_limpio, "edad")
            for i in range(self._vector.tamano):
                contacto = self._vector.obtener_en(i)
                if contacto.edad == edad_buscada:
                    coincidencias.append(self._a_respuesta(contacto))

        return ListaContactosRespuesta(
            total=len(coincidencias),
            capacidad_vector=self._vector.capacidad,
            contactos=coincidencias,
        )

    def eliminar_contacto(self, id_contacto: int) -> ContactoRespuesta:
        """Elimina un contacto por ID manteniendo el desplazamiento contiguo del vector."""
        for i in range(self._vector.tamano):
            if self._vector.obtener_en(i).id_contacto == id_contacto:
                eliminado = self._vector.eliminar_en(i)
                self._reconstruir_matriz()
                return self._a_respuesta(eliminado)
        raise ContactoNoEncontradoError(
            f"No se encontró ningún contacto con ID {id_contacto}."
        )

    def generar_reporte_resumen(self) -> ReporteResumenRespuesta:
        """Opción 4 del menú: Genera el reporte con la MatrizResumen (categoría x favorito)."""
        self._reconstruir_matriz()
        tabla = self._matriz.a_tabla_reporte()

        suma_edades: int = 0
        suma_minutos: float = 0.0
        for i in range(self._vector.tamano):
            contacto = self._vector.obtener_en(i)
            suma_edades += contacto.edad
            suma_minutos += contacto.minutos_llamada_promedio

        total = self._vector.tamano
        edad_promedio: float = round(float(suma_edades) / float(total), 2) if total > 0 else 0.0
        minutos_promedio: float = (
            round(suma_minutos / float(total), 2) if total > 0 else 0.0
        )

        filas_esquema: list[FilaReporteRespuesta] = [
            FilaReporteRespuesta(**fila) for fila in tabla
        ]

        return ReporteResumenRespuesta(
            total_contactos=self._matriz.total_general,
            capacidad_vector=self._vector.capacidad,
            total_favoritos=self._matriz.obtener_total_columna(0),
            total_no_favoritos=self._matriz.obtener_total_columna(1),
            edad_promedio=edad_promedio,
            minutos_llamada_general_promedio=minutos_promedio,
            matriz_conteos=self._matriz.obtener_matriz_conteos_copia(),
            matriz_porcentajes=self._matriz.obtener_matriz_porcentajes_copia(),
            filas=filas_esquema,
        )

    def cargar_datos_ejemplo(self) -> ListaContactosRespuesta:
        """Carga contactos de muestra para pruebas rápidas y demostración."""
        ejemplos = (
            ContactoCrear(
                nombres="Ana Lucía Paredes",
                numero_telefonico="0991122334",
                correo="ana.paredes@gmail.com",
                categoria="familia",
                edad=29,
                minutos_llamada_promedio=14.5,
                favorito=True,
            ),
            ContactoCrear(
                nombres="Carlos Andrés Vega",
                numero_telefonico="0984455667",
                correo="carlos.vega@uea.edu.ec",
                categoria="trabajo",
                edad=35,
                minutos_llamada_promedio=22.0,
                favorito=True,
            ),
            ContactoCrear(
                nombres="Sofía Mendoza",
                numero_telefonico="0977788990",
                correo="sofia.mendoza@correo.com",
                categoria="trabajo",
                edad=27,
                minutos_llamada_promedio=8.3,
                favorito=False,
            ),
            ContactoCrear(
                nombres="Luis Fernando Ortiz",
                numero_telefonico="0963344551",
                correo="luis.ortiz@gmail.com",
                categoria="otro",
                edad=41,
                minutos_llamada_promedio=5.5,
                favorito=False,
            ),
            ContactoCrear(
                nombres="Elena Sofía Ramírez",
                numero_telefonico="0952211009",
                correo="elena.ramirez@familia.ec",
                categoria="familia",
                edad="52",
                minutos_llamada_promedio="18.75",
                favorito="si",
            ),
        )
        for item in ejemplos:
            if not self._existe_telefono(item.numero_telefonico):
                self.registrar_contacto(item)
        return self.visualizar_contactos()

    def salir_sesion(self) -> MensajeSalirRespuesta:
        """Opción 5 del menú: Registra el cierre ordenado de la sesión de consulta."""
        return MensajeSalirRespuesta(
            mensaje="Sesión de la Agenda Telefónica finalizada correctamente.",
            total_contactos_en_sesion=self._vector.tamano,
            estado="cerrada",
        )
