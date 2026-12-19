# Agenda Telefónica en Python con FastAPI (Guía de Prácticas #01)

Proyecto desarrollado para la asignatura **Estructura de Datos (UEA-L-UFB-032)** — Unidad I: *Tipos de datos*, correspondiente a la **Opción A: Agenda telefónica**.

## 1. Requisitos cubiertos

- **Problema A (Agenda telefónica):** Registro de `nombres`, `numero_telefonico`, `correo`, `categoria` (`familia`, `trabajo`, `otro`), `edad`, `minutos_llamada_promedio` y condición de contacto `favorito`, junto con una matriz resumen de cantidad de contactos por categoría y condición de favorito.
- **Estructuras de datos de la unidad (sin sustituirlas por `dict` o `set`):**
  - **Registro (`ContactoRegistro`):** `@dataclass(frozen=True)` que agrupa campos heterogéneos.
  - **Vector (`VectorContactos`):** arreglo unidimensional de capacidad fija gestionado manualmente por índice (`_tamano`, `_capacidad`, inserción y desplazamiento por eliminación).
  - **Matriz (`MatrizResumen`):** arreglo bidimensional `3 × 2` (3 categorías × 2 condiciones de favorito) para conteos y porcentajes.
- **Programación Orientada a Objetos (POO):** Clases `Contacto`, `VectorContactos`, `MatrizResumen` y `AgendaTelefonica` con atributos privados/protegidos encapsulados y propiedades (`@property`).
- **Tipos de datos y conversiones:**
  - Entero (`int`): `id_contacto`, `edad`.
  - Real (`float`): `minutos_llamada_promedio`, porcentajes de la matriz y promedios generales.
  - Carácter (`str` de longitud 1): `codigo_categoria` (`'F'`, `'T'`, `'O'`).
  - Texto (`str`): `nombres`, `numero_telefonico`, `correo`, `categoria`, `resumen_texto`.
  - Lógico (`bool`): `favorito`.
  - Conversiones explícitas controladas con `try/except`: `int()`, `float()`, conversión booleana desde texto/entero (`"si"`/`"no"`/`1`/`0`) y `str()`.
- **Menú / Interfaz completa:** Opciones **1. Registrar**, **2. Visualizar**, **3. Consultar por criterio**, **4. Reporte de resumen** y **5. Salir**, disponibles tanto en la **interfaz web HTML/JS** como en la **API REST (Swagger `/docs`)**.

---

## 2. Estructura del proyecto

```text
CPE01/
├── app/
│   ├── __init__.py
│   ├── exceptions.py      # Excepciones personalizadas del dominio
│   ├── structures.py      # ContactoRegistro (Registro), VectorContactos (Vector) y MatrizResumen (Matriz)
│   ├── models.py          # Clase Contacto (POO encapsulada), conversiones y esquemas Pydantic
│   ├── service.py         # Clase AgendaTelefonica (lógica de negocio y reportes)
│   ├── main.py            # Servidor FastAPI, endpoints REST y arranque con Play / Uvicorn
│   └── static/
│       ├── index.html     # Interfaz web con las 5 opciones del menú
│       ├── styles.css     # Hoja de estilos
│       └── app.js         # Cliente JavaScript conectado a la API
├── tests/
│   ├── __init__.py
│   └── test_agenda.py     # Pruebas unitarias y de integración con pytest
├── requirements.txt
└── README.md
```

---

## 3. Instalación y ejecución

Ubicarse en la carpeta `CPE01`:

```powershell
cd CPE01
```

### Crear entorno virtual (si aún no existe) e instalar dependencias

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Ejecutar el servidor FastAPI

- **Opción 1 (con Uvicorn):**
  ```powershell
  .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
  ```
- **Opción 2 (botón Play ▶ en `app/main.py`):**
  ```powershell
  .\.venv\Scripts\python.exe app\main.py
  ```

Una vez iniciado el servidor, abrir en el navegador:

- **Interfaz Web (Menú completo):** http://127.0.0.1:8000/
- **Documentación interactiva Swagger UI:** http://127.0.0.1:8000/docs

### Ejecutar pruebas automatizadas

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

---

## 4. Análisis de las estructuras de datos utilizadas

| Estructura | Implementación | Ventajas | Desventajas |
| :--- | :--- | :--- | :--- |
| **Registro** | `ContactoRegistro` (`@dataclass`) | Agrupa en una sola unidad lógica datos de distinto tipo (`int`, `float`, carácter, `str`, `bool`), mejora la legibilidad y garantiza coherencia en la transferencia de datos. | Estructura rígida: agregar nuevos campos requiere modificar la definición del registro y sus consumidores. |
| **Vector (1D)** | `VectorContactos` | Acceso directo en tiempo constante $O(1)$ por índice, uso de memoria contigua predecible y control explícito de la capacidad máxima. | Capacidad fija predefinida; las búsquedas por criterio requieren recorrido secuencial $O(n)$ y la eliminación implica desplazar elementos posteriores $O(n)$. |
| **Matriz (2D)** | `MatrizResumen` (`3 × 2`) | Representación tabular directa para cruzar dos dimensiones (*categoría × favorito*), con acceso inmediato $O(1)$ a cada celda mediante índices `[fila][columna]`. | Dimensión fija: si aumentan las categorías o criterios de clasificación, es necesario redimensionar la matriz y actualizar el mapeo de índices. |
