"""Pruebas unitarias y de integración para la Agenda Telefónica en FastAPI."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.exceptions import CapacidadLlenaError, ValidacionError
from app.main import crear_aplicacion
from app.models import Contacto
from app.structures import MatrizResumen, VectorContactos


def test_contacto_encapsulamiento_y_conversion_tipos() -> None:
    contacto = Contacto(
        id_contacto=1,
        nombres="  María   Torres  ",
        numero_telefonico="099-123-4567",
        correo="MARIA@UEA.EDU.EC",
        categoria="Familia",
        edad="24",
        minutos_llamada_promedio="15,5",
        favorito="si",
    )
    assert contacto.nombres == "María Torres"
    assert contacto.numero_telefonico == "0991234567"
    assert contacto.correo == "maria@uea.edu.ec"
    assert contacto.categoria == "familia"
    assert contacto.codigo_categoria == "F"
    assert len(contacto.codigo_categoria) == 1
    assert isinstance(contacto.edad, int) and contacto.edad == 24
    assert isinstance(contacto.minutos_llamada_promedio, float)
    assert contacto.minutos_llamada_promedio == 15.5
    assert isinstance(contacto.favorito, bool) and contacto.favorito is True

    registro = contacto.a_registro()
    assert registro.id_contacto == 1
    assert registro.codigo_categoria == "F"
    assert "24 años" in contacto.resumen_texto()


def test_contacto_validaciones_errores() -> None:
    with pytest.raises(ValidacionError):
        Contacto(
            id_contacto=1,
            nombres="Ana",
            numero_telefonico="0991234567",
            correo="ana@uea.edu.ec",
            categoria="trabajo",
            edad="veinte",
            favorito=False,
        )

    with pytest.raises(ValidacionError):
        Contacto(
            id_contacto=2,
            nombres="Ana",
            numero_telefonico="123",
            correo="ana@uea.edu.ec",
            categoria="trabajo",
            edad=20,
            favorito=False,
        )

    with pytest.raises(ValidacionError):
        Contacto(
            id_contacto=3,
            nombres="Ana",
            numero_telefonico="0991234567",
            correo="correo-invalido",
            categoria="trabajo",
            edad=20,
            favorito=False,
        )


def test_vector_contactos_operaciones_y_capacidad() -> None:
    vector = VectorContactos(capacidad=2)
    c1 = Contacto(1, "Uno", "0990000001", "uno@test.com", "familia", 20, True, 5.0)
    c2 = Contacto(2, "Dos", "0990000002", "dos@test.com", "trabajo", 30, False, 10.0)
    c3 = Contacto(3, "Tres", "0990000003", "tres@test.com", "otro", 40, False, 2.0)

    assert vector.esta_vacio() is True
    vector.insertar(c1)
    vector.insertar(c2)
    assert vector.esta_lleno() is True
    assert vector.tamano == 2

    with pytest.raises(CapacidadLlenaError):
        vector.insertar(c3)

    eliminado = vector.eliminar_en(0)
    assert eliminado.id_contacto == 1
    assert vector.tamano == 1
    assert vector.obtener_en(0).id_contacto == 2


def test_matriz_resumen_calculos() -> None:
    matriz = MatrizResumen()
    matriz.registrar_contacto("familia", True)
    matriz.registrar_contacto("familia", False)
    matriz.registrar_contacto("trabajo", True)
    matriz.registrar_contacto("otro", False)
    matriz.calcular_porcentajes()

    assert matriz.total_general == 4
    assert matriz.obtener_conteo(0, 0) == 1
    assert matriz.obtener_conteo(0, 1) == 1
    assert matriz.obtener_conteo(1, 0) == 1
    assert matriz.obtener_conteo(2, 1) == 1
    assert matriz.obtener_total_columna(0) == 2
    assert matriz.obtener_total_columna(1) == 2
    assert matriz.obtener_porcentaje(0, 0) == 25.0


def test_api_flujo_completo() -> None:
    app = crear_aplicacion(capacidad_vector=10)
    client = TestClient(app)

    resp_home = client.get("/")
    assert resp_home.status_code == 200
    assert "Agenda Telefónica" in resp_home.text

    # 1. Registrar contactos
    r1 = client.post(
        "/api/contactos",
        json={
            "nombres": "Carlos Vega",
            "numero_telefonico": "0991112233",
            "correo": "carlos@uea.edu.ec",
            "categoria": "trabajo",
            "edad": "30",
            "minutos_llamada_promedio": 12.5,
            "favorito": True,
        },
    )
    assert r1.status_code == 201
    assert r1.json()["codigo_categoria"] == "T"

    r2 = client.post(
        "/api/contactos",
        json={
            "nombres": "Elena Ruiz",
            "numero_telefonico": "0982223344",
            "correo": "elena@uea.edu.ec",
            "categoria": "familia",
            "edad": 26,
            "minutos_llamada_promedio": 8.0,
            "favorito": False,
        },
    )
    assert r2.status_code == 201

    r_bad = client.post(
        "/api/contactos",
        json={
            "nombres": "Pedro",
            "numero_telefonico": "0973334455",
            "correo": "pedro@uea.edu.ec",
            "categoria": "amigos",
            "edad": 25,
            "favorito": False,
        },
    )
    assert r_bad.status_code == 422
    assert "Categoría inválida" in r_bad.json()["error"]

    r_dup = client.post(
        "/api/contactos",
        json={
            "nombres": "Otro Carlos",
            "numero_telefonico": "0991112233",
            "correo": "otro@uea.edu.ec",
            "categoria": "otro",
            "edad": 28,
            "favorito": False,
        },
    )
    assert r_dup.status_code == 409

    # 2. Visualizar
    r_list = client.get("/api/contactos")
    assert r_list.status_code == 200
    assert r_list.json()["total"] == 2

    # 3. Consultar por criterio
    r_search = client.get("/api/contactos/buscar", params={"criterio": "categoria", "valor": "trabajo"})
    assert r_search.status_code == 200
    assert r_search.json()["total"] == 1
    assert r_search.json()["contactos"][0]["nombres"] == "Carlos Vega"

    # 4. Reporte de resumen (Matriz 3x2)
    r_rep = client.get("/api/reporte")
    assert r_rep.status_code == 200
    rep = r_rep.json()
    assert rep["total_contactos"] == 2
    assert rep["total_favoritos"] == 1
    assert rep["total_no_favoritos"] == 1
    assert rep["edad_promedio"] == 28.0
    assert rep["matriz_conteos"] == [[0, 1], [1, 0], [0, 0]]

    r_del = client.delete("/api/contactos/1")
    assert r_del.status_code == 200
    r_rep_2 = client.get("/api/reporte")
    assert r_rep_2.json()["total_contactos"] == 1

    # 5. Salir
    r_exit = client.post("/api/salir")
    assert r_exit.status_code == 200
    assert r_exit.json()["estado"] == "cerrada"

    r_ej = client.post("/api/contactos/ejemplo")
    assert r_ej.status_code in (200, 201)
    assert r_ej.json()["total"] >= 5

    r_bad_search = client.get("/api/contactos/buscar", params={"criterio": "correo", "valor": "x"})
    assert r_bad_search.status_code == 422
