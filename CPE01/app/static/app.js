const alertaEl = document.getElementById("alerta");
const botonesMenu = document.querySelectorAll(".menu-btn");
const vistas = {
  registrar: document.getElementById("vista-registrar"),
  visualizar: document.getElementById("vista-visualizar"),
  consultar: document.getElementById("vista-consultar"),
  reporte: document.getElementById("vista-reporte"),
  salir: document.getElementById("vista-salir"),
};

function mostrarAlerta(mensaje, esError = false) {
  alertaEl.textContent = mensaje;
  alertaEl.className = `alerta ${esError ? "alerta-error" : "alerta-ok"}`;
}

function ocultarAlerta() {
  alertaEl.className = "alerta oculto";
  alertaEl.textContent = "";
}

async function cambiarVista(nombreVista) {
  ocultarAlerta();
  Object.entries(vistas).forEach(([clave, elemento]) => {
    elemento.classList.toggle("oculto", clave !== nombreVista);
  });
  botonesMenu.forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.vista === nombreVista);
  });

  if (nombreVista === "visualizar") {
    await cargarContactos();
  } else if (nombreVista === "reporte") {
    await cargarReporte();
  } else if (nombreVista === "salir") {
    await ejecutarSalir();
  }
}

function extraerMensajeError(data) {
  if (data && data.error) return data.error;
  if (data && Array.isArray(data.detail)) {
    return data.detail.map((d) => d.msg).join(" | ");
  }
  if (data && data.detail) return String(data.detail);
  return "Ocurrió un error inesperado al procesar la solicitud.";
}

function renderizarFilasContactos(tbody, contactos, incluirAccionEliminar = false) {
  tbody.innerHTML = "";
  if (contactos.length === 0) {
    const colSpan = incluirAccionEliminar ? 10 : 9;
    tbody.innerHTML = `<tr><td colspan="${colSpan}">No hay contactos para mostrar.</td></tr>`;
    return;
  }

  for (const c of contactos) {
    const tr = document.createElement("tr");
    const badgeFav = c.favorito
      ? `<span class="badge badge-fav">Sí</span>`
      : `<span class="badge badge-std">No</span>`;

    tr.innerHTML = `
      <td>${c.id_contacto}</td>
      <td><strong>${c.codigo_categoria}</strong></td>
      <td>${c.nombres}</td>
      <td>${c.numero_telefonico}</td>
      <td>${c.correo}</td>
      <td>${c.categoria}</td>
      <td>${c.edad}</td>
      <td>${c.minutos_llamada_promedio}</td>
      <td>${badgeFav}</td>
      ${
        incluirAccionEliminar
          ? `<td><button class="btn-danger-sm" data-eliminar-id="${c.id_contacto}" type="button">Eliminar</button></td>`
          : ""
      }
    `;
    tbody.appendChild(tr);
  }
}

async function cargarContactos() {
  try {
    const resp = await fetch("/api/contactos");
    const data = await resp.json();
    if (!resp.ok) {
      mostrarAlerta(extraerMensajeError(data), true);
      return;
    }
    document.getElementById("estado-vector").textContent =
      `Vector: ${data.total} / ${data.capacidad_vector} posiciones ocupadas`;
    renderizarFilasContactos(document.getElementById("tabla-contactos"), data.contactos, true);
  } catch (err) {
    mostrarAlerta("No se pudo conectar con el servidor FastAPI.", true);
  }
}

