"""Aplicación FastAPI para la Agenda Telefónica (Guía de Prácticas #01 - UEA)."""

from __future__ import annotations

from pathlib import Path
import sys

_RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
if str(_RAIZ_PROYECTO) not in sys.path:
    sys.path.insert(0, str(_RAIZ_PROYECTO))

from fastapi import FastAPI, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.exceptions import AgendaError
from app.models import (
    ContactoCrear,
    ContactoRespuesta,
    ListaContactosRespuesta,
    MensajeSalirRespuesta,
    ReporteResumenRespuesta,
)
from app.service import AgendaTelefonica

DIRECTORIO_BASE = Path(__file__).resolve().parent
DIRECTORIO_ESTATICOS = DIRECTORIO_BASE / "static"


def crear_aplicacion(capacidad_vector: int = 100) -> FastAPI:
    """Fábrica de la aplicación FastAPI con su instancia encapsulada de AgendaTelefonica."""
    app = FastAPI(
        title="Agenda Telefónica - Estructura de Datos (UEA)",
        description=(
            "API REST e interfaz web en FastAPI que implementa una Agenda Telefónica "
            "utilizando Registros, Vectores (1D), Matrices (2D) y Programación Orientada a Objetos."
        ),
        version="1.0.0",
    )

    app.state.agenda = AgendaTelefonica(capacidad_maxima=capacidad_vector)

    if DIRECTORIO_ESTATICOS.exists():
        app.mount("/static", StaticFiles(directory=str(DIRECTORIO_ESTATICOS)), name="static")

    @app.exception_handler(AgendaError)
    async def manejar_error_agenda(_request: Request, exc: AgendaError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.codigo_http,
            content={
                "error": exc.mensaje,
                "tipo_error": type(exc).__name__,
            },
        )

    @app.get("/", include_in_schema=False)
    async def inicio() -> FileResponse:
        return FileResponse(str(DIRECTORIO_ESTATICOS / "index.html"))

    @app.get("/api/salud", tags=["Sistema"])
    async def verificar_salud() -> dict[str, str]:
        return {"estado": "activo", "servicio": "Agenda Telefónica FastAPI"}

    @app.post(
        "/api/contactos",
        response_model=ContactoRespuesta,
        status_code=201,
        tags=["Menú Agenda"],
        summary="1. Registrar un nuevo contacto",
    )
    async def registrar_contacto(datos: ContactoCrear) -> ContactoRespuesta:
        agenda: AgendaTelefonica = app.state.agenda
        return agenda.registrar_contacto(datos)

    @app.get(
        "/api/contactos",
        response_model=ListaContactosRespuesta,
        tags=["Menú Agenda"],
        summary="2. Visualizar todos los contactos",
    )
    async def visualizar_contactos() -> ListaContactosRespuesta:
        agenda: AgendaTelefonica = app.state.agenda
        return agenda.visualizar_contactos()

    @app.get(
        "/api/contactos/buscar",
        response_model=ListaContactosRespuesta,
        tags=["Menú Agenda"],
        summary="3. Consultar contactos por un criterio",
    )
    async def consultar_contactos(
        criterio: str = Query(
            ...,
            description="Criterio de búsqueda: nombres, telefono, categoria, favorito o edad",
        ),
        valor: str = Query(..., description="Valor a buscar según el criterio elegido"),
    ) -> ListaContactosRespuesta:
        agenda: AgendaTelefonica = app.state.agenda
        return agenda.consultar_por_criterio(criterio=criterio, valor=valor)

    @app.get(
        "/api/reporte",
        response_model=ReporteResumenRespuesta,
        tags=["Menú Agenda"],
        summary="4. Mostrar el reporte de resumen (Matriz Categoría x Favorito)",
    )
    async def mostrar_reporte_resumen() -> ReporteResumenRespuesta:
        agenda: AgendaTelefonica = app.state.agenda
        return agenda.generar_reporte_resumen()

    @app.post(
        "/api/salir",
        response_model=MensajeSalirRespuesta,
        tags=["Menú Agenda"],
        summary="5. Salir de la sesión de la agenda",
    )
    async def salir_agenda() -> MensajeSalirRespuesta:
        agenda: AgendaTelefonica = app.state.agenda
        return agenda.salir_sesion()

    @app.delete(
        "/api/contactos/{id_contacto}",
        response_model=ContactoRespuesta,
        tags=["Gestión Adicional"],
        summary="Eliminar un contacto del vector por ID",
    )
    async def eliminar_contacto(id_contacto: int) -> ContactoRespuesta:
        agenda: AgendaTelefonica = app.state.agenda
        return agenda.eliminar_contacto(id_contacto)

    @app.post(
        "/api/contactos/ejemplo",
        response_model=ListaContactosRespuesta,
        tags=["Gestión Adicional"],
        summary="Cargar contactos de ejemplo en el vector",
    )
    async def cargar_ejemplos() -> ListaContactosRespuesta:
        agenda: AgendaTelefonica = app.state.agenda
        return agenda.cargar_datos_ejemplo()

    return app


app = crear_aplicacion()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
