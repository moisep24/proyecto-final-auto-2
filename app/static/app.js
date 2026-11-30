// RESPONSABLE: Carlosprogramacion12  RAMA: feature/frontend

const $ = (id) => document.getElementById(id);

const ENCENDIDOS = new Set(["ENCENDIDO", "ACTIVADA", "ABIERTA"]);

const EJEMPLOS = {
  basico: 'ENCENDER luz_sala\nACTIVAR alarma1\nSI alarma1 == ACTIVADA ENTONCES NOTIFICAR "Alarma activada"',
  correo: 'ENVIAR CORREO A "admin@casa.com" MENSAJE "Prueba desde SmartHome"',
  consultar: "ENCENDER ventilador1\nCONSULTAR ventilador1\nLISTAR DISPOSITIVOS",
  error: "ENCENDER dispositivo_inexistente",
};

function escaparHtml(texto) {
  return String(texto ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function actualizarLineas(lineasError = new Set()) {
  const total = Math.max(1, $("codigo").value.split("\n").length);
  $("lineas").innerHTML = Array.from({ length: total }, (_, i) => {
    const n = i + 1;
    const cls = lineasError.has(n) ? ' class="linea-error"' : "";
    return `<div${cls}>${n}</div>`;
  }).join("");
}

function renderAstNodo(valor, etiqueta = "Programa") {
  if (valor === null || valor === undefined) {
    return `<div class="ast-kv"><span class="ast-key">${escaparHtml(etiqueta)}:</span> <span class="ast-val">null</span></div>`;
  }
  if (Array.isArray(valor)) {
    const hijos = valor.map((item, idx) => renderAstNodo(item, `[${idx}]`)).join("");
    return `<details open><summary>${escaparHtml(etiqueta)} (${valor.length})</summary>${hijos}</details>`;
  }
  if (typeof valor === "object") {
    const titulo = valor.tipo || valor.nodo || etiqueta;
    const hijos = Object.entries(valor)
      .filter(([k]) => k !== "tipo" && k !== "nodo")
      .map(([k, v]) => renderAstNodo(v, k))
      .join("");
    return `<details open><summary>${escaparHtml(titulo)}</summary>${hijos}</details>`;
  }
  return `<div class="ast-kv"><span class="ast-key">${escaparHtml(etiqueta)}:</span> <span class="ast-val">${escaparHtml(valor)}</span></div>`;
}

function pintarDispositivos(lista) {
  $("dispositivos").innerHTML = lista
    .map(
      (d) => `
      <div class="dispositivo ${ENCENDIDOS.has(d.estado) ? "on" : ""}">
        <span class="foco"></span>
        <strong>${escaparHtml(d.id)}</strong>
        <small>${escaparHtml(d.tipo)}</small>
        <span class="estado">${escaparHtml(d.estado)}</span>
      </div>`
    )
    .join("");
}

function pintarSalida(r) {
  const tokens = r.tokens || [];
  $("tokens").textContent = tokens.map((t) => `${t.tipo.padEnd(14)} ${t.lexema}`).join("\n");
  $("ast").innerHTML = r.ast ? renderAstNodo(r.ast, "AST") : '<span class="vacio">Sin AST</span>';
  $("ir").textContent = (r.ir || []).join("\n");

  const irOpt = r.ir_optimizado || [];
  const opts = r.optimizaciones || [];
  $("ir-opt").textContent = irOpt.join("\n") + (opts.length ? "\n\n# " + opts.join("\n# ") : "");

  const errores = r.errores || [];
  const lineasError = new Set(errores.map((e) => Number(e.linea)).filter((n) => n > 0));
  actualizarLineas(lineasError);

  $("errores").innerHTML = errores
    .map(
      (e) =>
        `<p class="error">Error ${escaparHtml(e.fase)}${e.linea ? ` (línea ${e.linea})` : ""}: ${escaparHtml(e.mensaje)}</p>`
    )
    .join("");

  $("resultados").innerHTML = (r.resultados || [])
    .map((x) => `<p class="ok">${escaparHtml(x.mensaje ?? JSON.stringify(x))}</p>`)
    .join("");
}

function pintarHistorial(lista) {
  if (!lista || !lista.length) {
    $("historial").innerHTML = '<p class="vacio">Sin ejecuciones registradas.</p>';
    return;
  }
  $("historial").innerHTML = lista
    .map((item) => {
      const exito = item.exito ?? item.ok ?? true;
      const fecha = item.fecha || item.timestamp || item.creado_en || "";
      const codigo = item.codigo || "";
      return `
        <div class="registro">
          <div class="registro-top">
            <span class="badge ${exito ? "ok" : "err"}">${exito ? "OK" : "ERROR"}</span>
            <span class="fecha">${escaparHtml(fecha)}</span>
          </div>
          <code title="Clic para cargar en consola" data-codigo="${escaparHtml(codigo)}">${escaparHtml(codigo)}</code>
        </div>`;
    })
    .join("");

  $("historial").querySelectorAll("code").forEach((el) => {
    el.addEventListener("click", () => {
      $("codigo").value = el.dataset.codigo;
      actualizarLineas();
    });
  });
}

function pintarNotificaciones(lista) {
  if (!lista || !lista.length) {
    $("notificaciones").innerHTML = '<p class="vacio">Sin notificaciones.</p>';
    return;
  }
  $("notificaciones").innerHTML = lista
    .map((n) => {
      const mensaje = typeof n === "string" ? n : n.mensaje || n.texto || JSON.stringify(n);
      const fecha = typeof n === "object" ? n.fecha || n.timestamp || n.creado_en || "" : "";
      return `
        <div class="registro">
          <div class="registro-top">
            <strong>Notificación</strong>
            <span class="fecha">${escaparHtml(fecha)}</span>
          </div>
          <div>${escaparHtml(mensaje)}</div>
        </div>`;
    })
    .join("");
}

async function enviar(ejecutar) {
  const resp = await fetch("/api/ejecutar", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ codigo: $("codigo").value, ejecutar }),
  });
  const r = await resp.json();
  pintarSalida(r);
  if (r.dispositivos) pintarDispositivos(r.dispositivos);
  if (ejecutar) {
    cargarHistorial();
    cargarNotificaciones();
  }
}