async function cargarReporte() {
  try {
    const resp = await fetch("/api/reporte");
    const data = await resp.json();
    if (!resp.ok) {
      mostrarAlerta(extraerMensajeError(data), true);
      return;
    }

    document.getElementById("kpi-total").textContent = data.total_contactos;
    document.getElementById("kpi-favoritos").textContent = data.total_favoritos;
    document.getElementById("kpi-no-favoritos").textContent = data.total_no_favoritos;
    document.getElementById("kpi-edad").textContent = data.edad_promedio;
    document.getElementById("kpi-minutos").textContent = data.minutos_llamada_general_promedio;

    const tbody = document.getElementById("tabla-matriz");
    tbody.innerHTML = "";
    for (const fila of data.filas) {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><strong>${fila.categoria}</strong></td>
        <td>${fila.codigo_categoria}</td>
        <td>${fila.favoritos}</td>
        <td>${fila.no_favoritos}</td>
        <td><strong>${fila.total_categoria}</strong></td>
        <td>${fila.porcentaje_favoritos}%</td>
        <td>${fila.porcentaje_no_favoritos}%</td>
      `;
      tbody.appendChild(tr);
    }
  } catch (err) {
    mostrarAlerta("No se pudo obtener el reporte de resumen.", true);
  }
}

async function ejecutarSalir() {
  try {
    const resp = await fetch("/api/salir", { method: "POST" });
    const data = await resp.json();
    document.getElementById("mensaje-salida").textContent =
      `${data.mensaje} Total de contactos almacenados en esta sesión: ${data.total_contactos_en_sesion}.`;
  } catch (err) {
    document.getElementById("mensaje-salida").textContent = "Sesión finalizada.";
  }
}

botonesMenu.forEach((btn) => {
  btn.addEventListener("click", () => cambiarVista(btn.dataset.vista));
});

document.getElementById("form-registrar").addEventListener("submit", async (e) => {
  e.preventDefault();
  ocultarAlerta();
  const payload = {
    nombres: document.getElementById("nombres").value,
    numero_telefonico: document.getElementById("numero_telefonico").value,
    correo: document.getElementById("correo").value,
    categoria: document.getElementById("categoria").value,
    edad: document.getElementById("edad").value,
    minutos_llamada_promedio: document.getElementById("minutos_llamada_promedio").value,
    favorito: document.getElementById("favorito").checked,
  };

  try {
    const resp = await fetch("/api/contactos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    if (!resp.ok) {
      mostrarAlerta(extraerMensajeError(data), true);
      return;
    }
    mostrarAlerta(`Contacto registrado correctamente: ${data.resumen_texto}`);
    e.target.reset();
    document.getElementById("minutos_llamada_promedio").value = "0.0";
  } catch (err) {
    mostrarAlerta("Error de comunicación con la API al registrar el contacto.", true);
  }
});

document.getElementById("form-consultar").addEventListener("submit", async (e) => {
  e.preventDefault();
  ocultarAlerta();
  const criterio = document.getElementById("criterio").value;
  const valor = document.getElementById("valor").value;
  const params = new URLSearchParams({ criterio, valor });

  try {
    const resp = await fetch(`/api/contactos/buscar?${params.toString()}`);
    const data = await resp.json();
    if (!resp.ok) {
      mostrarAlerta(extraerMensajeError(data), true);
      return;
    }
    document.getElementById("resumen-consulta").textContent =
      `Coincidencias encontradas: ${data.total}`;
    renderizarFilasContactos(document.getElementById("tabla-consulta"), data.contactos, false);
  } catch (err) {
    mostrarAlerta("No se pudo ejecutar la consulta.", true);
  }
});

document.getElementById("tabla-contactos").addEventListener("click", async (e) => {
  const boton = e.target.closest("[data-eliminar-id]");
  if (!boton) return;
  const id = boton.getAttribute("data-eliminar-id");
  try {
    const resp = await fetch(`/api/contactos/${id}`, { method: "DELETE" });
    const data = await resp.json();
    if (!resp.ok) {
      mostrarAlerta(extraerMensajeError(data), true);
      return;
    }
    mostrarAlerta(`Contacto '${data.nombres}' eliminado del vector.`);
    await cargarContactos();
  } catch (err) {
    mostrarAlerta("Error al eliminar el contacto.", true);
  }
});

document.getElementById("btn-cargar-ejemplos").addEventListener("click", async () => {
  try {
    const resp = await fetch("/api/contactos/ejemplo", { method: "POST" });
    const data = await resp.json();
    if (!resp.ok) {
      mostrarAlerta(extraerMensajeError(data), true);
      return;
    }
    mostrarAlerta(`Datos de ejemplo cargados. Total en vector: ${data.total}.`);
    if (!vistas.visualizar.classList.contains("oculto")) {
      await cargarContactos();
    } else if (!vistas.reporte.classList.contains("oculto")) {
      await cargarReporte();
    }
  } catch (err) {
    mostrarAlerta("No se pudieron cargar los datos de ejemplo.", true);
  }
});

document.getElementById("btn-refrescar-lista").addEventListener("click", cargarContactos);
document.getElementById("btn-refrescar-reporte").addEventListener("click", cargarReporte);
document.getElementById("btn-reingresar").addEventListener("click", () => cambiarVista("visualizar"));
