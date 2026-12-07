let datosRevisionCantidad = null;
let subtabRevisionActual = "grupos";

let ordenRevGruposCol = "grupo";
let ordenRevGruposAsc = true;

let ordenRevProfesCol = "profesor";
let ordenRevProfesAsc = true;

function escapeHtml(str) {
  return String(str === null || str === undefined ? "" : str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

document.addEventListener("DOMContentLoaded", async () => {
  await cargarRevisionCantidad();
});

async function cargarRevisionCantidad() {
  try {
    const res = await fetch("/api/preparacion/revision/cantidad");
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    datosRevisionCantidad = await res.json();
    renderizarResumenRevision();
    filtrarTablaRevision();
  } catch (err) {
    console.error("Error al cargar revisión de cantidad .xghc:", err);
    const tbG = document.getElementById("tbodyRevGrupos");
    const tbP = document.getElementById("tbodyRevProfes");
    const msg = `<tr><td colspan="13" class="py-8 text-center text-rose-600 font-semibold">Error al cargar la revisión: ${escapeHtml(err.message)}</td></tr>`;
    if (tbG) tbG.innerHTML = msg;
    if (tbP) tbP.innerHTML = msg;
  }
}

function renderizarResumenRevision() {
  if (!datosRevisionCantidad) return;
  const r = datosRevisionCantidad.resumen || {};

  const badge = document.getElementById("badgeFicheroXghc");
  if (badge) {
    const nom = datosRevisionCantidad.fuente_xghc && datosRevisionCantidad.fuente_xghc.nombre_fichero
      ? datosRevisionCantidad.fuente_xghc.nombre_fichero
      : "Trabajo activo (.xghc)";
    badge.textContent = nom;
  }

  document.getElementById("kpiGruposOk").textContent = r.gruposCorrectos || 0;
  document.getElementById("kpiGruposTotal").textContent = `de ${r.totalGrupos || 0} correctos`;
  const elGInc = document.getElementById("kpiGruposIncid");
  if ((r.gruposIncidencias || 0) > 0) {
    elGInc.textContent = `${r.gruposIncidencias} con descuadre horario`;
    elGInc.className = "mt-1 text-xs font-bold text-amber-600";
  } else {
    elGInc.textContent = "Todos los grupos cuadran";
    elGInc.className = "mt-1 text-xs font-bold text-emerald-600";
  }

  document.getElementById("kpiProfesOk").textContent = r.profesoresCorrectos || 0;
  document.getElementById("kpiProfesTotal").textContent = `de ${r.totalProfesores || 0} correctos`;
  const elPInc = document.getElementById("kpiProfesIncid");
  if ((r.profesoresIncidencias || 0) > 0) {
    elPInc.textContent = `${r.profesoresIncidencias} con incidencias`;
    elPInc.className = "mt-1 text-xs font-bold text-amber-600";
  } else {
    elPInc.textContent = "Todo el profesorado cuadra";
    elPInc.className = "mt-1 text-xs font-bold text-emerald-600";
  }

  document.getElementById("kpiGuardiasTotal").textContent = r.totalGuardiasPlanificadas || 0;
  document.getElementById("kpiRddTotal").textContent = r.totalReunionesDpto || 0;

  document.getElementById("subtab-rev-grupos").textContent = `Horarios de Grupos (${r.totalGrupos || 0})`;
  document.getElementById("subtab-rev-profes").textContent = `Horarios de Profesores (${r.totalProfesores || 0})`;
}

function seleccionarYFiltrar(subtab, estadoFiltro) {
  const select = document.getElementById("filtroEstadoRevision");
  if (select) select.value = estadoFiltro || "todos";
  cambiarSubtabRevision(subtab);
}
window.seleccionarYFiltrar = seleccionarYFiltrar;

function cambiarSubtabRevision(subtab) {
  subtabRevisionActual = subtab;
  const btnG = document.getElementById("subtab-rev-grupos");
  const btnP = document.getElementById("subtab-rev-profes");
  const contG = document.getElementById("contenedorRevGrupos");
  const contP = document.getElementById("contenedorRevProfes");

  if (subtab === "grupos") {
    btnG.className = "px-4 py-2 bg-sky-600 text-white font-bold rounded-lg text-xs shadow-sm";
    btnP.className = "px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-lg text-xs transition-colors";
    contG.classList.remove("hidden");
    contP.classList.add("hidden");
  } else {
    btnP.className = "px-4 py-2 bg-sky-600 text-white font-bold rounded-lg text-xs shadow-sm";
    btnG.className = "px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-lg text-xs transition-colors";
    contP.classList.remove("hidden");
    contG.classList.add("hidden");
  }
  filtrarTablaRevision();
}
window.cambiarSubtabRevision = cambiarSubtabRevision;

function ordenarRevGrupos(columna) {
  if (ordenRevGruposCol === columna) {
    ordenRevGruposAsc = !ordenRevGruposAsc;
  } else {
    ordenRevGruposCol = columna;
    ordenRevGruposAsc = true;
  }
  const cols = ["grupo", "nivel", "modalidad", "familia", "numSesiones", "horasAsignadas", "horasEsperadas", "diferencia", "estado"];
  cols.forEach((col) => {
    const icon = document.getElementById(`sort-rev-grp-${col}`);
    if (icon) {
      if (col === ordenRevGruposCol) {
        icon.className = `fa-solid ${ordenRevGruposAsc ? "fa-arrow-up-short-wide text-sky-600" : "fa-arrow-down-wide-short text-sky-600"} text-xs`;
      } else {
        icon.className = "fa-solid fa-sort text-slate-400 text-[10px]";
      }
    }
  });
  filtrarTablaRevision();
}
window.ordenarRevGrupos = ordenarRevGrupos;

function ordenarRevProfes(columna) {
  if (ordenRevProfesCol === columna) {
    ordenRevProfesAsc = !ordenRevProfesAsc;
  } else {
    ordenRevProfesCol = columna;
    ordenRevProfesAsc = true;
  }
  const cols = [
    "profesor", "departamento", "tutorFP", "equipoDirectivo", "guardias",
    "atencionFamilias", "reunionDepartamento", "autorizadas",
    "totalComplementarias", "lectivas", "totalPresencia", "estado"
  ];
  cols.forEach((col) => {
    const icon = document.getElementById(`sort-rev-prof-${col}`);
    if (icon) {
      if (col === ordenRevProfesCol) {
        icon.className = `fa-solid ${ordenRevProfesAsc ? "fa-arrow-up-short-wide text-sky-600" : "fa-arrow-down-wide-short text-sky-600"} text-xs`;
      } else {
        icon.className = "fa-solid fa-sort text-slate-400 text-[10px]";
      }
    }
  });
  filtrarTablaRevision();
}
window.ordenarRevProfes = ordenarRevProfes;

function filtrarTablaRevision() {
  if (!datosRevisionCantidad) return;
  const texto = (document.getElementById("buscadorRevision").value || "").toLowerCase();
  const estadoFiltro = document.getElementById("filtroEstadoRevision").value;

  if (subtabRevisionActual === "grupos") {
    renderizarTablaRevGrupos(texto, estadoFiltro);
  } else {
    renderizarTablaRevProfes(texto, estadoFiltro);
  }
}
window.filtrarTablaRevision = filtrarTablaRevision;

function renderizarTablaRevGrupos(texto, estadoFiltro) {
  const tbody = document.getElementById("tbodyRevGrupos");
  tbody.innerHTML = "";

  const filtrados = (datosRevisionCantidad.grupos || []).filter((g) => {
    const gNivel = g.nivel || g.etapa || "";
    const matchTxt = (g.grupo || "").toLowerCase().includes(texto) ||
      (g.abreviatura || "").toLowerCase().includes(texto) ||
      gNivel.toLowerCase().includes(texto) ||
      (g.modalidad || "").toLowerCase().includes(texto) ||
      (g.familia || "").toLowerCase().includes(texto);
    const matchEst = estadoFiltro === "todos" ? true : (estadoFiltro === "ok" ? g.estado === "OK" : g.estado !== "OK");
    return matchTxt && matchEst;
  });

  filtrados.sort((a, b) => {
    let valA, valB;
    switch (ordenRevGruposCol) {
      case "grupo":
        valA = (a.abreviatura || a.grupo || "").toLowerCase();
        valB = (b.abreviatura || b.grupo || "").toLowerCase();
        return ordenRevGruposAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
      case "nivel":
        valA = (a.nivel || a.etapa || "").toLowerCase();
        valB = (b.nivel || b.etapa || "").toLowerCase();
        return ordenRevGruposAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
      case "modalidad":
        valA = (a.modalidad || "Presencial").toLowerCase();
        valB = (b.modalidad || "Presencial").toLowerCase();
        return ordenRevGruposAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
      case "familia":
        valA = (a.familia || "").toLowerCase();
        valB = (b.familia || "").toLowerCase();
        return ordenRevGruposAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
      case "numSesiones":
      case "horasAsignadas":
      case "horasEsperadas":
      case "diferencia":
        valA = Number(a[ordenRevGruposCol]) || 0;
        valB = Number(b[ordenRevGruposCol]) || 0;
        return ordenRevGruposAsc ? valA - valB : valB - valA;
      case "estado":
        valA = (a.estado || "").toLowerCase();
        valB = (b.estado || "").toLowerCase();
        return ordenRevGruposAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
      default:
        return 0;
    }
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = '<tr><td colspan="10" class="py-8 text-center text-slate-400">No hay grupos que coincidan con el filtro.</td></tr>';
    return;
  }

  filtrados.forEach((g) => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-50 transition-colors";

    const badgeEstado = g.estado === "OK"
      ? '<span class="bg-emerald-100 text-emerald-800 text-[10px] font-bold px-2 py-0.5 rounded-full">Correcto</span>'
      : (g.estado === "DEFICIT"
        ? '<span class="bg-amber-100 text-amber-800 text-[10px] font-bold px-2 py-0.5 rounded-full">Déficit</span>'
        : '<span class="bg-rose-100 text-rose-800 text-[10px] font-bold px-2 py-0.5 rounded-full">Exceso</span>');

    const badgeModalidad = g.modalidad === "Semipresencial"
      ? '<span class="bg-purple-100 text-purple-800 border border-purple-200 text-[10px] font-bold px-2 py-0.5 rounded-md">Semipresencial</span>'
      : '<span class="bg-sky-50 text-sky-700 border border-sky-200 text-[10px] font-medium px-2 py-0.5 rounded-md">Presencial</span>';

    const diffCls = g.diferencia === 0 ? "text-slate-400" : (g.diferencia < 0 ? "text-amber-600" : "text-rose-600");

    tr.innerHTML = `
      <td class="py-2.5 px-4 font-bold text-slate-900">${escapeHtml(g.abreviatura || g.grupo)}</td>
      <td class="py-2.5 px-4 text-slate-600"><span class="bg-sky-50 border border-sky-100 text-sky-700 font-semibold px-2 py-0.5 rounded text-[11px]">${escapeHtml(g.nivel || g.etapa)}</span></td>
      <td class="py-2.5 px-4">${badgeModalidad}</td>
      <td class="py-2.5 px-4 text-slate-500">${escapeHtml(g.familia || "-")}</td>
      <td class="py-2.5 px-3 text-center text-slate-600">${g.numSesiones || 0}</td>
      <td class="py-2.5 px-4 text-center font-bold text-slate-800">${g.horasAsignadas}h</td>
      <td class="py-2.5 px-4 text-center text-slate-500 font-medium">${g.horasEsperadas}h</td>
      <td class="py-2.5 px-4 text-center font-semibold ${diffCls}">${g.diferencia > 0 ? "+" : ""}${g.diferencia}h</td>
      <td class="py-2.5 px-4 text-center">${badgeEstado}</td>
      <td class="py-2.5 px-4 text-center">
        <button type="button" data-tipo="grupo" data-codigo="${escapeHtml(g.grupo)}" class="btn-ver-detalle text-sky-600 hover:text-sky-800 font-semibold text-xs" title="Ver desglose de sesiones">
          <i class="fa-solid fa-eye mr-1"></i>Ver
        </button>
      </td>
    `;
    tbody.appendChild(tr);
  });

  tbody.querySelectorAll(".btn-ver-detalle").forEach((btn) => {
    btn.addEventListener("click", () => verDetalleRevision(btn.dataset.tipo, btn.dataset.codigo));
  });
}

function renderizarTablaRevProfes(texto, estadoFiltro) {
  const tbody = document.getElementById("tbodyRevProfes");
  tbody.innerHTML = "";

  const filtrados = (datosRevisionCantidad.profesores || []).filter((p) => {
    const matchTxt = (p.nombreCompleto || "").toLowerCase().includes(texto) ||
      (p.abreviatura || "").toLowerCase().includes(texto) ||
      (p.departamento || "").toLowerCase().includes(texto);
    const matchEst = estadoFiltro === "todos" ? true : (estadoFiltro === "ok" ? p.estado === "OK" : p.estado !== "OK");
    return matchTxt && matchEst;
  });

  filtrados.sort((a, b) => {
    let valA, valB;
    switch (ordenRevProfesCol) {
      case "profesor":
        valA = (a.abreviatura || a.nombreCompleto || "").toLowerCase();
        valB = (b.abreviatura || b.nombreCompleto || "").toLowerCase();
        return ordenRevProfesAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
      case "departamento":
        valA = (a.departamento || "").toLowerCase();
        valB = (b.departamento || "").toLowerCase();
        return ordenRevProfesAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
      case "tutorFP":
      case "equipoDirectivo":
        valA = a[ordenRevProfesCol] ? 1 : 0;
        valB = b[ordenRevProfesCol] ? 1 : 0;
        return ordenRevProfesAsc ? valA - valB : valB - valA;
      case "guardias":
      case "atencionFamilias":
      case "reunionDepartamento":
      case "autorizadas":
      case "totalComplementarias":
      case "lectivas":
      case "totalPresencia":
        valA = Number(a[ordenRevProfesCol]) || 0;
        valB = Number(b[ordenRevProfesCol]) || 0;
        return ordenRevProfesAsc ? valA - valB : valB - valA;
      case "estado":
        valA = (a.estado || "").toLowerCase();
        valB = (b.estado || "").toLowerCase();
        return ordenRevProfesAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
      default:
        return 0;
    }
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = '<tr><td colspan="13" class="py-8 text-center text-slate-400">No hay profesores que coincidan con el filtro.</td></tr>';
    return;
  }

  filtrados.forEach((p) => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-50 transition-colors";

    const tooltip = (p.alertas || []).join("; ");
    const badgeEstado = p.estado === "OK"
      ? `<span class="bg-emerald-100 text-emerald-800 border border-emerald-200 text-[10px] font-bold px-2 py-0.5 rounded-full" title="Correcto">Correcto</span>`
      : (p.estado === "EXCESO"
        ? `<span class="bg-purple-100 text-purple-800 border border-purple-200 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${escapeHtml(tooltip || "Tiene exceso de horas en algunos apartados que llevan a un exceso total")}">Exceso</span>`
        : (p.estado === "DEFICIT"
          ? `<span class="bg-rose-100 text-rose-800 border border-rose-200 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${escapeHtml(tooltip || "Tiene déficit de horas en algunos apartados que llevan a un déficit global")}">Déficit</span>`
          : (p.estado === "DESCUADRE" || p.estado === "DESCUADRE_GUARDIAS"
            ? `<span class="bg-orange-100 text-orange-800 border border-orange-200 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${escapeHtml(tooltip || "Tiene déficit en unos apartados y exceso en otros")}">Descuadre</span>`
            : (p.estado === "NO_DEFINIDO"
              ? `<span class="bg-slate-200 text-slate-700 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${escapeHtml(tooltip)}">Sin definir</span>`
              : `<span class="bg-slate-200 text-slate-700 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${escapeHtml(tooltip)}">${escapeHtml(p.estado)}</span>`))));

    const badgeTutorFP = p.tutorFP
      ? '<span class="bg-indigo-100 text-indigo-800 text-[10px] font-bold px-1.5 py-0.5 rounded-full">Sí</span>'
      : '<span class="text-slate-400 text-xs font-semibold">No</span>';

    const badgeEquipoDir = p.equipoDirectivo
      ? '<span class="bg-purple-100 text-purple-800 text-[10px] font-bold px-1.5 py-0.5 rounded-full">Sí</span>'
      : '<span class="text-slate-400 text-xs font-semibold">No</span>';

    const esp = p.esperadas || null;
    const claseValor = (actual, esperado) => {
      if (!esp || esperado === null || esperado === undefined) return "text-slate-600 font-medium";
      const a = Number(actual) || 0;
      const e = Number(esperado) || 0;
      if (Math.abs(a - e) < 0.01) return "text-emerald-600 font-bold";
      return a < e ? "text-rose-600 font-bold" : "text-purple-600 font-bold";
    };
    const titleValor = (esperado) => (esp && esperado !== null && esperado !== undefined ? `title="Esperado: ${esperado}h"` : "");

    const clsGua = claseValor(p.guardias, esp && esp.guardias);
    const clsFam = claseValor(p.atencionFamilias, esp && esp.atencion_familias);
    const clsRdd = claseValor(p.reunionDepartamento, esp && esp.reunion_dpto);
    const clsAut = claseValor(p.autorizadas, esp && esp.autorizadas);
    const clsTotComp = claseValor(p.totalComplementarias, esp && esp.total_complementarias);
    const clsPerm = claseValor(p.totalPresencia, esp && esp.permanencia);

    const autHtml = p.otras > 0
      ? `${p.autorizadas}h <span class="text-[10px] text-purple-600 font-bold" title="Otras complementarias">(+${p.otras}h)</span>`
      : `${p.autorizadas}h`;

    tr.innerHTML = `
      <td class="py-2 px-2.5">
        <div class="font-bold text-slate-900">${escapeHtml(p.abreviatura)}</div>
        <div class="text-[11px] text-slate-500 truncate max-w-[175px]" title="${escapeHtml(p.nombreCompleto)}">${escapeHtml(p.nombreCompleto)}</div>
      </td>
      <td class="py-2 px-2 text-slate-600 text-[11px]">
        <div class="truncate max-w-[155px]" title="${escapeHtml(p.departamento)}">${escapeHtml(p.departamento)}</div>
      </td>
      <td class="py-2 px-1.5 text-center">${badgeTutorFP}</td>
      <td class="py-2 px-1.5 text-center">${badgeEquipoDir}</td>
      <td class="py-2 px-1.5 text-center ${clsGua}" ${titleValor(esp && esp.guardias)}>${p.guardias}h</td>
      <td class="py-2 px-1.5 text-center ${clsFam}" ${titleValor(esp && esp.atencion_familias)}>${p.atencionFamilias}h</td>
      <td class="py-2 px-1.5 text-center ${clsRdd}" ${titleValor(esp && esp.reunion_dpto)}>${p.reunionDepartamento}h</td>
      <td class="py-2 px-1.5 text-center ${clsAut}" ${titleValor(esp && esp.autorizadas)}>${autHtml}</td>
      <td class="py-2 px-1.5 text-center ${clsTotComp}" ${titleValor(esp && esp.total_complementarias)}>${p.totalComplementarias}h</td>
      <td class="py-2 px-1.5 text-center font-bold text-slate-800">${p.lectivas}h</td>
      <td class="py-2 px-1.5 text-center ${clsPerm}" ${titleValor(esp && esp.permanencia)}>${p.totalPresencia}h</td>
      <td class="py-2 px-2 text-center">${badgeEstado}</td>
      <td class="py-2 px-2 text-center">
        <button type="button" data-tipo="profesor" data-codigo="${escapeHtml(p.id)}" class="btn-ver-detalle text-sky-600 hover:text-sky-800 font-semibold text-xs" title="Ver desglose de carga horaria">
          <i class="fa-solid fa-eye mr-1"></i>Ver
        </button>
      </td>
    `;
    tbody.appendChild(tr);
  });

  tbody.querySelectorAll(".btn-ver-detalle").forEach((btn) => {
    btn.addEventListener("click", () => verDetalleRevision(btn.dataset.tipo, btn.dataset.codigo));
  });
}

async function verDetalleRevision(tipo, codigo) {
  const modal = document.getElementById("modalDetalleRevision");
  const tit = document.getElementById("modalDetalleTitulo");
  const sub = document.getElementById("modalDetalleSubtitulo");
  const cont = document.getElementById("modalDetalleContenido");

  tit.textContent = `Desglose: ${codigo}`;
  sub.textContent = "Cargando información desde el .xghc...";
  cont.innerHTML = '<div class="py-6 text-center text-slate-400">Cargando...</div>';
  modal.classList.remove("hidden");

  try {
    const res = await fetch(`/api/preparacion/revision/cantidad/detalle?tipo=${encodeURIComponent(tipo)}&codigo=${encodeURIComponent(codigo)}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const det = await res.json();

    if (det.tipo === "grupo") {
      tit.textContent = `Grupo ${det.nombre}`;
      sub.textContent = `Total lectivo computado en .xghc: ${det.horasCalculadas}h (${(det.sesiones || []).length} sesiones)`;
      const rows = (det.sesiones || []).map((s) => {
        const profs = [s.profesor].concat(s.otrosProfesores || []).filter(Boolean).join(", ");
        const sim = s.bloqueSimultaneo ? `<span class="bg-sky-50 text-sky-700 border border-sky-200 px-1.5 py-0.5 rounded text-[10px]">Sim #${escapeHtml(s.bloqueSimultaneo)}</span>` : "-";
        return `
          <tr class="border-b border-slate-100">
            <td class="py-1.5 px-2 font-semibold text-slate-800">${escapeHtml(s.materia)} <span class="text-slate-400 font-normal">(${escapeHtml(s.materiaNombre)})</span></td>
            <td class="py-1.5 px-2 text-slate-700">${escapeHtml(profs)}</td>
            <td class="py-1.5 px-2 text-center">${sim}</td>
            <td class="py-1.5 px-2 text-right font-bold text-slate-900">${s.horas}h</td>
          </tr>
        `;
      }).join("");
      cont.innerHTML = `
        <table class="w-full text-left border-collapse">
          <thead class="bg-slate-100 text-slate-600 uppercase text-[10px]">
            <tr><th class="py-2 px-2">Materia</th><th class="py-2 px-2">Profesorado</th><th class="py-2 px-2 text-center">Simultánea</th><th class="py-2 px-2 text-right">Horas</th></tr>
          </thead>
          <tbody>${rows || '<tr><td colspan="4" class="py-4 text-center text-slate-400">Sin sesiones lectivas asignadas.</td></tr>'}</tbody>
        </table>
      `;
    } else {
      tit.textContent = `${det.abreviatura} — ${det.nombreCompleto}`;
      sub.textContent = det.departamento || "Sin departamento";

      const rowSes = (det.sesiones || []).map((s) => `
        <tr class="border-b border-slate-100">
          <td class="py-1.5 px-2 font-semibold">${escapeHtml(s.grupo)}</td>
          <td class="py-1.5 px-2">${escapeHtml(s.materia)} <span class="text-slate-400">(${escapeHtml(s.materiaNombre)})</span>${s.coDocencia ? ' <span class="text-[10px] text-amber-700 font-semibold">[Otro prof.]</span>' : ""}</td>
          <td class="py-1.5 px-2 text-right font-bold">${s.horas}h</td>
        </tr>
      `).join("");

      const rowGua = (det.guardias || []).map((g) => `
        <li class="flex justify-between py-1 border-b border-slate-100">
          <span>${escapeHtml(g.nombre)} ${g.lectiva ? '<span class="text-[10px] text-sky-700 font-bold">(Lectiva)</span>' : ""}</span>
          <span class="font-bold">${g.horas}h</span>
        </li>
      `).join("");

      const rowReu = (det.reuniones || []).map((r) => `
        <li class="flex justify-between py-1 border-b border-slate-100">
          <span>${escapeHtml(r.nombre)} ${r.lectiva ? '<span class="text-[10px] text-sky-700 font-bold">(Lectiva)</span>' : (r.esDpto ? '<span class="text-[10px] text-teal-700">(RDD)</span>' : "")}</span>
          <span class="font-bold">${r.horas}h</span>
        </li>
      `).join("");

      const rowComp = (det.complementarias || []).map((c) => `
        <li class="flex justify-between py-1 border-b border-slate-100">
          <span>${escapeHtml(c.tarea)} <span class="text-[10px] text-slate-400">(${escapeHtml(c.categoria)})</span></span>
          <span class="font-bold">${c.horas}h</span>
        </li>
      `).join("");

      cont.innerHTML = `
        <div>
          <h4 class="font-bold text-slate-800 mb-2">Sesiones Lectivas (${(det.sesiones || []).length})</h4>
          <table class="w-full text-left border-collapse">
            <thead class="bg-slate-100 text-slate-600 uppercase text-[10px]">
              <tr><th class="py-1.5 px-2">Grupo</th><th class="py-1.5 px-2">Materia</th><th class="py-1.5 px-2 text-right">Horas</th></tr>
            </thead>
            <tbody>${rowSes || '<tr><td colspan="3" class="py-3 text-center text-slate-400">Sin sesiones lectivas.</td></tr>'}</tbody>
          </table>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2">
          <div class="bg-slate-50 p-3 rounded-lg border border-slate-200">
            <h5 class="font-bold text-slate-800 mb-1.5">Guardias</h5>
            <ul>${rowGua || '<li class="text-slate-400">Ninguna</li>'}</ul>
          </div>
          <div class="bg-slate-50 p-3 rounded-lg border border-slate-200">
            <h5 class="font-bold text-slate-800 mb-1.5">Reuniones</h5>
            <ul>${rowReu || '<li class="text-slate-400">Ninguna</li>'}</ul>
          </div>
          <div class="bg-slate-50 p-3 rounded-lg border border-slate-200">
            <h5 class="font-bold text-slate-800 mb-1.5">Complementarias / Ocup.</h5>
            <ul>${rowComp || '<li class="text-slate-400">Ninguna</li>'}</ul>
          </div>
        </div>
      `;
    }
  } catch (err) {
    cont.innerHTML = `<div class="py-6 text-center text-rose-600 font-semibold">No se pudo cargar el desglose: ${escapeHtml(err.message)}</div>`;
  }
}

function cerrarModalDetalle() {
  document.getElementById("modalDetalleRevision").classList.add("hidden");
}
window.cerrarModalDetalle = cerrarModalDetalle;
window.cargarRevisionCantidad = cargarRevisionCantidad;