async function cargarDispositivos() {
  const resp = await fetch("/api/dispositivos");
  pintarDispositivos(await resp.json());
}

async function cargarHistorial() {
  const resp = await fetch("/api/historial");
  pintarHistorial(await resp.json());
}

async function cargarNotificaciones() {
  const resp = await fetch("/api/notificaciones");
  pintarNotificaciones(await resp.json());
}

$("btn-ejecutar").addEventListener("click", () => enviar(true));
$("btn-analizar").addEventListener("click", () => enviar(false));
$("btn-limpiar").addEventListener("click", () => {
  $("codigo").value = "";
  $("errores").innerHTML = "";
  $("resultados").innerHTML = "";
  actualizarLineas();
});
$("btn-reiniciar").addEventListener("click", async () => {
  await fetch("/api/reiniciar", { method: "POST" });
  cargarDispositivos();
});
$("btn-refrescar-historial").addEventListener("click", cargarHistorial);
$("btn-refrescar-notifs").addEventListener("click", cargarNotificaciones);

$("ejemplos").addEventListener("change", (e) => {
  if (EJEMPLOS[e.target.value]) {
    $("codigo").value = EJEMPLOS[e.target.value];
    actualizarLineas();
  }
  e.target.value = "";
});

$("codigo").addEventListener("input", () => actualizarLineas());
$("codigo").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && e.ctrlKey) enviar(true);
});

actualizarLineas();
cargarDispositivos();
cargarHistorial();
cargarNotificaciones();