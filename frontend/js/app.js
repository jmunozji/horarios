/**
 * Lógica de Frontend para la Plataforma de Horarios GHC Peñalara
 * Soporte multiusuario, análisis diferencial entre versiones y visor interactivo.
 */

let versionActiva = null;
let versionComparar = "ninguna";
let versionesList = [];
let entidadesData = { profesores: [], grupos: [], aulas: [] };

// Instancias de Chart.js
let chartDeptInstance = null;
let chartGruposMacroInstance = null;
let chartGuardiasInstance = null;

// Cache de datos
let datosDashboard = null;
let datosCantidad = null;
let subtabCantidadActual = "grupos";
let datosCalidad = null;
let modoDiferencialCalidad = "todas";
let tipoVisorActual = "profesor";

document.addEventListener("DOMContentLoaded", async () => {
  await inicializarApp();
});

async function inicializarApp() {
  await cargarVersiones();
  await cargarEntidades();
  await cargarDashboard();
}

// =============================================================================
// GESTIÓN DE VERSIONES Y COMPARATIVA
// =============================================================================

async function cargarVersiones() {
  try {
    const res = await fetch("/api/versiones");
    versionesList = await res.json();

    const selActiva = document.getElementById("selectVersionActiva");
    const selComp = document.getElementById("selectVersionComparar");

    selActiva.innerHTML = "";
    selComp.innerHTML = '<option value="ninguna">Sin comparar</option>';

    versionesList.forEach(v => {
      const optAct = document.createElement("option");
      optAct.value = v.codigo;
      optAct.textContent = `${v.codigo} (${formatearFecha(v.fecha_creacion)}) - ${v.nombre_fichero}`;
      if (v.es_activa) {
        optAct.selected = true;
        versionActiva = v.codigo;
      }
      selActiva.appendChild(optAct);

      const optComp = document.createElement("option");
      optComp.value = v.codigo;
      optComp.textContent = `${v.codigo} - ${v.nombre_fichero}`;
      selComp.appendChild(optComp);
    });

    if (!versionActiva && versionesList.length > 0) {
      versionActiva = versionesList[0].codigo;
    }

    selActiva.onchange = async (e) => {
      versionActiva = e.target.value;
      await fetch("/api/versiones/activar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ codigo: versionActiva })
      });
      await recargarTodo();
    };

    selComp.onchange = async (e) => {
      versionComparar = e.target.value;
      actualizarBannerComparativa();
      await recargarTodo();
    };

  } catch (err) {
    console.error("Error al cargar versiones:", err);
  }
}

function actualizarBannerComparativa() {
  const banner = document.getElementById("bannerComparativa");
  const txt = document.getElementById("bannerComparativaTexto");
  if (versionComparar && versionComparar !== "ninguna") {
    banner.classList.remove("hidden");
    txt.textContent = `Comparando versión activa (${versionActiva}) con respecto a la versión anterior (${versionComparar}). Mostrando deltas, problemas resueltos y nuevas regresiones.`;
  } else {
    banner.classList.add("hidden");
  }
}

function desactivarComparativa() {
  document.getElementById("selectVersionComparar").value = "ninguna";
  versionComparar = "ninguna";
  actualizarBannerComparativa();
  recargarTodo();
}

async function recargarTodo() {
  datosCalidad = null;
  const tabActiva = document.querySelector(".tab-btn.font-bold").id.replace("tab-", "");
  await cargarDashboard();
  if (tabActiva === "cantidad") await cargarCantidad();
  if (tabActiva === "calidad") await cargarCalidad();
  if (tabActiva === "calidad-profes") await cargarCalidadProfes();
  if (tabActiva === "horarios") await cargarHorarioRejilla();
}

function formatearFecha(dateStr) {
  if (!dateStr) return "";
  try {
    const d = new Date(dateStr);
    return d.toLocaleDateString("es-ES", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
  } catch (e) {
    return dateStr;
  }
}

// =============================================================================
// PESTAÑAS DE NAVEGACIÓN
// =============================================================================

function cambiarPestana(tabName, skipRecarga = false) {
  const tabs = ["dashboard", "cantidad", "calidad", "calidad-profes", "horarios"];
  tabs.forEach(t => {
    const btn = document.getElementById(`tab-${t}`);
    const view = document.getElementById(`view-${t}`);
    if (t === tabName) {
      if (btn) btn.className = "tab-btn px-4 py-2.5 text-white border-b-2 border-indigo-400 font-bold flex items-center space-x-2";
      if (view) view.classList.remove("hidden");
    } else {
      if (btn) btn.className = "tab-btn px-4 py-2.5 text-indigo-200 hover:text-white border-b-2 border-transparent hover:border-indigo-400 transition-all flex items-center space-x-2";
      if (view) view.classList.add("hidden");
    }
  });

  if (skipRecarga) return;

  if (tabName === "dashboard") cargarDashboard();
  if (tabName === "cantidad") cargarCantidad();
  if (tabName === "calidad") cargarCalidad();
  if (tabName === "calidad-profes") cargarCalidadProfes();
  if (tabName === "horarios") cargarHorarioRejilla();
}

// =============================================================================
// 1. CUADRO DE MANDO
// =============================================================================

async function cargarDashboard() {
  try {
    let url = `/api/dashboard?version=${encodeURIComponent(versionActiva)}`;
    if (versionComparar && versionComparar !== "ninguna") {
      url += `&comparar_con=${encodeURIComponent(versionComparar)}`;
    }

    const res = await fetch(url);
    datosDashboard = await res.json();

    // 1. Alertas Superiores
    const cal = datosDashboard.auditoriaCalidadResumen;
    document.getElementById("dashCriticos").textContent = cal.criticos;
    document.getElementById("dashAdvertencias").textContent = cal.advertencias;
    const badgeGrupos = document.getElementById("badgeCalidadTotal");
    if (badgeGrupos) badgeGrupos.textContent = cal.totalGruposAfectados !== undefined ? cal.totalGruposAfectados : cal.totalIncidencias;
    const badgeProfes = document.getElementById("badgeCalidadProfesTotal");
    if (badgeProfes) badgeProfes.textContent = cal.totalProfesoresAfectados !== undefined ? cal.totalProfesoresAfectados : 0;

    const cant = datosDashboard.auditoriaCantidadResumen;
    document.getElementById("dashProfesoresOk").textContent = `${cant.profesoresCorrectos} / ${cant.totalProfesores}`;
    document.getElementById("dashProfesoresSub").textContent = `${cant.profesoresIncidencias} profesores con descuadre`;

    // 2. Renderizar los 8 KPIs en 2 niveles (orden estricto)
    renderizarKpisGlobales(datosDashboard.kpisGlobales);

    // 3. Renderizar Gráfica de Departamentos
    renderizarGraficoDepartamentos(datosDashboard.departamentosDetalle);

    // 4. Renderizar Gráfica de Grupos Macro (Barras Acumuladas)
    renderizarGraficoGruposMacro(datosDashboard.gruposMacroDetalle);

    // 5. Renderizar Aulas por Sede
    renderizarTablaAulasSede(datosDashboard.aulasSedeDetalle);

    // 6. Renderizar Guardias
    renderizarGraficoGuardias(datosDashboard.guardiasDetalle);

    // 7. Renderizar Reuniones
    renderizarTablaReuniones(datosDashboard.reunionesDetalle);

  } catch (err) {
    console.error("Error al cargar dashboard:", err);
  }
}

function renderizarKpisGlobales(kpis) {
  const cont = document.getElementById("contenedorKpisGlobales");
  cont.innerHTML = "";

  kpis.forEach(kpi => {
    const card = document.createElement("div");
    card.className = "bg-white rounded-xl p-4 border border-slate-200 shadow-sm flex flex-col justify-between hover:shadow-md transition-shadow";

    // Nivel 1: Título, icono y valor principal
    card.innerHTML = `
      <div>
        <div class="flex items-center justify-between text-slate-500 mb-1">
          <span class="text-xs font-bold uppercase tracking-wider text-slate-600">${kpi.titulo}</span>
          <i class="fa-solid ${kpi.icono} text-indigo-600 text-sm"></i>
        </div>
        <div class="text-2xl font-black text-slate-900 tracking-tight flex items-baseline">
          ${kpi.valorPrincipal}
        </div>
      </div>
      <!-- Nivel 2: Detalle un poco más pequeño -->
      <div class="mt-2.5 pt-2 border-t border-slate-100 text-[11px] font-medium text-slate-600 leading-tight">
        ${kpi.nivel2Texto}
      </div>
    `;
    cont.appendChild(card);
  });
}

function renderizarGraficoDepartamentos(deptosDetalle) {
  const ctx = document.getElementById("chartDepartamentos").getContext("2d");
  if (chartDeptInstance) chartDeptInstance.destroy();

  const labels = deptosDetalle.map(d => d.nombre);
  const dataCompletos = deptosDetalle.map(d => d.completosEncontrados);
  const dataParciales = deptosDetalle.map(d => {
    const parciales = d.parcialesEncontrados || [];
    return parciales.reduce((acc, p) => acc + (p.cantidad || 0), 0);
  });

  // Plugin para pintar el total al final de la barra
  const datalabelsPlugin = {
    id: "customDatalabels",
    afterDatasetsDraw(chart) {
      const { ctx } = chart;
      const meta = chart.getDatasetMeta(0);
      meta.data.forEach((bar, index) => {
        const totEnc = deptosDetalle[index].totalEncontrados;
        const endX = chart.scales.x.getPixelForValue(totEnc);
        ctx.save();
        ctx.fillStyle = "#1e293b";
        ctx.font = "bold 11px sans-serif";
        ctx.textAlign = "left";
        ctx.textBaseline = "middle";
        ctx.fillText(`${totEnc}`, endX + 6, bar.y);
        ctx.restore();
      });
    }
  };

  chartDeptInstance = new Chart(ctx, {
    type: "bar",
    data: {
      labels: labels,
      datasets: [
        {
          label: "A Tiempo Completo",
          data: dataCompletos,
          backgroundColor: "#4f46e5",
          borderRadius: 0
        },
        {
          label: "A Tiempo Parcial",
          data: dataParciales,
          backgroundColor: "#f59e0b",
          borderRadius: 4
        }
      ]
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: "top",
          labels: { boxWidth: 12, font: { size: 11, weight: "bold" } }
        },
        tooltip: {
          callbacks: {
            afterBody: function(context) {
              const idx = context[0].dataIndex;
              const d = deptosDetalle[idx];
              const parciales = d.parcialesEncontrados || [];
              const parcialesStr = parciales.length > 0
                ? parciales.map(p => `${p.cantidad} a ${p.horas}h`).join(", ")
                : "Ninguno";
              return `Total plantilla: ${d.totalEncontrados} profesores\n• A tiempo completo: ${d.completosEncontrados}\n• A tiempo parcial: ${parcialesStr}`;
            }
          }
        }
      },
      scales: {
        x: {
          stacked: true,
          beginAtZero: true,
          grid: { color: "#f8fafc" },
          ticks: { stepSize: 2 }
        },
        y: {
          stacked: true,
          ticks: { font: { size: 10, weight: "bold" } },
          grid: { display: false }
        }
      }
    },
    plugins: [datalabelsPlugin]
  });
}

function renderizarGraficoGruposMacro(gruposMacro) {
  const ctx = document.getElementById("chartGruposMacro").getContext("2d");
  if (chartGruposMacroInstance) chartGruposMacroInstance.destroy();

  const categorias = (gruposMacro && gruposMacro.categorias) ? gruposMacro.categorias : ["ESO", "Bachillerato", "Formación Profesional"];
  const desglose = (gruposMacro && gruposMacro.desglose) ? gruposMacro.desglose : {};

  const esoList = desglose.ESO || [
    { nombre: "1º ESO", grupos: 4, color: "#38bdf8" },
    { nombre: "2º ESO", grupos: 4, color: "#0ea5e9" },
    { nombre: "3º ESO", grupos: 4, color: "#0284c7" },
    { nombre: "4º ESO", grupos: 4, color: "#0369a1" },
    { nombre: "UECO", grupos: 1, color: "#0891b2" }
  ];

  const bachList = desglose.BACH || [
    { nombre: "1º Bachillerato", grupos: 2, color: "#c084fc" },
    { nombre: "2º Bachillerato", grupos: 2, color: "#9333ea" }
  ];

  const fpList = desglose.FP || [
    { nombre: "FP Básica", grupos: 4, color: "#34d399" },
    { nombre: "Grado Medio", grupos: 22, color: "#10b981" },
    { nombre: "Grado Superior", grupos: 30, color: "#059669" },
    { nombre: "Cursos Especialización", grupos: 6, color: "#047857" }
  ];

  // Configurar las 3 barras apiladas con sus subbarras
  const datasets = [];

  esoList.forEach(item => {
    datasets.push({
      label: item.nombre,
      data: [item.grupos, 0, 0],
      backgroundColor: item.color,
      stack: "macroGrupos",
      borderRadius: 2
    });
  });

  bachList.forEach(item => {
    datasets.push({
      label: item.nombre,
      data: [0, item.grupos, 0],
      backgroundColor: item.color,
      stack: "macroGrupos",
      borderRadius: 2
    });
  });

  fpList.forEach(item => {
    datasets.push({
      label: item.nombre,
      data: [0, 0, item.grupos],
      backgroundColor: item.color,
      stack: "macroGrupos",
      borderRadius: 2
    });
  });

  // Plugin para pintar el número de grupos dentro de cada subbarra y el total arriba
  const insideStackedLabelsPlugin = {
    id: "insideStackedLabelsPlugin",
    afterDatasetsDraw(chart) {
      const { ctx } = chart;
      const totals = [0, 0, 0];

      chart.data.datasets.forEach((dataset, dIdx) => {
        const meta = chart.getDatasetMeta(dIdx);
        if (!meta.visible) return;
        meta.data.forEach((bar, catIdx) => {
          const val = dataset.data[catIdx];
          if (val > 0) {
            totals[catIdx] += val;
            const h = Math.abs(bar.base - bar.y);
            const midY = (bar.y + bar.base) / 2;

            ctx.save();
            ctx.fillStyle = "#ffffff";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";

            if (h >= 22) {
              ctx.font = "bold 11px sans-serif";
              const shortLabel = dataset.label
                .replace("Bachillerato", "Bach.")
                .replace("Cursos Especialización", "C. Espec.");
              ctx.fillText(`${shortLabel}: ${val}`, bar.x, midY);
            } else if (h >= 11) {
              ctx.font = "bold 10px sans-serif";
              ctx.fillText(`${val}`, bar.x, midY);
            }
            ctx.restore();
          }
        });
      });

      // Total general encima de cada barra
      totals.forEach((tot, catIdx) => {
        if (tot > 0) {
          const topY = chart.scales.y.getPixelForValue(tot);
          const barMeta = chart.getDatasetMeta(0).data[catIdx];
          if (barMeta) {
            ctx.save();
            ctx.fillStyle = "#0f172a";
            ctx.font = "bold 12px sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "bottom";
            ctx.fillText(`${tot} grupos`, barMeta.x, topY - 5);
            ctx.restore();
          }
        }
      });
    }
  };

  chartGruposMacroInstance = new Chart(ctx, {
    type: "bar",
    data: {
      labels: categorias,
      datasets: datasets
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: true,
          position: "bottom",
          labels: { boxWidth: 10, font: { size: 10 } }
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              const val = context.raw;
              if (!val) return null;
              return ` ${context.dataset.label}: ${val} grupos`;
            }
          }
        }
      },
      scales: {
        x: {
          stacked: true,
          ticks: { font: { weight: "bold", size: 12 } },
          grid: { display: false }
        },
        y: {
          stacked: true,
          beginAtZero: true,
          suggestedMax: 70,
          grid: { color: "#f1f5f9" }
        }
      }
    },
    plugins: [insideStackedLabelsPlugin]
  });
}

function renderizarTablaAulasSede(aulasSede) {
  const tbody = document.getElementById("tbodyAulasSede");
  tbody.innerHTML = "";

  aulasSede.forEach(a => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-50 transition-colors";

    const badge = a.noUsadas === 0
      ? '<span class="bg-emerald-100 text-emerald-800 text-[10px] font-bold px-2 py-0.5 rounded-full">100% Ocupadas</span>'
      : `<span class="bg-slate-100 text-slate-700 text-[10px] font-semibold px-2 py-0.5 rounded-full">${a.noUsadas} libres</span>`;

    tr.innerHTML = `
      <td class="py-2.5 px-3 font-bold text-slate-900">${a.sede}</td>
      <td class="py-2.5 px-3 text-center font-bold text-slate-800">${a.total}</td>
      <td class="py-2.5 px-3 text-center font-bold text-indigo-600">${a.usadas}</td>
      <td class="py-2.5 px-3 text-center text-slate-500">${a.noUsadas}</td>
      <td class="py-2.5 px-3 text-center">${badge}</td>
    `;
    tbody.appendChild(tr);
  });
}

function renderizarGraficoGuardias(guardias) {
  const ctx = document.getElementById("chartGuardias").getContext("2d");
  if (chartGuardiasInstance) chartGuardiasInstance.destroy();

  // Ordenar de mayor a menor número de horas
  const ordenadas = [...guardias].sort((a, b) => {
    const hA = a.horas !== undefined ? a.horas : (a.horasEncontradas || 0);
    const hB = b.horas !== undefined ? b.horas : (b.horasEncontradas || 0);
    return hB - hA;
  });

  const labels = ordenadas.map(g => g.nombre);
  const dataHoras = ordenadas.map(g => g.horas !== undefined ? g.horas : (g.horasEncontradas || 0));
  const maxVal = Math.max(...dataHoras, 10);

  // Plugin para pintar el valor encima de cada barra
  const guardiasTopLabelPlugin = {
    id: "guardiasTopLabelPlugin",
    afterDatasetsDraw(chart) {
      const { ctx } = chart;
      const meta = chart.getDatasetMeta(0);
      if (!meta) return;
      meta.data.forEach((bar, index) => {
        const val = dataHoras[index];
        ctx.save();
        ctx.fillStyle = "#4338ca";
        ctx.font = "bold 11px sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "bottom";
        ctx.fillText(`${val}h`, bar.x, bar.y - 4);
        ctx.restore();
      });
    }
  };

  chartGuardiasInstance = new Chart(ctx, {
    type: "bar",
    data: {
      labels: labels,
      datasets: [
        {
          label: "Horas de Guardia",
          data: dataHoras,
          backgroundColor: "#8b5cf6",
          borderRadius: 5
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: function(context) {
              return ` ${context.raw} horas semanales`;
            }
          }
        }
      },
      scales: {
        y: {
          beginAtZero: true,
          suggestedMax: Math.ceil(maxVal * 1.15),
          grid: { color: "#f1f5f9" },
          ticks: { font: { size: 10 } }
        },
        x: {
          ticks: { font: { size: 10, weight: "bold" }, maxRotation: 30, minRotation: 0 },
          grid: { display: false }
        }
      }
    },
    plugins: [guardiasTopLabelPlugin]
  });
}

function renderizarTablaReuniones(reuniones) {
  const tbody = document.getElementById("tbodyReuniones");
  tbody.innerHTML = "";
  document.getElementById("badgeTotalReuniones").textContent = `${reuniones.length} reuniones`;

  reuniones.forEach(r => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-50 transition-colors";

    const badgeTipo = r.tipo === "Departamento"
      ? '<span class="bg-indigo-100 text-indigo-800 text-[9px] font-bold px-1.5 py-0.5 rounded">Dpto</span>'
      : '<span class="bg-slate-100 text-slate-700 text-[9px] font-semibold px-1.5 py-0.5 rounded">General</span>';

    tr.innerHTML = `
      <td class="py-2 px-3 font-bold text-slate-900">${r.nombre}</td>
      <td class="py-2 px-2">${badgeTipo}</td>
      <td class="py-2 px-3 text-center font-bold text-indigo-700">${r.integrantes}</td>
      <td class="py-2 px-2 text-center text-slate-600">${r.horasSemanales}h</td>
    `;
    tbody.appendChild(tr);
  });
}

// =============================================================================
// 2. CONSULTAS DE CANTIDAD
// =============================================================================

async function cargarCantidad() {
  try {
    let url = `/api/auditoria/cantidad?version=${encodeURIComponent(versionActiva)}`;
    if (versionComparar && versionComparar !== "ninguna") {
      url += `&comparar_con=${encodeURIComponent(versionComparar)}`;
    }
    const res = await fetch(url);
    datosCantidad = await res.json();
    renderizarTablasCantidad();
  } catch (err) {
    console.error("Error al cargar cantidad:", err);
  }
}

function cambiarSubtabCantidad(subtab) {
  subtabCantidadActual = subtab;
  const btnG = document.getElementById("subtab-cant-grupos");
  const btnP = document.getElementById("subtab-cant-profes");
  const contG = document.getElementById("contenedorTablaGrupos");
  const contP = document.getElementById("contenedorTablaProfes");

  if (subtab === "grupos") {
    btnG.className = "px-4 py-2 bg-indigo-600 text-white font-bold rounded-lg text-xs shadow-sm";
    btnP.className = "px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-lg text-xs transition-colors";
    contG.classList.remove("hidden");
    contP.classList.add("hidden");
  } else {
    btnP.className = "px-4 py-2 bg-indigo-600 text-white font-bold rounded-lg text-xs shadow-sm";
    btnG.className = "px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-lg text-xs transition-colors";
    contP.classList.remove("hidden");
    contG.classList.add("hidden");
  }
  filtrarTablaCantidad();
}

let ordenGruposColumna = "grupo";
let ordenGruposAsc = true;

function ordenarTablaGrupos(columna) {
  if (ordenGruposColumna === columna) {
    ordenGruposAsc = !ordenGruposAsc;
  } else {
    ordenGruposColumna = columna;
    ordenGruposAsc = true;
  }
  actualizarIconosOrdenGrupos();
  filtrarTablaCantidad();
}
window.ordenarTablaGrupos = ordenarTablaGrupos;

function actualizarIconosOrdenGrupos() {
  const columnas = ["grupo", "nivel", "modalidad", "familia", "horasAsignadas", "horasEsperadas", "diferencia", "estado"];
  columnas.forEach(col => {
    const icon = document.getElementById(`sort-icon-${col}`);
    if (icon) {
      if (col === ordenGruposColumna) {
        icon.className = `fa-solid ${ordenGruposAsc ? "fa-arrow-up-short-wide text-indigo-600" : "fa-arrow-down-wide-short text-indigo-600"} text-xs`;
      } else {
        icon.className = "fa-solid fa-sort text-slate-400 text-[10px]";
      }
    }
  });
}

let ordenProfesColumna = "profesor";
let ordenProfesAsc = true;

function ordenarTablaProfes(columna) {
  if (ordenProfesColumna === columna) {
    ordenProfesAsc = !ordenProfesAsc;
  } else {
    ordenProfesColumna = columna;
    ordenProfesAsc = true;
  }
  actualizarIconosOrdenProfes();
  filtrarTablaCantidad();
}
window.ordenarTablaProfes = ordenarTablaProfes;

function actualizarIconosOrdenProfes() {
  const columnas = [
    "profesor",
    "departamento",
    "tutorFP",
    "equipoDirectivo",
    "guardias",
    "atencionFamilias",
    "reunionDepartamento",
    "autorizadas",
    "totalComplementarias",
    "lectivas",
    "totalPresencia",
    "estado"
  ];
  columnas.forEach(col => {
    const icon = document.getElementById(`sort-icon-prof-${col}`);
    if (icon) {
      if (col === ordenProfesColumna) {
        icon.className = `fa-solid ${ordenProfesAsc ? "fa-arrow-up-short-wide text-indigo-600" : "fa-arrow-down-wide-short text-indigo-600"} text-xs`;
      } else {
        icon.className = "fa-solid fa-sort text-slate-400 text-[10px]";
      }
    }
  });
}

function filtrarTablaCantidad() {
  if (!datosCantidad) return;
  const texto = document.getElementById("buscadorCantidad").value.toLowerCase();
  const estadoFiltro = document.getElementById("filtroEstadoCantidad").value;

  if (subtabCantidadActual === "grupos") {
    const tbody = document.getElementById("tbodyGrupos");
    tbody.innerHTML = "";
    let filtrados = datosCantidad.grupos.filter(g => {
      const gNivel = g.nivel || g.etapa || "";
      const matchTxt = g.grupo.toLowerCase().includes(texto) ||
                       (g.abreviatura && g.abreviatura.toLowerCase().includes(texto)) ||
                       gNivel.toLowerCase().includes(texto) ||
                       (g.modalidad && g.modalidad.toLowerCase().includes(texto)) ||
                       (g.familia && g.familia.toLowerCase().includes(texto));
      const matchEst = estadoFiltro === "todos" ? true : (estadoFiltro === "ok" ? g.estado === "OK" : g.estado !== "OK");
      return matchTxt && matchEst;
    });

    // Ordenación por la columna seleccionada
    filtrados.sort((a, b) => {
      let valA, valB;
      switch (ordenGruposColumna) {
        case "grupo":
          valA = (a.abreviatura || a.grupo || "").toLowerCase();
          valB = (b.abreviatura || b.grupo || "").toLowerCase();
          return ordenGruposAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
        case "nivel":
          valA = (a.nivel || a.etapa || "").toLowerCase();
          valB = (b.nivel || b.etapa || "").toLowerCase();
          return ordenGruposAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
        case "modalidad":
          valA = (a.modalidad || "Presencial").toLowerCase();
          valB = (b.modalidad || "Presencial").toLowerCase();
          return ordenGruposAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
        case "familia":
          valA = (a.familia || "").toLowerCase();
          valB = (b.familia || "").toLowerCase();
          return ordenGruposAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
        case "horasAsignadas":
          valA = Number(a.horasAsignadas) || 0;
          valB = Number(b.horasAsignadas) || 0;
          return ordenGruposAsc ? valA - valB : valB - valA;
        case "horasEsperadas":
          valA = Number(a.horasEsperadas) || 0;
          valB = Number(b.horasEsperadas) || 0;
          return ordenGruposAsc ? valA - valB : valB - valA;
        case "diferencia":
          valA = Number(a.diferencia) || 0;
          valB = Number(b.diferencia) || 0;
          return ordenGruposAsc ? valA - valB : valB - valA;
        case "estado":
          valA = (a.estado || "").toLowerCase();
          valB = (b.estado || "").toLowerCase();
          return ordenGruposAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
        default:
          return 0;
      }
    });

    filtrados.forEach(g => {
      const tr = document.createElement("tr");
      tr.className = "hover:bg-slate-50 transition-colors";

      const badgeEstado = g.estado === "OK"
        ? '<span class="bg-emerald-100 text-emerald-800 text-[10px] font-bold px-2 py-0.5 rounded-full">Correcto</span>'
        : (g.estado === "DEFICIT"
          ? '<span class="bg-amber-100 text-amber-800 text-[10px] font-bold px-2 py-0.5 rounded-full">Déficit</span>'
          : '<span class="bg-rose-100 text-rose-800 text-[10px] font-bold px-2 py-0.5 rounded-full">Exceso</span>');

      const badgeModalidad = (g.modalidad || "Presencial") === "Semipresencial"
        ? '<span class="bg-purple-100 text-purple-800 border border-purple-200 text-[10px] font-bold px-2 py-0.5 rounded-md">Semipresencial</span>'
        : '<span class="bg-sky-50 text-sky-700 border border-sky-200 text-[10px] font-medium px-2 py-0.5 rounded-md">Presencial</span>';

      let deltaCol = "";
      if (g.deltaHoras !== undefined && g.deltaHoras !== 0) {
        const sign = g.deltaHoras > 0 ? "+" : "";
        const clr = g.deltaHoras > 0 ? "text-rose-600" : "text-emerald-600";
        deltaCol = `<span class="${clr} font-bold text-[10px] ml-1">(${sign}${g.deltaHoras})</span>`;
      }

      tr.innerHTML = `
        <td class="py-2.5 px-4 font-bold text-slate-900">${g.abreviatura || g.grupo}</td>
        <td class="py-2.5 px-4 text-slate-600"><span class="bg-indigo-50 border border-indigo-100 text-indigo-700 font-semibold px-2 py-0.5 rounded text-[11px]">${g.nivel || g.etapa}</span></td>
        <td class="py-2.5 px-4">${badgeModalidad}</td>
        <td class="py-2.5 px-4 text-slate-500">${g.familia || "-"}</td>
        <td class="py-2.5 px-4 text-center font-bold text-slate-800">${g.horasAsignadas}h ${deltaCol}</td>
        <td class="py-2.5 px-4 text-center text-slate-500 font-medium">${g.horasEsperadas}h</td>
        <td class="py-2.5 px-4 text-center font-semibold ${g.diferencia === 0 ? 'text-slate-400' : (g.diferencia < 0 ? 'text-amber-600' : 'text-rose-600')}">${g.diferencia > 0 ? '+' : ''}${g.diferencia}h</td>
        <td class="py-2.5 px-4 text-center">${badgeEstado}</td>
        <td class="py-2.5 px-4 text-center">
          <button onclick="saltarAHorario('grupo', '${g.grupo}')" class="text-indigo-600 hover:text-indigo-800 font-semibold text-xs" title="Ver horario">
            <i class="fa-solid fa-eye mr-1"></i> Ver
          </button>
        </td>
      `;
      tbody.appendChild(tr);
    });

  } else {
    const tbody = document.getElementById("tbodyProfes");
    tbody.innerHTML = "";

    const filtrados = datosCantidad.profesores.filter(p => {
      const matchTxt = p.nombreCompleto.toLowerCase().includes(texto) || p.abreviatura.toLowerCase().includes(texto) || p.departamento.toLowerCase().includes(texto);
      const matchEst = estadoFiltro === "todos" ? true : (estadoFiltro === "ok" ? p.estado === "OK" : p.estado !== "OK");
      return matchTxt && matchEst;
    });

    // Ordenación por la columna seleccionada
    filtrados.sort((a, b) => {
      let valA, valB;
      switch (ordenProfesColumna) {
        case "profesor":
          valA = (a.abreviatura || a.nombreCompleto || "").toLowerCase();
          valB = (b.abreviatura || b.nombreCompleto || "").toLowerCase();
          return ordenProfesAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
        case "departamento":
          valA = (a.departamento || "").toLowerCase();
          valB = (b.departamento || "").toLowerCase();
          return ordenProfesAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
        case "tutorFP":
          valA = a.tutorFP ? 1 : 0;
          valB = b.tutorFP ? 1 : 0;
          return ordenProfesAsc ? valA - valB : valB - valA;
        case "equipoDirectivo":
          valA = a.equipoDirectivo ? 1 : 0;
          valB = b.equipoDirectivo ? 1 : 0;
          return ordenProfesAsc ? valA - valB : valB - valA;
        case "guardias":
          valA = Number(a.guardias) || 0;
          valB = Number(b.guardias) || 0;
          return ordenProfesAsc ? valA - valB : valB - valA;
        case "atencionFamilias":
          valA = Number(a.atencionFamilias) || 0;
          valB = Number(b.atencionFamilias) || 0;
          return ordenProfesAsc ? valA - valB : valB - valA;
        case "reunionDepartamento":
          valA = Number(a.reunionDepartamento) || 0;
          valB = Number(b.reunionDepartamento) || 0;
          return ordenProfesAsc ? valA - valB : valB - valA;
        case "autorizadas":
          valA = Number(a.autorizadas) || 0;
          valB = Number(b.autorizadas) || 0;
          return ordenProfesAsc ? valA - valB : valB - valA;
        case "totalComplementarias":
          valA = Number(a.totalComplementarias) || 0;
          valB = Number(b.totalComplementarias) || 0;
          return ordenProfesAsc ? valA - valB : valB - valA;
        case "lectivas":
          valA = Number(a.lectivas) || 0;
          valB = Number(b.lectivas) || 0;
          return ordenProfesAsc ? valA - valB : valB - valA;
        case "totalPresencia":
          valA = Number(a.totalPresencia) || 0;
          valB = Number(b.totalPresencia) || 0;
          return ordenProfesAsc ? valA - valB : valB - valA;
        case "estado":
          valA = (a.estado || "").toLowerCase();
          valB = (b.estado || "").toLowerCase();
          return ordenProfesAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
        default:
          return 0;
      }
    });

    filtrados.forEach(p => {
      const tr = document.createElement("tr");
      tr.className = "hover:bg-slate-50 transition-colors";

      const tooltip = (p.alertas || []).join("; ");
      const badgeEstado = p.estado === "OK"
        ? '<span class="bg-emerald-100 text-emerald-800 border border-emerald-200 text-[10px] font-bold px-2 py-0.5 rounded-full" title="Correcto">Correcto</span>'
        : (p.estado === "EXCESO"
          ? `<span class="bg-purple-100 text-purple-800 border border-purple-200 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${tooltip || 'Tiene exceso de horas en algunos apartados que llevan a un exceso total'}">Exceso</span>`
          : (p.estado === "DEFICIT"
            ? `<span class="bg-rose-100 text-rose-800 border border-rose-200 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${tooltip || 'Tiene déficit de horas en algunos apartados que llevan a un déficit global'}">Déficit</span>`
            : (p.estado === "DESCUADRE" || p.estado === "DESCUADRE_GUARDIAS"
              ? `<span class="bg-orange-100 text-orange-800 border border-orange-200 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${tooltip || 'Tiene déficit en unos apartados y exceso en otros'}">Descuadre</span>`
              : (p.estado === "NO_DEFINIDO"
                ? `<span class="bg-slate-200 text-slate-700 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${tooltip}">Sin definir</span>`
                : (p.estado === "SIN_DOCENCIA"
                  ? `<span class="bg-slate-200 text-slate-700 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${tooltip}">Sin docencia</span>`
                  : `<span class="bg-slate-200 text-slate-700 text-[10px] font-bold px-2 py-0.5 rounded-full cursor-help" title="${tooltip}">${p.estado}</span>`)))));

      const badgeTutorFP = p.tutorFP
        ? '<span class="bg-indigo-100 text-indigo-800 text-[10px] font-bold px-1.5 py-0.5 rounded-full">Sí</span>'
        : '<span class="text-slate-400 text-xs font-semibold">No</span>';

      const badgeEquipoDir = p.equipoDirectivo
        ? '<span class="bg-purple-100 text-purple-800 text-[10px] font-bold px-1.5 py-0.5 rounded-full">Sí</span>'
        : '<span class="text-slate-400 text-xs font-semibold">No</span>';

      const esp = p.esperadas || null;
      const clsVal = (actual, esperado) => {
        if (!esp || esperado === null || esperado === undefined) return "text-slate-600 font-medium";
        const a = Number(actual) || 0;
        const e = Number(esperado) || 0;
        if (Math.abs(a - e) < 0.01) return "text-emerald-600 font-bold";
        return a < e ? "text-rose-600 font-bold" : "text-purple-600 font-bold";
      };
      const titleVal = (esperado) => (esp && esperado !== null && esperado !== undefined ? `title="Esperado: ${esperado}h"` : "");

      const autHtml = p.otras > 0
        ? `${p.autorizadas}h <span class="text-[10px] text-purple-600 font-bold" title="Otras complementarias">(+${p.otras}h)</span>`
        : `${p.autorizadas}h`;

      let deltaPerm = "";
      if (p.deltaPresencia !== undefined && p.deltaPresencia !== 0) {
        const sign = p.deltaPresencia > 0 ? "+" : "";
        const clr = p.deltaPresencia > 0 ? "text-purple-600" : "text-emerald-600";
        deltaPerm = `<span class="${clr} font-bold text-[10px]">(${sign}${p.deltaPresencia})</span>`;
      }

      tr.innerHTML = `
        <td class="py-2 px-2.5">
          <div class="font-bold text-slate-900">${p.abreviatura}</div>
          <div class="text-[11px] text-slate-500 truncate max-w-[175px]" title="${p.nombreCompleto}">${p.nombreCompleto}</div>
        </td>
        <td class="py-2 px-2 text-slate-600 text-[11px]">
          <div class="truncate max-w-[155px]" title="${p.departamento}">${p.departamento}</div>
        </td>
        <td class="py-2 px-1.5 text-center">${badgeTutorFP}</td>
        <td class="py-2 px-1.5 text-center">${badgeEquipoDir}</td>
        <td class="py-2 px-1.5 text-center ${clsVal(p.guardias, esp && esp.guardias)}" ${titleVal(esp && esp.guardias)}>${p.guardias}h</td>
        <td class="py-2 px-1.5 text-center ${clsVal(p.atencionFamilias, esp && esp.atencion_familias)}" ${titleVal(esp && esp.atencion_familias)}>${p.atencionFamilias}h</td>
        <td class="py-2 px-1.5 text-center ${clsVal(p.reunionDepartamento, esp && esp.reunion_dpto)}" ${titleVal(esp && esp.reunion_dpto)}>${p.reunionDepartamento}h</td>
        <td class="py-2 px-1.5 text-center ${clsVal(p.autorizadas, esp && esp.autorizadas)}" ${titleVal(esp && esp.autorizadas)}>${autHtml}</td>
        <td class="py-2 px-1.5 text-center ${clsVal(p.totalComplementarias, esp && esp.total_complementarias)}" ${titleVal(esp && esp.total_complementarias)}>${p.totalComplementarias}h</td>
        <td class="py-2 px-1.5 text-center font-bold text-slate-800">${p.lectivas}h</td>
        <td class="py-2 px-1.5 text-center ${clsVal(p.totalPresencia, esp && esp.permanencia)}" ${titleVal(esp && esp.permanencia)}>${p.totalPresencia}h ${deltaPerm}</td>
        <td class="py-2 px-2 text-center">${badgeEstado}</td>
        <td class="py-2 px-2 text-center">
          <button onclick="saltarAHorario('profesor', '${p.id}')" class="text-indigo-600 hover:text-indigo-800 font-semibold text-xs" title="Ver horario">
            <i class="fa-solid fa-eye mr-1"></i> Ver
          </button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  }
}

function renderizarTablasCantidad() {
  filtrarTablaCantidad();
}

// =============================================================================
// 3. CONSULTAS DE CALIDAD
// =============================================================================

let consultaCalidadSeleccionada = null;

async function cargarCalidad() {
  try {
    let url = `/api/auditoria/calidad?version=${encodeURIComponent(versionActiva)}`;
    if (versionComparar && versionComparar !== "ninguna") {
      url += `&comparar_con=${encodeURIComponent(versionComparar)}`;
    }
    const res = await fetch(url);
    datosCalidad = await res.json();

    const consultas = (datosCalidad && (datosCalidad.consultasGrupos || datosCalidad.consultas)) || [];
    const totalConsultas = consultas.length;
    const consultasConAlerta = consultas.filter(c => c.totalAfectados > 0).length;
    const totalEntidadesAfectadas = consultas.reduce((acc, c) => acc + (c.totalAfectados || 0), 0);

    // Actualizar contadores de cabecera
    const bTotal = document.getElementById("badgeCalidadTotalConsultas");
    if (bTotal) bTotal.textContent = totalConsultas;

    const bAlert = document.getElementById("badgeCalidadConsultasAlert");
    if (bAlert) bAlert.textContent = consultasConAlerta;

    const bAfec = document.getElementById("badgeCalidadAfectados");
    if (bAfec) bAfec.textContent = `${totalEntidadesAfectadas} grupos`;

    // Badge en pestaña superior
    const badgeTab = document.getElementById("badgeCalidadTotal");
    if (badgeTab) badgeTab.textContent = totalEntidadesAfectadas;

    // Actualizar badge pestaña profesores si están los datos
    const consultasProf = (datosCalidad && datosCalidad.consultasProfesores) || [];
    const totalProfesAfectados = consultasProf.reduce((acc, c) => acc + (c.totalAfectados || 0), 0);
    const badgeProfTab = document.getElementById("badgeCalidadProfesTotal");
    if (badgeProfTab) badgeProfTab.textContent = totalProfesAfectados;

    renderizarCuadroMandoCalidad();

    if (consultaCalidadSeleccionada) {
      const existe = consultas.find(c => c.id === consultaCalidadSeleccionada);
      if (existe) {
        seleccionarConsultaCalidad(consultaCalidadSeleccionada, false);
      } else {
        cerrarDetalleConsulta();
      }
    }
  } catch (err) {
    console.error("Error al cargar calidad:", err);
  }
}

function renderizarCuadroMandoCalidad() {
  const grid = document.getElementById("gridConsultasCalidad");
  if (!grid) return;
  grid.innerHTML = "";

  const consultas = (datosCalidad && (datosCalidad.consultasGrupos || datosCalidad.consultas)) || [];
  if (consultas.length === 0) {
    grid.innerHTML = `
      <div class="col-span-full bg-white p-8 rounded-xl border border-slate-200 text-center text-slate-400">
        <i class="fa-solid fa-spinner fa-spin text-2xl text-indigo-500 mb-2"></i>
        <p class="font-bold text-slate-700 text-sm">Cargando consultas de calidad...</p>
      </div>
    `;
    return;
  }

  consultas.forEach(c => {
    const card = document.createElement("div");
    const esActiva = (consultaCalidadSeleccionada === c.id);
    const borderRing = esActiva ? "ring-2 ring-indigo-500 bg-indigo-50/40 border-indigo-300" : "bg-white border-slate-200 hover:border-indigo-300";

    card.className = `${borderRing} p-5 rounded-xl border shadow-sm hover:shadow-md transition-all cursor-pointer flex flex-col justify-between`;
    card.onclick = () => seleccionarConsultaCalidad(c.id);

    let badgeEstado;
    if (c.id === "grupos_distribucion_semi") {
      badgeEstado = `<span class="bg-indigo-100 text-indigo-800 text-xs font-extrabold px-2.5 py-1 rounded-full flex items-center">
           <i class="fa-solid fa-chart-pie mr-1.5 text-indigo-600"></i> ${c.totalAfectados} grupos (mín ${c.peorScore}%)
         </span>`;
    } else {
      badgeEstado = c.totalAfectados > 0
        ? `<span class="bg-amber-100 text-amber-800 text-xs font-extrabold px-2.5 py-1 rounded-full flex items-center">
             <i class="fa-solid fa-triangle-exclamation mr-1.5 text-amber-600"></i> ${c.totalAfectados} grupos
           </span>`
        : `<span class="bg-emerald-100 text-emerald-800 text-xs font-extrabold px-2.5 py-1 rounded-full flex items-center">
             <i class="fa-solid fa-check mr-1.5 text-emerald-600"></i> 0 incidencias (Correcto)
           </span>`;
    }

    card.innerHTML = `
      <div>
        <div class="flex items-center justify-between mb-3">
          <span class="text-[10px] font-extrabold tracking-wider uppercase px-2 py-0.5 rounded bg-indigo-100 text-indigo-700">
            ${c.categoria || 'Grupos'}
          </span>
          <div class="w-8 h-8 rounded-lg bg-indigo-100 text-indigo-700 flex items-center justify-center text-sm">
            <i class="${c.icono || 'fa-solid fa-clock-rotate-left'}"></i>
          </div>
        </div>

        <h4 class="text-sm font-bold text-slate-900 group-hover:text-indigo-600 transition-colors">
          ${c.nombre}
        </h4>

        <p class="text-xs text-slate-500 mt-1.5 leading-relaxed">
          ${c.descripcion}
        </p>
      </div>

      <div class="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between">
        ${badgeEstado}
        <span class="text-xs text-indigo-600 font-bold hover:text-indigo-800 flex items-center">
          ${esActiva ? 'Viendo detalle' : 'Ver detalle'} <i class="fa-solid fa-arrow-right ml-1 text-[10px]"></i>
        </span>
      </div>
    `;

    grid.appendChild(card);
  });
}

function seleccionarConsultaCalidad(id, doScroll = true) {
  consultaCalidadSeleccionada = id;
  const consultas = (datosCalidad && (datosCalidad.consultasGrupos || datosCalidad.consultas)) || [];
  const c = consultas.find(item => item.id === id);
  if (!c) return;

  renderizarCuadroMandoCalidad();

  const contDetalle = document.getElementById("contenedorDetalleConsultaCalidad");
  if (!contDetalle) return;
  contDetalle.classList.remove("hidden");

  // Rellenar cabecera del detalle
  const elCat = document.getElementById("detalleConsultaCategoria");
  if (elCat) elCat.textContent = c.categoria || "Grupos";

  const elTit = document.getElementById("detalleConsultaTitulo");
  if (elTit) elTit.textContent = c.nombre;

  const elDesc = document.getElementById("detalleConsultaDesc");
  if (elDesc) elDesc.textContent = c.descripcion;

  const elBadge = document.getElementById("detalleConsultaBadgeAfectados");
  if (elBadge) {
    if (c.id === "grupos_distribucion_semi") {
      elBadge.className = "bg-indigo-100 text-indigo-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
      elBadge.textContent = `${c.totalAfectados} grupos semipresenciales (peor ${c.peorScore}% a mejor ${c.mejorScore}%)`;
    } else if (c.totalAfectados > 0) {
      elBadge.className = "bg-amber-100 text-amber-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
      elBadge.textContent = `${c.totalAfectados} ${c.tipoEntidad}s con descuadre`;
    } else {
      elBadge.className = "bg-emerald-100 text-emerald-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
      elBadge.textContent = `0 ${c.tipoEntidad}s - Todos cumplen`;
    }
  }

  // Limpiar filtros del detalle
  const inputBusq = document.getElementById("buscadorDetalleCalidad");
  if (inputBusq) inputBusq.value = "";
  const selectTurno = document.getElementById("filtroTurnoDetalleCalidad");
  if (selectTurno) selectTurno.value = "todos";
  const selectEtapa = document.getElementById("filtroEtapaDetalleCalidad");
  if (selectEtapa) selectEtapa.value = "todas";

  filtrarTablaDetalleConsulta();

  if (doScroll) {
    contDetalle.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

function cerrarDetalleConsulta() {
  consultaCalidadSeleccionada = null;
  const contDetalle = document.getElementById("contenedorDetalleConsultaCalidad");
  if (contDetalle) contDetalle.classList.add("hidden");
  renderizarCuadroMandoCalidad();
}

function filtrarTablaDetalleConsulta() {
  if (!datosCalidad || !consultaCalidadSeleccionada) return;
  const consultas = (datosCalidad && (datosCalidad.consultasGrupos || datosCalidad.consultas)) || [];
  const c = consultas.find(item => item.id === consultaCalidadSeleccionada);
  if (!c) return;

  const elBuscador = document.getElementById("buscadorDetalleCalidad");
  const texto = (elBuscador && elBuscador.value ? elBuscador.value : "").toLowerCase().trim();
  const elTurno = document.getElementById("filtroTurnoDetalleCalidad");
  const turnoFiltro = (elTurno && elTurno.value) ? elTurno.value : "todos";
  const elEtapa = document.getElementById("filtroEtapaDetalleCalidad");
  const etapaFiltro = (elEtapa && elEtapa.value) ? elEtapa.value : "todas";

  const filtrados = (c.elementos || []).filter(el => {
    // Filtro turno
    const matchTurno = (turnoFiltro === "todos") ? true : (el.turno === turnoFiltro);
    if (!matchTurno) return false;

    // Filtro etapa
    if (etapaFiltro !== "todas") {
      const niv = (el.nivel || "").toUpperCase();
      const eta = (el.etapa || "").toUpperCase();
      if (etapaFiltro === "ESO" && !niv.includes("ESO") && !eta.includes("ESO")) return false;
      if (etapaFiltro === "BACH" && !niv.includes("BAC") && !eta.includes("BAC")) return false;
      if (etapaFiltro === "FP") {
        const esFP = ["CFGM", "CFGS", "FPB", "CES", "GM", "GS", "FP"].some(k => niv.includes(k) || eta.includes(k));
        if (!esFP) return false;
      }
    }

    if (!texto) return true;

    // Búsqueda en varios campos
    const inAbrev = (el.abreviatura || "").toLowerCase().includes(texto);
    const inGrupo = (el.grupo || "").toLowerCase().includes(texto);
    const inNivel = (el.nivel || "").toLowerCase().includes(texto);
    const inCurso = (el.curso || "").toLowerCase().includes(texto);
    const inAulaRef = (el.aulaReferencia || "").toLowerCase().includes(texto);
    const inFallos = (el.fallos || []).some(f => (typeof f === "string" ? f : JSON.stringify(f)).toLowerCase().includes(texto));

    return inAbrev || inGrupo || inNivel || inCurso || inAulaRef || inFallos;
  });

  const tbody = document.getElementById("tbodyDetalleConsulta");
  if (!tbody) return;
  tbody.innerHTML = "";

  if (filtrados.length === 0) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td colspan="6" class="py-8 text-center text-slate-400">
        <i class="fa-solid fa-circle-check text-2xl text-emerald-500 mb-1"></i>
        <p class="font-bold text-slate-700 text-xs">No hay grupos que presenten incidencias con los filtros aplicados</p>
      </td>
    `;
    tbody.appendChild(tr);
    return;
  }

  filtrados.forEach(el => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-50 transition-colors";

    // Badge turno
    let badgeTurno = `<span class="bg-blue-100 text-blue-800 font-bold px-2.5 py-0.5 rounded-full text-[11px]">Mañana</span>`;
    if (el.turno === "tarde") {
      badgeTurno = `<span class="bg-purple-100 text-purple-800 font-bold px-2.5 py-0.5 rounded-full text-[11px]">Tarde</span>`;
    } else if (el.turno === "distancia" || el.turno === "semipresencial") {
      badgeTurno = `<span class="bg-amber-100 text-amber-800 font-bold px-2.5 py-0.5 rounded-full text-[11px]">Distancia</span>`;
    }

    // Badge nivel
    const badgeNivel = `<span class="bg-slate-100 text-slate-700 font-semibold px-2 py-0.5 rounded text-[11px]">${el.nivel || '-'}</span>`;

    // Icono según la consulta activa
    let iconFallo = "fa-solid fa-triangle-exclamation";
    if (consultaCalidadSeleccionada === "grupos_aula_referencia") {
      iconFallo = "fa-solid fa-location-dot";
    } else if (consultaCalidadSeleccionada === "grupos_alternancia") {
      iconFallo = "fa-solid fa-arrows-rotate";
    } else if (consultaCalidadSeleccionada === "materias_aulas") {
      iconFallo = "fa-solid fa-door-open";
    } else if (consultaCalidadSeleccionada === "tutorias_horario") {
      iconFallo = "fa-solid fa-clock";
    } else if (consultaCalidadSeleccionada === "grupos_distribucion_semi") {
      iconFallo = "fa-solid fa-chart-pie";
    }

    // Columna 4: Horas o Puntuación según consulta
    let colHorasHtml = "";
    if (consultaCalidadSeleccionada === "grupos_distribucion_semi") {
      const scoreVal = el.score !== undefined ? el.score : 0;
      const scoreBadge = scoreVal >= 70
        ? "bg-emerald-100 text-emerald-800 border-emerald-300"
        : (scoreVal >= 60 ? "bg-amber-100 text-amber-800 border-amber-300" : "bg-rose-100 text-rose-800 border-rose-300");
      colHorasHtml = `
        <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border ${scoreBadge}">
          <i class="fa-solid fa-scale-balanced mr-1"></i> ${scoreVal}%
        </div>
        <div class="text-[10px] text-slate-500 font-bold mt-1">${el.totalHoras}h (${el.horasManana}M / ${el.horasTarde}T)</div>
        <div class="text-[9px] text-slate-400 font-medium">Bal: ${el.balance}%</div>
      `;
    } else if (el.horasFuera !== undefined) {
      colHorasHtml = `
        <span class="font-bold text-slate-800 text-xs">${el.totalHoras}h</span>
        <div class="text-[10px] font-bold text-rose-600">${el.horasFuera}h fuera</div>
        <div class="text-[10px] text-emerald-600">${el.horasEnAulaRef}h en aula</div>
      `;
    } else if (el.horasManana !== undefined) {
      colHorasHtml = `
        <span class="font-bold text-slate-800 text-xs">${el.totalHoras}h</span>
        <div class="text-[10px] text-slate-400">${el.horasManana}h M / ${el.horasTarde}h T</div>
      `;
    } else {
      colHorasHtml = `
        <span class="font-bold text-slate-800 text-xs">${el.totalHoras}h</span>
        <div class="text-[10px] font-bold text-amber-600">${el.totalFallos || (el.fallos || []).length} materias</div>
      `;
    }

    // Pastillas diarias si es grupos_distribucion_semi
    let headerSemiHtml = "";
    if (consultaCalidadSeleccionada === "grupos_distribucion_semi" && el.diasManana && el.diasTarde) {
      const diasNombres = ["L", "M", "X", "J", "V"];
      const dayPills = diasNombres.map((dNom, idx) => {
        const m = el.diasManana[idx];
        const t = el.diasTarde[idx];
        const totD = m + t;
        const bgDay = totD === 0 ? "bg-slate-100 text-slate-400 border-slate-200" : "bg-indigo-50 text-indigo-900 border-indigo-200";
        return `<span class="px-2 py-0.5 rounded border text-[10px] font-mono inline-flex items-center space-x-1 ${bgDay}" title="${dNom}: ${m}h mañana, ${t}h tarde">
          <span class="font-bold">${dNom}:</span>
          <span>${m}M</span><span class="text-slate-300">|</span><span>${t}T</span>
        </span>`;
      }).join(" ");
      headerSemiHtml = `<div class="flex items-center space-x-1.5 mb-2 flex-wrap">${dayPills}</div>`;
    }

    // Lista de fallos (máx 48 overflow)
    const listaFallosHtml = el.fallos.map(f => {
      let liStyle = "text-rose-700 bg-rose-50/80 border-rose-200/60";
      let icStyle = "text-rose-500";
      if (consultaCalidadSeleccionada === "grupos_distribucion_semi") {
        if (f.startsWith("Distribución")) {
          liStyle = "text-indigo-900 bg-indigo-50/70 border-indigo-200/70 font-semibold";
          icStyle = "text-indigo-600";
        } else if (f.startsWith("Balance")) {
          liStyle = "text-slate-800 bg-slate-50 border-slate-200 font-medium";
          icStyle = "text-slate-500";
        } else if (f.startsWith("Reparto")) {
          liStyle = "text-slate-700 bg-slate-50/80 border-slate-200 font-normal";
          icStyle = "text-slate-400";
        }
      }
      return `
        <li class="${liStyle} border rounded px-2.5 py-1 text-[11px] flex items-start">
          <i class="${iconFallo} mr-1.5 mt-0.5 ${icStyle} flex-shrink-0"></i>
          <span>${f}</span>
        </li>
      `;
    }).join("");

    tr.innerHTML = `
      <td class="py-3 px-4">
        <div class="font-bold text-slate-900 text-xs">${el.abreviatura}</div>
        <div class="text-[11px] text-slate-500 truncate max-w-[240px]" title="${el.grupo}">${el.grupo}</div>
        <div class="text-[10px] text-slate-400 truncate max-w-[240px]" title="${el.curso}">${el.curso}</div>
        ${el.aulaReferencia ? `
          <div class="mt-1 inline-flex items-center text-[10px] font-bold text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-200/60">
            <i class="fa-solid fa-door-open mr-1"></i> Aula Ref: ${el.aulaReferencia}
          </div>
        ` : ''}
      </td>
      <td class="py-3 px-3 text-center">${badgeTurno}</td>
      <td class="py-3 px-3 text-center">${badgeNivel}</td>
      <td class="py-3 px-3 text-center">
        ${colHorasHtml}
      </td>
      <td class="py-3 px-4">
        ${headerSemiHtml}
        <ul class="space-y-1 max-h-48 overflow-y-auto pr-1">
          ${listaFallosHtml}
        </ul>
      </td>
      <td class="py-3 px-3 text-center">
        <button onclick="saltarAHorario('grupo', '${el.grupo}')" class="px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold rounded-lg text-xs transition-colors flex items-center justify-center space-x-1 mx-auto" title="Ver horario semanal en el Visor">
          <i class="fa-solid fa-calendar-days text-xs"></i>
          <span>Ver Horario</span>
        </button>
      </td>
    `;

    tbody.appendChild(tr);
  });
}

window.seleccionarConsultaCalidad = seleccionarConsultaCalidad;
window.cerrarDetalleConsulta = cerrarDetalleConsulta;
window.filtrarTablaDetalleConsulta = filtrarTablaDetalleConsulta;

// =============================================================================
// 3B. CONSULTAS DE CALIDAD PROFESORES
// =============================================================================

let consultaCalidadProfesSeleccionada = null;

async function cargarCalidadProfes() {
  try {
    let url = `/api/auditoria/calidad?version=${encodeURIComponent(versionActiva)}`;
    if (versionComparar && versionComparar !== "ninguna") {
      url += `&comparar_con=${encodeURIComponent(versionComparar)}`;
    }
    const res = await fetch(url);
    datosCalidad = await res.json();

    const consultasProfes = (datosCalidad && (datosCalidad.consultasProfesores || [])) || [];
    const totalConsultas = consultasProfes.length;
    const consultasConAlerta = consultasProfes.filter(c => c.totalAfectados > 0).length;
    const totalEntidadesAfectadas = consultasProfes.reduce((acc, c) => acc + (c.totalAfectados || 0), 0);

    // Actualizar contadores de cabecera de Profesores
    const bTotal = document.getElementById("badgeCalidadProfesTotalConsultas");
    if (bTotal) bTotal.textContent = totalConsultas;

    const bAlert = document.getElementById("badgeCalidadProfesAlert");
    if (bAlert) bAlert.textContent = consultasConAlerta;

    const bAfec = document.getElementById("badgeCalidadProfesAfectados");
    if (bAfec) bAfec.textContent = `${totalEntidadesAfectadas} profesores`;

    // Badge en pestaña superior de Profesores
    const badgeTabProfes = document.getElementById("badgeCalidadProfesTotal");
    if (badgeTabProfes) badgeTabProfes.textContent = totalEntidadesAfectadas;

    renderizarCuadroMandoCalidadProfes();

    if (!consultaCalidadProfesSeleccionada && consultasProfes.length > 0) {
      seleccionarConsultaCalidadProfes(consultasProfes[0].id, false);
    } else if (consultaCalidadProfesSeleccionada) {
      const existe = consultasProfes.find(c => c.id === consultaCalidadProfesSeleccionada);
      if (existe) {
        seleccionarConsultaCalidadProfes(consultaCalidadProfesSeleccionada, false);
      } else {
        cerrarDetalleConsultaProfes();
      }
    }
  } catch (err) {
    console.error("Error al cargar calidad de profesores:", err);
  }
}

function renderizarCuadroMandoCalidadProfes() {
  const grid = document.getElementById("gridConsultasCalidadProfes");
  if (!grid) return;
  grid.innerHTML = "";

  const consultas = (datosCalidad && (datosCalidad.consultasProfesores || [])) || [];
  if (consultas.length === 0) {
    grid.innerHTML = `
      <div class="col-span-full bg-white p-8 rounded-xl border border-slate-200 text-center text-slate-400">
        <i class="fa-solid fa-spinner fa-spin text-2xl text-indigo-500 mb-2"></i>
        <p class="font-bold text-slate-700 text-sm">Cargando consultas de profesores...</p>
      </div>
    `;
    return;
  }

  consultas.forEach(c => {
    const card = document.createElement("div");
    const esActiva = (consultaCalidadProfesSeleccionada === c.id);
    const borderRing = esActiva ? "ring-2 ring-indigo-500 bg-indigo-50/40 border-indigo-300" : "bg-white border-slate-200 hover:border-indigo-300";

    card.className = `${borderRing} p-5 rounded-xl border shadow-sm hover:shadow-md transition-all cursor-pointer flex flex-col justify-between`;
    card.onclick = () => seleccionarConsultaCalidadProfes(c.id);

    let badgeEstado = "";
    if (c.id === "profesores_compensacion_guardias") {
      badgeEstado = c.totalAfectados > 0
        ? `<span class="bg-amber-100 text-amber-800 text-xs font-extrabold px-2.5 py-1 rounded-full flex items-center">
             <i class="fa-solid fa-triangle-exclamation mr-1.5 text-amber-600"></i> ${c.totalAfectados} sin compensar
           </span>`
        : `<span class="bg-emerald-100 text-emerald-800 text-xs font-extrabold px-2.5 py-1 rounded-full flex items-center">
             <i class="fa-solid fa-check mr-1.5 text-emerald-600"></i> ${c.elementos ? c.elementos.length : 0} evaluados (100% compensados)
           </span>`;
    } else {
      badgeEstado = c.totalAfectados > 0
        ? `<span class="bg-amber-100 text-amber-800 text-xs font-extrabold px-2.5 py-1 rounded-full flex items-center">
             <i class="fa-solid fa-triangle-exclamation mr-1.5 text-amber-600"></i> ${c.totalAfectados} profesores
           </span>`
        : `<span class="bg-emerald-100 text-emerald-800 text-xs font-extrabold px-2.5 py-1 rounded-full flex items-center">
             <i class="fa-solid fa-check mr-1.5 text-emerald-600"></i> 0 incidencias (Correcto)
           </span>`;
    }

    card.innerHTML = `
      <div>
        <div class="flex items-center justify-between mb-3">
          <span class="text-[10px] font-extrabold tracking-wider uppercase px-2 py-0.5 rounded bg-indigo-100 text-indigo-700">
            ${c.categoria || 'Profesores'}
          </span>
          <div class="w-8 h-8 rounded-lg bg-indigo-100 text-indigo-700 flex items-center justify-center text-sm">
            <i class="${c.icono || 'fa-solid fa-business-time'}"></i>
          </div>
        </div>

        <h4 class="text-sm font-bold text-slate-900 group-hover:text-indigo-600 transition-colors">
          ${c.nombre}
        </h4>

        <p class="text-xs text-slate-500 mt-1.5 leading-relaxed">
          ${c.descripcion}
        </p>
      </div>

      <div class="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between">
        ${badgeEstado}
        <span class="text-xs text-indigo-600 font-bold hover:text-indigo-800 flex items-center">
          ${esActiva ? 'Viendo detalle' : 'Ver detalle'} <i class="fa-solid fa-arrow-right ml-1 text-[10px]"></i>
        </span>
      </div>
    `;

    grid.appendChild(card);
  });
}

function seleccionarConsultaCalidadProfes(id, doScroll = true) {
  consultaCalidadProfesSeleccionada = id;
  const consultas = (datosCalidad && datosCalidad.consultasProfesores) || [];
  const c = consultas.find(item => item.id === id);
  if (!c) return;

  renderizarCuadroMandoCalidadProfes();

  const contDetalle = document.getElementById("contenedorDetalleConsultaCalidadProfes");
  if (!contDetalle) return;
  contDetalle.classList.remove("hidden");

  // Rellenar cabecera del detalle
  const elCat = document.getElementById("detalleConsultaProfesCategoria");
  if (elCat) elCat.textContent = c.categoria || "Profesores";

  const elTit = document.getElementById("detalleConsultaProfesTitulo");
  if (elTit) elTit.textContent = c.nombre;

  const elDesc = document.getElementById("detalleConsultaProfesDesc");
  if (elDesc) elDesc.textContent = c.descripcion;

  const elBadge = document.getElementById("detalleConsultaProfesBadgeAfectados");
  if (elBadge) {
    if (id === "profesores_compensacion_guardias") {
      if (c.totalAfectados > 0) {
        elBadge.className = "bg-amber-100 text-amber-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
        elBadge.textContent = `${c.totalAfectados} profesores sin compensar de ${c.elementos ? c.elementos.length : 0}`;
      } else {
        elBadge.className = "bg-emerald-100 text-emerald-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
        elBadge.textContent = `${c.elementos ? c.elementos.length : 0} profesores con sobrecarga (>=19h) - Todos compensados`;
      }
    } else if (id === "profesores_max_min_lectivas") {
      if (c.totalAfectados > 0) {
        elBadge.className = "bg-amber-100 text-amber-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
        elBadge.textContent = `${c.totalAfectados} profesores con descuadre de ${c.totalEvaluados || 178}`;
      } else {
        elBadge.className = "bg-emerald-100 text-emerald-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
        elBadge.textContent = `0 profesores con descuadre - 100% conformes (Máx 5h / Mín 2h)`;
      }
    } else if (id === "profesores_doble_turno") {
      if (c.totalAfectados > 0) {
        elBadge.className = "bg-amber-100 text-amber-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
        elBadge.textContent = `${c.totalAfectados} profesores con doble turno (${c.totalConClasesAmbosTurnos || 43} con clases mañana y tarde)`;
      } else {
        elBadge.className = "bg-emerald-100 text-emerald-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
        elBadge.textContent = `0 profesores - Horario único de mañana o tarde`;
      }
    } else {
      if (c.totalAfectados > 0) {
        elBadge.className = "bg-amber-100 text-amber-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
        elBadge.textContent = `${c.totalAfectados} profesores con descuadre`;
      } else {
        elBadge.className = "bg-emerald-100 text-emerald-800 text-xs font-extrabold px-3 py-0.5 rounded-full";
        elBadge.textContent = `0 profesores - Todos cumplen`;
      }
    }
  }

  // Dinamizar cabeceras de tabla según la consulta
  const trHead = document.getElementById("trHeadDetalleConsultaProfes");
  if (trHead) {
    if (id === "profesores_horario_incompatible") {
      trHead.innerHTML = `
        <th class="py-3 px-4">Profesor / Docente</th>
        <th class="py-3 px-3 text-center">Departamento</th>
        <th class="py-3 px-3 text-center">Salida (Última Sesión)</th>
        <th class="py-3 px-3 text-center">Entrada (Primera Sesión)</th>
        <th class="py-3 px-4">Descanso Resultante e Incompatibilidad</th>
        <th class="py-3 px-3 text-center">Acción</th>
      `;
    } else if (id === "profesores_guardias_mismo_dia") {
      trHead.innerHTML = `
        <th class="py-3 px-4">Profesor / Docente</th>
        <th class="py-3 px-3 text-center">Departamento</th>
        <th class="py-3 px-3 text-center">Días Afectados</th>
        <th class="py-3 px-3 text-center">Carga de Guardias</th>
        <th class="py-3 px-4">Desglose de Guardias por Día</th>
        <th class="py-3 px-3 text-center">Acción</th>
      `;
    } else if (id === "profesores_guardias_patio") {
      trHead.innerHTML = `
        <th class="py-3 px-4">Profesor / Docente</th>
        <th class="py-3 px-3 text-center">Departamento</th>
        <th class="py-3 px-3 text-center">Guardias Patio</th>
        <th class="py-3 px-3 text-center">Días Afectados</th>
        <th class="py-3 px-4">Detalle del Incumplimiento (Anterior - Patio - Posterior)</th>
        <th class="py-3 px-3 text-center">Acción</th>
      `;
    } else if (id === "profesores_compensacion_guardias") {
      trHead.innerHTML = `
        <th class="py-3 px-4">Profesor / Docente</th>
        <th class="py-3 px-3 text-center">Departamento</th>
        <th class="py-3 px-3 text-center">Horas Lectivas</th>
        <th class="py-3 px-3 text-center">Guardias Asignadas</th>
        <th class="py-3 px-4">Compensación vs Estándar (3 guardias)</th>
        <th class="py-3 px-3 text-center">Acción</th>
      `;
    } else if (id === "profesores_max_min_lectivas") {
      trHead.innerHTML = `
        <th class="py-3 px-4">Profesor / Docente</th>
        <th class="py-3 px-3 text-center">Departamento</th>
        <th class="py-3 px-3 text-center">Horas Lectivas Totales</th>
        <th class="py-3 px-4 text-center">Distribución Semanal (L-V)</th>
        <th class="py-3 px-4">Diagnóstico (Máx 5h / Mín 2h)</th>
        <th class="py-3 px-3 text-center">Acción</th>
      `;
    } else if (id === "profesores_doble_turno") {
      trHead.innerHTML = `
        <th class="py-3 px-4">Profesor / Docente</th>
        <th class="py-3 px-3 text-center">Departamento</th>
        <th class="py-3 px-3 text-center">Días Doble Turno</th>
        <th class="py-3 px-3 text-center">Sesiones Mañana / Tarde</th>
        <th class="py-3 px-4">Detalle por Día (Mañana y Tarde)</th>
        <th class="py-3 px-3 text-center">Acción</th>
      `;
    } else {
      trHead.innerHTML = `
        <th class="py-3 px-4">Profesor / Docente</th>
        <th class="py-3 px-3 text-center">Departamento</th>
        <th class="py-3 px-3 text-center">Tratamiento RDD</th>
        <th class="py-3 px-3 text-center">Permanencia / Exceso</th>
        <th class="py-3 px-4">Huecos y Desglose de Jornada por Día</th>
        <th class="py-3 px-3 text-center">Acción</th>
      `;
    }
  }

  // Poblar select según la consulta activa
  const selectDpto = document.getElementById("filtroDptoDetalleCalidadProfes");
  const selectTipoGuardia = document.getElementById("filtroTipoGuardiaDetalleCalidadProfes");
  const inputBusq = document.getElementById("buscadorDetalleCalidadProfes");

  if (id === "profesores_guardias_mismo_dia") {
    if (selectDpto) selectDpto.classList.add("hidden");
    if (selectTipoGuardia) {
      selectTipoGuardia.classList.remove("hidden");
      const valActual = selectTipoGuardia.value || "todos";

      // Obtener tipos de guardias y contar profesores afectados por cada tipo
      const tiposMap = new Map();
      let ordCount = 0;
      let edCount = 0;

      (c.elementos || []).forEach(el => {
        if (el.esEquipoDirectivo) edCount++;
        else ordCount++;

        const tiposDelProfe = new Set();
        (el.diasAfectados || []).forEach(d => {
          (d.guardias || []).forEach(g => {
            if (g.nombre) tiposDelProfe.add(g.nombre);
          });
        });
        tiposDelProfe.forEach(t => {
          tiposMap.set(t, (tiposMap.get(t) || 0) + 1);
        });
      });

      let opts = `<option value="todos">Todas las guardias (${c.elementos ? c.elementos.length : 0})</option>`;
      opts += `<option value="solo_ordinarias">Solo guardias ordinarias (${ordCount})</option>`;
      opts += `<option value="solo_equipo_directivo">Solo Equipo Directivo (${edCount})</option>`;

      const sortedTipos = Array.from(tiposMap.keys()).sort((a, b) => tiposMap.get(b) - tiposMap.get(a));
      if (sortedTipos.length > 0) {
        opts += `<optgroup label="Por tipo específico">`;
        sortedTipos.forEach(t => {
          opts += `<option value="${t}">${t} (${tiposMap.get(t)} prof.)</option>`;
        });
        opts += `</optgroup>`;
      }

      selectTipoGuardia.innerHTML = opts;
      selectTipoGuardia.value = (valActual && (valActual === "todos" || valActual === "solo_ordinarias" || valActual === "solo_equipo_directivo" || tiposMap.has(valActual))) ? valActual : "todos";
    }
    if (inputBusq) inputBusq.placeholder = "Buscar por profesor o tipo de guardia...";
  } else if (id === "profesores_guardias_patio") {
    if (selectDpto) selectDpto.classList.add("hidden");
    if (selectTipoGuardia) {
      selectTipoGuardia.classList.remove("hidden");
      const valActual = selectTipoGuardia.value || "todos";

      const tiposMap = new Map();
      (c.elementos || []).forEach(el => {
        (el.tiposGuardiaPatio || []).forEach(t => {
          tiposMap.set(t, (tiposMap.get(t) || 0) + 1);
        });
      });

      let opts = `<option value="todos">Todas las guardias de patio (${c.elementos ? c.elementos.length : 0})</option>`;
      const sortedTipos = Array.from(tiposMap.keys()).sort((a, b) => tiposMap.get(b) - tiposMap.get(a));
      sortedTipos.forEach(t => {
        opts += `<option value="${t}">${t} (${tiposMap.get(t)} prof.)</option>`;
      });

      selectTipoGuardia.innerHTML = opts;
      selectTipoGuardia.value = (valActual && (valActual === "todos" || tiposMap.has(valActual))) ? valActual : "todos";
    }
    if (inputBusq) inputBusq.placeholder = "Buscar por profesor o guardia de patio...";
  } else if (id === "profesores_compensacion_guardias") {
    if (selectDpto) selectDpto.classList.add("hidden");
    if (selectTipoGuardia) {
      selectTipoGuardia.classList.remove("hidden");
      const valActual = selectTipoGuardia.value || "todos";
      let opts = `<option value="todos">Todos con sobrecarga (${c.elementos ? c.elementos.length : 0})</option>`;
      opts += `<option value="solo_descuadre">Solo sin compensar (${c.totalAfectados || 0})</option>`;
      opts += `<option value="solo_compensados">Solo compensados (${(c.elementos || []).filter(e => e.cumple).length})</option>`;
      selectTipoGuardia.innerHTML = opts;
      selectTipoGuardia.value = (valActual && ["todos", "solo_descuadre", "solo_compensados"].includes(valActual)) ? valActual : "todos";
    }
    if (inputBusq) inputBusq.placeholder = "Buscar por profesor o departamento...";
  } else if (id === "profesores_max_min_lectivas") {
    if (selectDpto) selectDpto.classList.add("hidden");
    if (selectTipoGuardia) {
      selectTipoGuardia.classList.remove("hidden");
      const valActual = selectTipoGuardia.value || "todos";
      let opts = `<option value="todos">Todos los incumplimientos (${c.elementos ? c.elementos.length : 0})</option>`;
      opts += `<option value="solo_exceso">Solo exceso (> 5h)</option>`;
      opts += `<option value="solo_defecto">Solo defecto (< 2h)</option>`;
      selectTipoGuardia.innerHTML = opts;
      selectTipoGuardia.value = (valActual && ["todos", "solo_exceso", "solo_defecto"].includes(valActual)) ? valActual : "todos";
    }
    if (inputBusq) inputBusq.placeholder = "Buscar por profesor o departamento...";
  } else if (id === "profesores_doble_turno") {
    if (selectDpto) selectDpto.classList.add("hidden");
    if (selectTipoGuardia) {
      selectTipoGuardia.classList.remove("hidden");
      const valActual = selectTipoGuardia.value || "todos";
      let opts = `<option value="todos">Todos con doble turno (${c.elementos ? c.elementos.length : 0} profesores)</option>`;
      opts += `<option value="sin_rdd">Excluyendo RDD y Tutorías FP (${c.totalSinContarRDDoTutoriaFP || 38} profesores)</option>`;
      opts += `<option value="solo_sin_rdd">Excluyendo solo RDD (${c.totalSinContarRDD || 51} profesores)</option>`;
      opts += `<option value="con_clases">Con clases en ambos turnos (${c.totalConClasesOrdinariasAmbosTurnos || 31} profesores)</option>`;
      opts += `<option value="mas_de_un_dia">2 o más días de doble turno (${(c.elementos || []).filter(e => e.totalDiasDobleTurno >= 2).length} profesores)</option>`;
      selectTipoGuardia.innerHTML = opts;
      selectTipoGuardia.value = (valActual && ["todos", "sin_rdd", "solo_sin_rdd", "con_clases", "mas_de_un_dia"].includes(valActual)) ? valActual : "todos";
    }
    if (inputBusq) inputBusq.placeholder = "Buscar por profesor o departamento...";
  } else {
    if (selectTipoGuardia) selectTipoGuardia.classList.add("hidden");
    if (selectDpto) {
      selectDpto.classList.remove("hidden");
      const valActual = selectDpto.value || "todos";
      const dptosSet = new Set();
      (c.elementos || []).forEach(el => {
        if (el.departamento) dptosSet.add(el.departamento);
      });
      const dptosArr = Array.from(dptosSet).sort();
      let opts = '<option value="todos">Todos los departamentos</option>';
      dptosArr.forEach(d => {
        opts += `<option value="${d}">${d}</option>`;
      });
      selectDpto.innerHTML = opts;
      selectDpto.value = dptosSet.has(valActual) ? valActual : "todos";
    }
    if (inputBusq) inputBusq.placeholder = "Buscar por profesor o departamento...";
  }

  // Limpiar buscador
  if (inputBusq) inputBusq.value = "";

  filtrarTablaDetalleConsultaProfes();

  if (doScroll) {
    contDetalle.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

function cerrarDetalleConsultaProfes() {
  consultaCalidadProfesSeleccionada = null;
  const contDetalle = document.getElementById("contenedorDetalleConsultaCalidadProfes");
  if (contDetalle) contDetalle.classList.add("hidden");
  renderizarCuadroMandoCalidadProfes();
}

function filtrarTablaDetalleConsultaProfes() {
  if (!datosCalidad || !consultaCalidadProfesSeleccionada) return;
  const consultas = (datosCalidad && datosCalidad.consultasProfesores) || [];
  const c = consultas.find(item => item.id === consultaCalidadProfesSeleccionada);
  if (!c) return;

  const elBuscador = document.getElementById("buscadorDetalleCalidadProfes");
  const texto = (elBuscador && elBuscador.value ? elBuscador.value : "").toLowerCase().trim();
  const elDpto = document.getElementById("filtroDptoDetalleCalidadProfes");
  const dptoFiltro = (elDpto && elDpto.value) ? elDpto.value : "todos";
  const elTipoGuardia = document.getElementById("filtroTipoGuardiaDetalleCalidadProfes");
  const tipoGuardiaFiltro = (elTipoGuardia && elTipoGuardia.value) ? elTipoGuardia.value : "todos";

  let itemsAProcesar = c.elementos || [];
  if (consultaCalidadProfesSeleccionada === "profesores_doble_turno") {
    itemsAProcesar = itemsAProcesar.map(el => {
      let diasVisibles = (el.diasAfectados || []);
      if (tipoGuardiaFiltro === "sin_rdd") {
        // Excluye RDD y Tutorías FP de 14h a 15h
        diasVisibles = diasVisibles.filter(d => !d.esSoloRDDoTutoriaFP);
      } else if (tipoGuardiaFiltro === "solo_sin_rdd") {
        // Excluye exclusivamente RDD de los lunes
        diasVisibles = diasVisibles.filter(d => !d.esSoloRDD);
      } else if (tipoGuardiaFiltro === "con_clases") {
        diasVisibles = diasVisibles.filter(d => d.tieneClasesOrdinariasAmbosTurnos || d.tieneClasesAmbosTurnos);
      }
      return {
        ...el,
        _diasVisibles: diasVisibles,
        _omitidosRDD: (el.diasAfectados || []).filter(d => d.esSoloRDD).length,
        _omitidosTutoriaFP: (el.diasAfectados || []).filter(d => d.esSoloTutoriaFP).length,
        _omitidosRDDoTutoria: (el.diasAfectados || []).filter(d => d.esSoloRDDoTutoriaFP).length,
        _omitidosSinClases: (el.diasAfectados || []).filter(d => !d.tieneClasesAmbosTurnos).length
      };
    });
  }

  const filtrados = itemsAProcesar.filter(el => {
    if (consultaCalidadProfesSeleccionada === "profesores_guardias_mismo_dia") {
      if (tipoGuardiaFiltro !== "todos") {
        if (tipoGuardiaFiltro === "solo_ordinarias") {
          if (el.esEquipoDirectivo) return false;
        } else if (tipoGuardiaFiltro === "solo_equipo_directivo") {
          if (!el.esEquipoDirectivo) return false;
        } else {
          const tieneTipo = (el.diasAfectados || []).some(d =>
            (d.guardias || []).some(g => (g.nombre || "").toLowerCase() === tipoGuardiaFiltro.toLowerCase())
          );
          if (!tieneTipo) return false;
        }
      }
    } else if (consultaCalidadProfesSeleccionada === "profesores_guardias_patio") {
      if (tipoGuardiaFiltro !== "todos") {
        const tieneTipo = (el.tiposGuardiaPatio || []).some(t => t.toLowerCase() === tipoGuardiaFiltro.toLowerCase()) ||
                          (el.diasAfectados || []).some(d => (d.nombreGuardia || "").toLowerCase() === tipoGuardiaFiltro.toLowerCase());
        if (!tieneTipo) return false;
      }
    } else if (consultaCalidadProfesSeleccionada === "profesores_compensacion_guardias") {
      if (tipoGuardiaFiltro !== "todos") {
        if (tipoGuardiaFiltro === "solo_descuadre" && el.cumple) return false;
        if (tipoGuardiaFiltro === "solo_compensados" && !el.cumple) return false;
      }
    } else if (consultaCalidadProfesSeleccionada === "profesores_max_min_lectivas") {
      if (tipoGuardiaFiltro !== "todos") {
        if (tipoGuardiaFiltro === "solo_exceso" && el.tipoInfraccion === "DEFECTO") return false;
        if (tipoGuardiaFiltro === "solo_defecto" && el.tipoInfraccion === "EXCESO") return false;
      }
    } else if (consultaCalidadProfesSeleccionada === "profesores_doble_turno") {
      if (tipoGuardiaFiltro !== "todos") {
        if (tipoGuardiaFiltro === "sin_rdd" && (!el._diasVisibles || el._diasVisibles.length === 0)) return false;
        if (tipoGuardiaFiltro === "solo_sin_rdd" && (!el._diasVisibles || el._diasVisibles.length === 0)) return false;
        if (tipoGuardiaFiltro === "con_clases" && (!el._diasVisibles || el._diasVisibles.length === 0)) return false;
        if (tipoGuardiaFiltro === "mas_de_un_dia" && el.totalDiasDobleTurno < 2) return false;
      }
    } else {
      if (dptoFiltro !== "todos" && el.departamento !== dptoFiltro) return false;
    }

    if (!texto) return true;

    const inAbrev = (el.abreviatura || "").toLowerCase().includes(texto);
    const inNom = (el.nombre || "").toLowerCase().includes(texto);
    const inDpto = (el.departamento || "").toLowerCase().includes(texto);
    const inFallos = (el.fallos || []).some(f => (typeof f === "string" ? f : JSON.stringify(f)).toLowerCase().includes(texto));
    const inTipos = (el.tiposGuardia || el.tiposGuardiaPatio || []).some(t => t.toLowerCase().includes(texto));

    return inAbrev || inNom || inDpto || inFallos || inTipos;
  });

  // Reordenar en modo sin_rdd y con_clases por días visibles desc
  if (consultaCalidadProfesSeleccionada === "profesores_doble_turno") {
    if (tipoGuardiaFiltro === "sin_rdd" || tipoGuardiaFiltro === "solo_sin_rdd") {
      filtrados.sort((a, b) => (b._diasVisibles.length - a._diasVisibles.length) || (b.totalSesionesManana + b.totalSesionesTarde) - (a.totalSesionesManana + a.totalSesionesTarde) || a.abreviatura.localeCompare(b.abreviatura));
    } else if (tipoGuardiaFiltro === "con_clases") {
      filtrados.sort((a, b) => (b._diasVisibles.length - a._diasVisibles.length) || (b.totalClasesManana + b.totalClasesTarde) - (a.totalClasesManana + a.totalClasesTarde) || a.abreviatura.localeCompare(b.abreviatura));
    }
  }

  // Actualizar dinámicamente el badge de la cabecera de la consulta
  const elBadge = document.getElementById("detalleConsultaProfesBadgeAfectados");
  if (elBadge) {
    if (consultaCalidadProfesSeleccionada === "profesores_doble_turno") {
      if (tipoGuardiaFiltro === "sin_rdd") {
        elBadge.className = "bg-indigo-100 text-indigo-900 text-xs font-extrabold px-3 py-1 rounded-full border border-indigo-200 flex items-center";
        elBadge.innerHTML = `<i class="fa-solid fa-filter mr-1.5 text-indigo-600"></i> ${filtrados.length} profesores con doble turno (excluyendo RDD y Tutorías FP 14-15h) <span class="font-normal text-indigo-700 ml-1.5 text-[11px]">• 45 profesores y 43 jornadas de RDD/Tutoría excluidas</span>`;
      } else if (tipoGuardiaFiltro === "solo_sin_rdd") {
        elBadge.className = "bg-indigo-100 text-indigo-900 text-xs font-extrabold px-3 py-1 rounded-full border border-indigo-200 flex items-center";
        elBadge.innerHTML = `<i class="fa-solid fa-filter mr-1.5 text-indigo-600"></i> ${filtrados.length} profesores con doble turno (excluyendo solo RDD 14:05h) <span class="font-normal text-indigo-700 ml-1.5 text-[11px]">• 32 profesores y 29 jornadas RDD excluidas</span>`;
      } else if (tipoGuardiaFiltro === "con_clases") {
        elBadge.className = "bg-rose-100 text-rose-900 text-xs font-extrabold px-3 py-1 rounded-full border border-rose-200 flex items-center";
        elBadge.innerHTML = `<i class="fa-solid fa-chalkboard-user mr-1.5 text-rose-600"></i> ${filtrados.length} profesores con clases lectivas en ambos turnos (de ${c.totalAfectados || 83})`;
      } else if (tipoGuardiaFiltro === "mas_de_un_dia") {
        elBadge.className = "bg-purple-100 text-purple-900 text-xs font-extrabold px-3 py-1 rounded-full border border-purple-200 flex items-center";
        elBadge.innerHTML = `<i class="fa-solid fa-calendar-days mr-1.5 text-purple-600"></i> ${filtrados.length} profesores con 2 o más días de doble turno (de ${c.totalAfectados || 83})`;
      } else {
        elBadge.className = "bg-amber-100 text-amber-800 text-xs font-extrabold px-3 py-1 rounded-full border border-amber-200 flex items-center";
        elBadge.innerHTML = `<i class="fa-solid fa-cloud-sun mr-1.5 text-amber-600"></i> ${filtrados.length} profesores con doble turno (${c.totalConClasesAmbosTurnos || 43} con clases mañana y tarde)`;
      }
      if (texto) {
        elBadge.innerHTML += ` <span class="ml-1 text-slate-500 font-normal">| Buscando: "${texto}"</span>`;
      }
    } else if (consultaCalidadProfesSeleccionada === "profesores_max_min_lectivas") {
      elBadge.className = "bg-amber-100 text-amber-800 text-xs font-extrabold px-3 py-1 rounded-full flex items-center";
      elBadge.innerHTML = `<i class="fa-solid fa-gauge-high mr-1.5 text-amber-600"></i> ${filtrados.length} profesores con descuadre de ${c.totalEvaluados || 178}`;
    } else if (consultaCalidadProfesSeleccionada === "profesores_compensacion_guardias") {
      elBadge.className = filtrados.length > 0 && tipoGuardiaFiltro !== "solo_compensados" ? "bg-amber-100 text-amber-800 text-xs font-extrabold px-3 py-1 rounded-full" : "bg-emerald-100 text-emerald-800 text-xs font-extrabold px-3 py-1 rounded-full";
      elBadge.textContent = `${filtrados.length} profesores mostrados (${tipoGuardiaFiltro})`;
    } else {
      if (filtrados.length > 0) {
        elBadge.className = "bg-amber-100 text-amber-800 text-xs font-extrabold px-3 py-1 rounded-full";
        elBadge.textContent = `${filtrados.length} profesores con descuadre`;
      } else {
        elBadge.className = "bg-emerald-100 text-emerald-800 text-xs font-extrabold px-3 py-1 rounded-full";
        elBadge.textContent = `0 profesores - Todos cumplen`;
      }
    }
  }

  const tbody = document.getElementById("tbodyDetalleConsultaProfes");
  if (!tbody) return;
  tbody.innerHTML = "";

  if (filtrados.length === 0) {
    const tr = document.createElement("tr");
    const msgVacio = (consultaCalidadProfesSeleccionada === "profesores_horario_incompatible")
      ? "0 incidencias - Todos los profesores cumplen el descanso legal de 12h entre jornadas consecutivas"
      : (consultaCalidadProfesSeleccionada === "profesores_guardias_mismo_dia")
        ? "0 incidencias - Ningún profesor tiene más de una guardia el mismo día"
        : (consultaCalidadProfesSeleccionada === "profesores_guardias_patio")
          ? "0 incidencias - Todos los profesores con guardia de patio disponen de sesión contigua libre"
          : (consultaCalidadProfesSeleccionada === "profesores_compensacion_guardias")
            ? "No hay profesores con sobrecarga lectiva que incumplan la compensación de guardias"
            : (consultaCalidadProfesSeleccionada === "profesores_max_min_lectivas")
              ? "0 incidencias - Todos los profesores cumplen los límites diarios de clase (máx. 5h y mín. 2h para tiempo completo)"
              : (consultaCalidadProfesSeleccionada === "profesores_doble_turno")
                ? "0 incidencias - Ningún profesor tiene sesiones en mañana y tarde el mismo día con los filtros aplicados"
                : "No hay profesores que presenten incidencias con los filtros aplicados";
    tr.innerHTML = `
      <td colspan="6" class="py-8 text-center text-slate-400">
        <i class="fa-solid fa-circle-check text-2xl text-emerald-500 mb-1"></i>
        <p class="font-bold text-slate-700 text-xs">${msgVacio}</p>
      </td>
    `;
    tbody.appendChild(tr);
    return;
  }

  filtrados.forEach(el => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-50 transition-colors";

    if (consultaCalidadProfesSeleccionada === "profesores_horario_incompatible") {
      const trans = el.transiciones || [];
      const colSalidaHtml = trans.map(t => `
        <div class="mb-1.5 last:mb-0">
          <span class="bg-amber-100 text-amber-900 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center">
            <i class="fa-solid fa-arrow-right-from-bracket mr-1 text-amber-600"></i> ${t.diaSalidaNombre} ${t.horaSalidaInicio}-${t.horaSalidaFin}
          </span>
          <div class="text-[10px] text-slate-600 font-medium mt-0.5">${t.resumenSalida}</div>
        </div>
      `).join("");

      const colEntradaHtml = trans.map(t => `
        <div class="mb-1.5 last:mb-0">
          <span class="bg-indigo-100 text-indigo-900 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center">
            <i class="fa-solid fa-arrow-right-to-bracket mr-1 text-indigo-600"></i> ${t.diaEntradaNombre} ${t.horaEntradaInicio}-${t.horaEntradaFin}
          </span>
          <div class="text-[10px] text-slate-600 font-medium mt-0.5">${t.resumenEntrada}</div>
        </div>
      `).join("");

      const colDescansoHtml = trans.map(t => `
        <div class="mb-1.5 last:mb-0">
          <div class="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-black border bg-rose-50 text-rose-800 border-rose-300">
            <i class="fa-solid fa-moon mr-1 text-rose-600"></i> ${t.descansoTexto} descanso
          </div>
          <span class="text-[11px] font-bold text-rose-600 ml-1.5">(Déficit: ${t.deficitMinutos} min)</span>
          <div class="text-[11px] text-slate-600 mt-1 leading-snug">${t.texto}</div>
        </div>
      `).join("");

      tr.innerHTML = `
        <td class="py-3 px-4">
          <div class="font-bold text-slate-900 text-xs">${el.abreviatura} - ${el.nombre}</div>
          <div class="text-[10px] text-slate-400 mt-0.5">ID: ${el.id}</div>
        </td>
        <td class="py-3 px-3 text-center">
          <span class="bg-slate-100 text-slate-700 font-semibold px-2.5 py-1 rounded-md text-[11px] inline-block max-w-[140px] truncate" title="${el.departamento || '-'}">
            ${el.departamento || '-'}
          </span>
        </td>
        <td class="py-3 px-3 text-center">
          ${colSalidaHtml}
        </td>
        <td class="py-3 px-3 text-center">
          ${colEntradaHtml}
        </td>
        <td class="py-3 px-4">
          ${colDescansoHtml}
        </td>
        <td class="py-3 px-3 text-center">
          <button onclick="saltarAHorario('profesor', '${el.id}')" class="px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold rounded-lg text-xs transition-colors flex items-center justify-center space-x-1 mx-auto" title="Ver horario del profesor en el Visor">
            <i class="fa-solid fa-calendar-days text-xs"></i>
            <span>Ver Horario</span>
          </button>
        </td>
      `;
    } else if (consultaCalidadProfesSeleccionada === "profesores_guardias_mismo_dia") {
      const diasAf = el.diasAfectados || [];
      const colDiasHtml = `
        <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-amber-50 text-amber-900 border-amber-300">
          <i class="fa-solid fa-calendar-day mr-1 text-amber-600"></i> ${el.totalDiasMultiplesGuardias} día(s)
        </div>
        <div class="text-[10px] text-slate-500 font-medium mt-1">${diasAf.map(d => d.diaNombre).join(', ')}</div>
      `;

      const colCargaHtml = `
        <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-rose-50 text-rose-800 border-rose-300">
          <i class="fa-solid fa-shield-halved mr-1 text-rose-600"></i> Máx. ${el.maxGuardiasDia} guardias/día
        </div>
        <div class="text-[10px] text-slate-500 font-bold mt-1">${el.totalGuardiasSemana} guardias/semana</div>
      `;

      const pillsDias = diasAf.map(d => `
        <span class="px-2 py-0.5 rounded border text-[11px] font-mono inline-flex items-center space-x-1 bg-amber-50 text-amber-900 border-amber-300 font-bold" title="${d.texto}">
          <span class="font-extrabold">${d.diaNombre}:</span>
          <span>${d.totalGuardias} guardias</span>
        </span>
      `).join(" ");

      const fallosList = diasAf.map(d => `
        <li class="text-slate-700 bg-slate-50/80 border border-slate-200 rounded px-2.5 py-1 text-[11px] flex items-start">
          <i class="fa-solid fa-shield-halved mr-1.5 mt-0.5 text-amber-500 flex-shrink-0"></i>
          <div>
            <span class="font-bold text-slate-900 mr-1">${d.diaNombre}:</span>
            <span class="text-slate-600">${d.guardias.map(g => `<span class="bg-white border border-slate-200 px-1.5 py-0.5 rounded text-[10px] font-semibold text-slate-800 mr-1">${g.horaInicio} ${g.nombre}</span>`).join('')}</span>
          </div>
        </li>
      `).join("");

      tr.innerHTML = `
        <td class="py-3 px-4">
          <div class="font-bold text-slate-900 text-xs">${el.abreviatura} - ${el.nombre}</div>
          <div class="text-[10px] text-slate-400 mt-0.5">ID: ${el.id}</div>
        </td>
        <td class="py-3 px-3 text-center">
          <span class="bg-slate-100 text-slate-700 font-semibold px-2.5 py-1 rounded-md text-[11px] inline-block max-w-[140px] truncate" title="${el.departamento || '-'}">
            ${el.departamento || '-'}
          </span>
          ${el.esEquipoDirectivo ? `
            <div class="mt-1">
              <span class="bg-indigo-100 text-indigo-800 font-bold px-2 py-0.5 rounded text-[10px] inline-flex items-center" title="Guardias de Equipo Directivo">
                <i class="fa-solid fa-user-tie mr-1 text-indigo-600"></i> Equipo Directivo
              </span>
            </div>
          ` : ''}
        </td>
        <td class="py-3 px-3 text-center">
          ${colDiasHtml}
        </td>
        <td class="py-3 px-3 text-center">
          ${colCargaHtml}
        </td>
        <td class="py-3 px-4">
          <div class="flex items-center space-x-1.5 mb-2 flex-wrap gap-y-1">
            ${pillsDias}
          </div>
          <ul class="space-y-1 max-h-36 overflow-y-auto pr-1">
            ${fallosList}
          </ul>
        </td>
        <td class="py-3 px-3 text-center">
          <button onclick="saltarAHorario('profesor', '${el.id}')" class="px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold rounded-lg text-xs transition-colors flex items-center justify-center space-x-1 mx-auto" title="Ver horario del profesor en el Visor">
            <i class="fa-solid fa-calendar-days text-xs"></i>
            <span>Ver Horario</span>
          </button>
        </td>
      `;
    } else if (consultaCalidadProfesSeleccionada === "profesores_guardias_patio") {
      const diasAf = el.diasAfectados || [];
      const colPatioHtml = `
        <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-rose-50 text-rose-800 border-rose-300">
          <i class="fa-solid fa-mug-hot mr-1 text-rose-600"></i> ${el.totalInfracciones} sin compensación
        </div>
        <div class="text-[10px] text-slate-500 font-bold mt-1">${el.totalGuardiasPatio} guardia(s) patio/sem</div>
      `;

      const colDiasHtml = `
        <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-amber-50 text-amber-900 border-amber-300">
          <i class="fa-solid fa-calendar-day mr-1 text-amber-600"></i> ${el.diasNombres ? el.diasNombres.length : diasAf.length} día(s)
        </div>
        <div class="text-[10px] text-slate-500 font-medium mt-1">${(el.diasNombres || []).join(', ')}</div>
      `;

      const detallePatioHtml = diasAf.map(d => `
        <div class="p-2 rounded-lg border border-rose-200 bg-rose-50/40 mb-2 last:mb-0">
          <div class="flex items-center justify-between mb-1.5 flex-wrap gap-1">
            <span class="font-extrabold text-slate-900 text-xs flex items-center">
              <i class="fa-solid fa-calendar-day text-amber-600 mr-1.5"></i> ${d.diaNombre}
            </span>
            <span class="text-[10px] font-bold text-rose-700 bg-rose-100 border border-rose-300 px-2 py-0.5 rounded-full inline-flex items-center">
              <i class="fa-solid fa-triangle-exclamation mr-1 text-rose-600"></i> Ambas sesiones ocupadas
            </span>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-1.5 items-stretch text-[11px]">
            <div class="bg-amber-50/80 border border-amber-200 rounded p-1.5">
              <div class="text-[10px] font-bold text-amber-900 flex items-center justify-between">
                <span>Sesión Anterior</span>
                <span class="font-mono bg-amber-100 px-1 rounded">${d.horarioAnterior}</span>
              </div>
              <div class="text-slate-800 font-medium truncate mt-1 text-[11px]" title="${d.resumenAnterior}">${d.resumenAnterior}</div>
            </div>
            <div class="bg-indigo-50 border border-indigo-200 rounded p-1.5 text-center flex flex-col justify-center">
              <div class="text-[10px] font-black text-indigo-700 flex items-center justify-center space-x-1">
                <i class="fa-solid fa-mug-hot text-indigo-600"></i>
                <span>${d.nombreGuardia}</span>
              </div>
              <div class="font-mono text-indigo-900 font-extrabold text-[11px] mt-0.5">${d.horarioPatio}</div>
            </div>
            <div class="bg-amber-50/80 border border-amber-200 rounded p-1.5">
              <div class="text-[10px] font-bold text-amber-900 flex items-center justify-between">
                <span>Sesión Posterior</span>
                <span class="font-mono bg-amber-100 px-1 rounded">${d.horarioPosterior}</span>
              </div>
              <div class="text-slate-800 font-medium truncate mt-1 text-[11px]" title="${d.resumenPosterior}">${d.resumenPosterior}</div>
            </div>
          </div>
        </div>
      `).join("");

      tr.innerHTML = `
        <td class="py-3 px-4">
          <div class="font-bold text-slate-900 text-xs">${el.abreviatura} - ${el.nombre}</div>
          <div class="text-[10px] text-slate-400 mt-0.5">ID: ${el.id}</div>
        </td>
        <td class="py-3 px-3 text-center">
          <span class="bg-slate-100 text-slate-700 font-semibold px-2.5 py-1 rounded-md text-[11px] inline-block max-w-[140px] truncate" title="${el.departamento || '-'}">
            ${el.departamento || '-'}
          </span>
          <div class="mt-1">
            ${(el.tiposGuardiaPatio || []).map(t => `<span class="bg-indigo-50 text-indigo-700 border border-indigo-200 text-[10px] font-bold px-1.5 py-0.5 rounded mr-1">${t}</span>`).join('')}
          </div>
        </td>
        <td class="py-3 px-3 text-center">
          ${colPatioHtml}
        </td>
        <td class="py-3 px-3 text-center">
          ${colDiasHtml}
        </td>
        <td class="py-3 px-4">
          ${detallePatioHtml}
        </td>
        <td class="py-3 px-3 text-center">
          <button onclick="saltarAHorario('profesor', '${el.id}')" class="px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold rounded-lg text-xs transition-colors flex items-center justify-center space-x-1 mx-auto" title="Ver horario del profesor en el Visor">
            <i class="fa-solid fa-calendar-days text-xs"></i>
            <span>Ver Horario</span>
          </button>
        </td>
      `;
    } else if (consultaCalidadProfesSeleccionada === "profesores_compensacion_guardias") {
      const gsList = (el.guardiasDetalle || []).map(g => `
        <span class="bg-white border border-slate-200 px-2 py-0.5 rounded text-[11px] font-semibold text-slate-800 mr-1 inline-flex items-center">
          <i class="fa-solid fa-shield-halved text-[10px] text-indigo-500 mr-1"></i> ${g.diaNombre} (${g.nombre})
        </span>
      `).join("");

      let badgeCompHtml = "";
      if (el.tipoCompensacion === "FAVORABLE") {
        badgeCompHtml = `
          <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-indigo-50 text-indigo-800 border-indigo-300">
            <i class="fa-solid fa-arrow-down-wide-short mr-1 text-indigo-600"></i> ${el.estadoTexto}
          </div>
        `;
      } else if (el.tipoCompensacion === "EXACTA") {
        badgeCompHtml = `
          <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-emerald-50 text-emerald-800 border-emerald-300">
            <i class="fa-solid fa-check mr-1 text-emerald-600"></i> ${el.estadoTexto}
          </div>
        `;
      } else {
        badgeCompHtml = `
          <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-rose-50 text-rose-800 border-rose-300">
            <i class="fa-solid fa-triangle-exclamation mr-1 text-rose-600"></i> ${el.estadoTexto}
          </div>
        `;
      }

      tr.innerHTML = `
        <td class="py-3 px-4">
          <div class="font-bold text-slate-900 text-xs">${el.abreviatura} - ${el.nombre}</div>
          <div class="text-[10px] text-slate-400 mt-0.5">ID: ${el.id}</div>
        </td>
        <td class="py-3 px-3 text-center">
          <span class="bg-slate-100 text-slate-700 font-semibold px-2.5 py-1 rounded-md text-[11px] inline-block max-w-[140px] truncate" title="${el.departamento || '-'}">
            ${el.departamento || '-'}
          </span>
        </td>
        <td class="py-3 px-3 text-center">
          <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-indigo-50 text-indigo-900 border-indigo-300">
            <i class="fa-solid fa-chalkboard-user mr-1 text-indigo-600"></i> ${el.horasLectivas}h lectivas
          </div>
          <div class="text-[10px] text-indigo-700 font-bold mt-1">+${el.horasExceso}h sobrecarga</div>
        </td>
        <td class="py-3 px-3 text-center">
          <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-slate-100 text-slate-800 border-slate-300">
            <i class="fa-solid fa-shield-halved mr-1 text-slate-600"></i> ${el.guardiasAsignadas} guardia${el.guardiasAsignadas !== 1 ? 's' : ''}
          </div>
          <div class="text-[10px] text-slate-500 font-semibold mt-1">Máx. permitidas: ${el.guardiasMaximasPermitidas}</div>
        </td>
        <td class="py-3 px-4">
          <div class="flex items-center justify-between mb-1.5 flex-wrap gap-1">
            ${badgeCompHtml}
            <span class="text-[10px] font-bold text-slate-500">
              Estándar: ${el.guardiasEstandar}h &rarr; Reducción exigida: -${el.reduccionExigida}h
            </span>
          </div>
          <div class="text-[11px] text-slate-700 font-medium flex items-center flex-wrap gap-1 mt-1">
            <span class="text-slate-500 text-[10px] mr-1">Turnos asignados:</span>
            ${gsList.length > 0 ? gsList : '<span class="text-slate-400 italic">Sin guardias</span>'}
          </div>
          ${!el.cumple ? `
            <div class="mt-1.5 text-[11px] text-rose-700 font-bold bg-rose-50 border border-rose-200 rounded px-2 py-1 flex items-center">
              <i class="fa-solid fa-circle-exclamation mr-1.5 text-rose-600"></i>
              ${el.fallos[0]}
            </div>
          ` : ''}
        </td>
        <td class="py-3 px-3 text-center">
          <button onclick="saltarAHorario('profesor', '${el.id}')" class="px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold rounded-lg text-xs transition-colors flex items-center justify-center space-x-1 mx-auto" title="Ver horario del profesor en el Visor">
            <i class="fa-solid fa-calendar-days text-xs"></i>
            <span>Ver Horario</span>
          </button>
        </td>
      `;
    } else if (consultaCalidadProfesSeleccionada === "profesores_max_min_lectivas") {
      const diasSem = ["L", "M", "X", "J", "V"];
      const diasNombres = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"];
      const pillsHtml = diasSem.map((dAbr, idx) => {
        const nH = (el.horasPorDiaArray && el.horasPorDiaArray[idx] !== undefined)
          ? el.horasPorDiaArray[idx]
          : (el.distribucionDias ? el.distribucionDias[diasNombres[idx]] || 0 : 0);
        let pillColor = "bg-slate-50 text-slate-700 border-slate-200";
        if (nH > 5) {
          pillColor = "bg-rose-100 text-rose-800 border-rose-300 font-extrabold";
        } else if (nH === 1 && el.esCompleto) {
          pillColor = "bg-amber-100 text-amber-800 border-amber-300 font-extrabold";
        }
        return `
          <span class="px-2 py-1 rounded border text-[11px] font-mono inline-flex items-center space-x-1 ${pillColor}" title="${diasNombres[idx]}: ${nH}h lectivas">
            <span class="font-bold">${dAbr}:</span>
            <span>${nH}h</span>
          </span>
        `;
      }).join(" ");

      const fallosBadges = (el.fallos || []).map(f => {
        const isExc = f.includes("máximo");
        const icon = isExc ? "fa-arrow-up" : "fa-arrow-down";
        const color = isExc ? "bg-rose-50 text-rose-800 border-rose-200" : "bg-amber-50 text-amber-800 border-amber-200";
        return `
          <div class="text-[11px] font-bold ${color} border rounded px-2.5 py-1 mb-1 inline-flex items-center mr-1">
            <i class="fa-solid ${icon} mr-1.5"></i> ${f}
          </div>
        `;
      }).join("");

      tr.innerHTML = `
        <td class="py-3 px-4">
          <div class="font-bold text-slate-900 text-xs">${el.abreviatura} - ${el.nombre}</div>
          <div class="text-[10px] text-slate-400 mt-0.5">ID: ${el.id}</div>
        </td>
        <td class="py-3 px-3 text-center">
          <span class="bg-slate-100 text-slate-700 font-semibold px-2.5 py-1 rounded-md text-[11px] inline-block max-w-[140px] truncate" title="${el.departamento || '-'}">
            ${el.departamento || '-'}
          </span>
        </td>
        <td class="py-3 px-3 text-center">
          <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-indigo-50 text-indigo-900 border-indigo-300">
            <i class="fa-solid fa-chalkboard-user mr-1 text-indigo-600"></i> ${el.horasLectivas}h lectivas
          </div>
          <div class="text-[10px] text-slate-500 font-semibold mt-1">${el.esCompleto ? 'Tiempo completo' : 'Tiempo parcial'}</div>
        </td>
        <td class="py-3 px-4 text-center">
          <div class="flex items-center justify-center space-x-1.5 flex-wrap">
            ${pillsHtml}
          </div>
        </td>
        <td class="py-3 px-4">
          ${fallosBadges}
        </td>
        <td class="py-3 px-3 text-center">
          <button onclick="saltarAHorario('profesor', '${el.id}')" class="px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold rounded-lg text-xs transition-colors flex items-center justify-center space-x-1 mx-auto" title="Ver horario del profesor en el Visor">
            <i class="fa-solid fa-calendar-days text-xs"></i>
            <span>Ver Horario</span>
          </button>
        </td>
      `;
    } else if (consultaCalidadProfesSeleccionada === "profesores_doble_turno") {
      const diasAMostrar = el._diasVisibles || el.diasAfectados || [];
      const numDias = diasAMostrar.length;

      const sesM = diasAMostrar.reduce((acc, d) => acc + (d.sesionesManana || 0), 0);
      const sesT = diasAMostrar.reduce((acc, d) => acc + (d.sesionesTarde || 0), 0);
      const clsM = diasAMostrar.reduce((acc, d) => acc + (d.clasesManana || 0), 0);
      const clsT = diasAMostrar.reduce((acc, d) => acc + (d.clasesTarde || 0), 0);

      const diasBadges = diasAMostrar.map(d => {
        const badgeClases = d.tieneClasesOrdinariasAmbosTurnos
          ? `<span class="bg-rose-100 text-rose-800 text-[10px] font-extrabold px-2 py-0.5 rounded ml-1 border border-rose-200">Clases: ${d.clasesOrdinariasManana || d.clasesManana}M / ${d.clasesTarde}T</span>`
          : (d.tieneClasesAmbosTurnos && d.esSoloTutoriaFP
              ? `<span class="bg-indigo-100 text-indigo-800 text-[10px] font-bold px-2 py-0.5 rounded ml-1 border border-indigo-200">Tutoría FP + Clases Tarde</span>`
              : (d.esSoloRDD 
                  ? `<span class="bg-slate-100 text-slate-600 text-[10px] font-semibold px-2 py-0.5 rounded ml-1 border border-slate-200">Solo RDD (14:05)</span>` 
                  : (d.esSoloTutoriaFP 
                      ? `<span class="bg-indigo-100 text-indigo-800 text-[10px] font-bold px-2 py-0.5 rounded ml-1 border border-indigo-200">Solo Tutoría FP (14:05)</span>` 
                      : `<span class="bg-amber-100 text-amber-800 text-[10px] font-semibold px-2 py-0.5 rounded ml-1 border border-amber-200">Actividades mixtas</span>`)));

        return `
          <div class="p-2 rounded-lg border border-slate-200 bg-slate-50 mb-2 text-xs">
            <div class="flex items-center justify-between font-bold text-slate-800 mb-1.5">
              <span class="flex items-center space-x-1.5">
                <span class="px-2 py-0.5 bg-indigo-600 text-white rounded font-mono text-[11px] font-black">${d.diaNombre}</span>
                <span class="text-indigo-900 font-extrabold">${d.sesionesManana} ses. Mañana / ${d.sesionesTarde} ses. Tarde</span>
              </span>
              ${badgeClases}
            </div>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-2 mt-1 text-[11px]">
              <div class="bg-white p-2 rounded border border-amber-200">
                <span class="font-bold text-amber-800 flex items-center mb-1"><i class="fa-solid fa-sun mr-1 text-amber-500"></i> Mañana (${d.sesionesManana} ses., ${d.clasesManana} clases):</span>
                <div class="text-slate-600 space-y-0.5">
                  ${d.sesionesMananaDetalle.map(s => `<div><span class="font-mono font-bold text-slate-700">${s.horaInicio}</span> <span class="${s.tipo === 'CLASE' ? 'font-bold text-slate-900' : (s.tipo === 'TUTORIA_FP' ? 'font-bold text-indigo-700' : 'text-slate-600')}">${s.nombre}</span> <span class="text-[10px] text-slate-400">(${s.tipo})</span></div>`).join("")}
                </div>
              </div>
              <div class="bg-white p-2 rounded border border-purple-200">
                <span class="font-bold text-purple-800 flex items-center mb-1"><i class="fa-solid fa-moon mr-1 text-purple-500"></i> Tarde (${d.sesionesTarde} ses., ${d.clasesTarde} clases):</span>
                <div class="text-slate-600 space-y-0.5">
                  ${d.sesionesTardeDetalle.map(s => `<div><span class="font-mono font-bold text-slate-700">${s.horaInicio}</span> <span class="${s.tipo === 'CLASE' ? 'font-bold text-slate-900' : (s.tipo === 'TUTORIA_FP' ? 'font-bold text-indigo-700' : 'text-slate-600')}">${s.nombre}</span> <span class="text-[10px] text-slate-400">(${s.tipo})</span></div>`).join("")}
                </div>
              </div>
            </div>
          </div>
        `;
      }).join("");

      let avisoOmitidos = "";
      if (tipoGuardiaFiltro === "sin_rdd" && el._omitidosRDDoTutoria > 0) {
        const motivos = [];
        if (el._omitidosRDD > 0) motivos.push(`${el._omitidosRDD} de RDD (Lunes 14:05h)`);
        if (el._omitidosTutoriaFP > 0) motivos.push(`${el._omitidosTutoriaFP} de Tutoría FP (14:05h)`);
        avisoOmitidos = `
          <div class="text-[10px] text-indigo-700 bg-indigo-50 px-2.5 py-1 rounded-lg border border-indigo-200 mt-1 flex items-center font-medium">
            <i class="fa-solid fa-filter mr-1.5 text-indigo-500"></i> Excluida(s) ${el._omitidosRDDoTutoria} jornada(s): ${motivos.join(" y ")}
          </div>
        `;
      } else if (tipoGuardiaFiltro === "solo_sin_rdd" && el._omitidosRDD > 0) {
        avisoOmitidos = `
          <div class="text-[10px] text-indigo-700 bg-indigo-50 px-2.5 py-1 rounded-lg border border-indigo-200 mt-1 flex items-center font-medium">
            <i class="fa-solid fa-filter mr-1.5 text-indigo-500"></i> Excluida jornada de Lunes por ser solo RDD (14:05h)
          </div>
        `;
      } else if (tipoGuardiaFiltro === "con_clases" && el._omitidosSinClases > 0) {
        avisoOmitidos = `
          <div class="text-[10px] text-rose-700 bg-rose-50 px-2.5 py-1 rounded-lg border border-rose-200 mt-1 flex items-center font-medium">
            <i class="fa-solid fa-filter mr-1.5 text-rose-500"></i> Omitida(s) ${el._omitidosSinClases} jornada(s) sin docencia en ambos turnos
          </div>
        `;
      }

      let subtextoDias = "";
      if (tipoGuardiaFiltro === "sin_rdd" && el._omitidosRDDoTutoria > 0) {
        subtextoDias = `<div class="text-[10px] text-indigo-600 font-bold mt-1">(Excluido RDD/Tutoría FP)</div>`;
      } else if (tipoGuardiaFiltro === "solo_sin_rdd" && el._omitidosRDD > 0) {
        subtextoDias = `<div class="text-[10px] text-indigo-600 font-bold mt-1">(Excluido lunes RDD)</div>`;
      } else if (tipoGuardiaFiltro === "con_clases" && el._omitidosSinClases > 0) {
        subtextoDias = `<div class="text-[10px] text-rose-600 font-bold mt-1">(Solo con docencia)</div>`;
      }

      const tipoBadge = el.tieneClasesAmbosTurnos
        ? `<span class="px-2 py-0.5 bg-rose-100 text-rose-800 rounded-full font-bold text-[10px] border border-rose-200"><i class="fa-solid fa-chalkboard-user mr-1"></i> Clases mañana y tarde</span>`
        : (el.esSoloRDD
            ? `<span class="px-2 py-0.5 bg-slate-100 text-slate-700 rounded-full font-semibold text-[10px] border border-slate-200">Solo RDD (14:05)</span>`
            : `<span class="px-2 py-0.5 bg-amber-100 text-amber-800 rounded-full font-semibold text-[10px] border border-amber-200">Actividades mixtas</span>`);

      tr.innerHTML = `
        <td class="py-3 px-4">
          <div class="font-bold text-slate-900 text-xs">${el.abreviatura} - ${el.nombre}</div>
          <div class="text-[10px] text-slate-400 mt-0.5">ID: ${el.id}</div>
          <div class="mt-1">${tipoBadge}</div>
        </td>
        <td class="py-3 px-3 text-center">
          <span class="bg-slate-100 text-slate-700 font-semibold px-2.5 py-1 rounded-md text-[11px] inline-block max-w-[140px] truncate" title="${el.departamento || '-'}">
            ${el.departamento || '-'}
          </span>
          ${el.esEquipoDirectivo ? '<div class="mt-1"><span class="bg-purple-100 text-purple-800 text-[10px] font-black px-1.5 py-0.5 rounded">Equipo Directivo</span></div>' : ''}
        </td>
        <td class="py-3 px-3 text-center">
          <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-indigo-50 text-indigo-900 border-indigo-300">
            <i class="fa-solid fa-calendar-day mr-1 text-indigo-600"></i> ${numDias} ${numDias === 1 ? 'día' : 'días'}
          </div>
          ${subtextoDias}
        </td>
        <td class="py-3 px-3 text-center">
          <div class="text-xs font-black text-slate-800">
            <span class="text-amber-700"><i class="fa-solid fa-sun mr-0.5"></i> ${sesM}M</span> / 
            <span class="text-purple-700"><i class="fa-solid fa-moon mr-0.5"></i> ${sesT}T</span>
          </div>
          <div class="text-[10px] text-slate-500 font-semibold mt-0.5">
            (${clsM}M / ${clsT}T clases)
          </div>
        </td>
        <td class="py-3 px-4">
          ${diasBadges}
          ${avisoOmitidos}
        </td>
        <td class="py-3 px-3 text-center">
          <button onclick="saltarAHorario('profesor', '${el.id}')" class="px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold rounded-lg text-xs transition-colors flex items-center justify-center space-x-1 mx-auto" title="Ver horario del profesor en el Visor">
            <i class="fa-solid fa-calendar-days text-xs"></i>
            <span>Ver Horario</span>
          </button>
        </td>
      `;
    } else {
      // Badge RDD
      let badgeRddHtml = "";
      if (el.tipoRDD === "interna") {
        badgeRddHtml = `<span class="bg-indigo-100 text-indigo-800 font-bold px-2.5 py-1 rounded-md text-[11px] inline-flex items-center">
          <i class="fa-solid fa-arrows-to-dot mr-1 text-indigo-600"></i> RDD Interna (25h)
        </span>`;
      } else if (el.tipoRDD === "extremo") {
        badgeRddHtml = `<span class="bg-slate-100 text-slate-700 font-bold px-2.5 py-1 rounded-md text-[11px] inline-flex items-center">
          <i class="fa-solid fa-arrows-split-up-and-left mr-1 text-slate-500"></i> RDD Extremo (24h)
        </span>`;
      } else {
        badgeRddHtml = `<span class="bg-emerald-50 text-emerald-700 font-semibold px-2 py-0.5 rounded text-[11px]">Sin RDD (25h)</span>`;
      }

      // Columna Permanencia / Exceso
      const colPermHtml = `
        <div class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-black border bg-rose-50 text-rose-800 border-rose-300">
          <i class="fa-solid fa-clock mr-1"></i> ${el.permanencia}h / ${el.umbral}h
        </div>
        <div class="text-[11px] font-bold text-rose-600 mt-1">+${el.exceso}h exceso (${el.huecos}h huecos)</div>
        <div class="text-[10px] text-slate-400 font-medium">${el.horasLectivas}h lect + ${el.horasGuardias}h guar + ${el.horasComplementarias}h comp</div>
      `;

      // Pastillas diarias de desglose
      const dayPills = (el.diasDetalle || []).map(d => {
        const hasHueco = d.huecos > 0;
        const bgPill = hasHueco ? "bg-amber-50 text-amber-900 border-amber-300 font-bold" : "bg-slate-50 text-slate-700 border-slate-200";
        const iconHueco = hasHueco ? `<span class="text-rose-600 ml-1 font-extrabold" title="${d.huecos}h de hueco libre">(${d.huecos}h h.)</span>` : "";
        const infoPati = d.horaLibrePati ? `<span class="text-indigo-600 ml-1 font-semibold text-[10px]" title="Sesión de las ${d.horaLibrePati}h libre por guardia de patio">(Pati: ${d.horaLibrePati}h)</span>` : "";
        const tooltipPati = d.horaLibrePati ? ` [Libre por guardia de pati a las ${d.horaLibrePati}h]` : "";
        return `<span class="px-2 py-0.5 rounded border text-[11px] font-mono inline-flex items-center space-x-1 ${bgPill}" title="${d.diaNombre}: ${d.horas}h de permanencia [${d.horaInicio} - ${d.horaFin}]${d.huecos > 0 ? ' (' + d.huecos + 'h huecos)' : ''}${tooltipPati}">
          <span class="font-extrabold">${d.diaNombre}:</span>
          <span>${d.horas}h [${d.horaInicio}-${d.horaFin}]</span>
          ${iconHueco}
          ${infoPati}
        </span>`;
      }).join(" ");

      // Lista de fallos explicativos
      const fallosHtml = (el.fallos || []).map(f => `
        <li class="text-slate-700 bg-slate-50/80 border border-slate-200 rounded px-2.5 py-1 text-[11px] flex items-start">
          <i class="fa-solid fa-circle-exclamation mr-1.5 mt-0.5 text-amber-500 flex-shrink-0"></i>
          <span>${f}</span>
        </li>
      `).join("");

      tr.innerHTML = `
        <td class="py-3 px-4">
          <div class="font-bold text-slate-900 text-xs">${el.abreviatura} - ${el.nombre}</div>
          <div class="text-[10px] text-slate-400 mt-0.5">ID: ${el.id}</div>
        </td>
        <td class="py-3 px-3 text-center">
          <span class="bg-slate-100 text-slate-700 font-semibold px-2.5 py-1 rounded-md text-[11px] inline-block max-w-[140px] truncate" title="${el.departamento || '-'}">
            ${el.departamento || '-'}
          </span>
        </td>
        <td class="py-3 px-3 text-center">
          ${badgeRddHtml}
        </td>
        <td class="py-3 px-3 text-center">
          ${colPermHtml}
        </td>
        <td class="py-3 px-4">
          <div class="flex items-center space-x-1.5 mb-2 flex-wrap gap-y-1">
            ${dayPills}
          </div>
          <ul class="space-y-1 max-h-36 overflow-y-auto pr-1">
            ${fallosHtml}
          </ul>
        </td>
        <td class="py-3 px-3 text-center">
          <button onclick="saltarAHorario('profesor', '${el.id}')" class="px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold rounded-lg text-xs transition-colors flex items-center justify-center space-x-1 mx-auto" title="Ver horario del profesor en el Visor">
            <i class="fa-solid fa-calendar-days text-xs"></i>
            <span>Ver Horario</span>
          </button>
        </td>
      `;
    }

    tbody.appendChild(tr);
  });
}

window.seleccionarConsultaCalidadProfes = seleccionarConsultaCalidadProfes;
window.cerrarDetalleConsultaProfes = cerrarDetalleConsultaProfes;
window.filtrarTablaDetalleConsultaProfes = filtrarTablaDetalleConsultaProfes;

// =============================================================================
// 4. VISOR DE HORARIOS (REJILLA SEMANAL)
// =============================================================================

async function cargarEntidades() {
  try {
    const res = await fetch(`/api/entidades?version=${encodeURIComponent(versionActiva)}`);
    entidadesData = await res.json();
    actualizarSelectorEntidadesVisor();
  } catch (err) {
    console.error("Error al cargar entidades:", err);
  }
}

function cambiarTipoVisor(tipo, skipRecarga = false) {
  tipoVisorActual = tipo;
  ["profesor", "grupo", "aula"].forEach(t => {
    const btn = document.getElementById(`btnVisorTipo${t.charAt(0).toUpperCase() + t.slice(1)}`);
    if (t === tipo) {
      btn.className = "px-3 py-1.5 bg-indigo-600 text-white rounded-md shadow-sm";
    } else {
      btn.className = "px-3 py-1.5 text-slate-600 hover:text-slate-900 rounded-md";
    }
  });
  actualizarSelectorEntidadesVisor();
  if (!skipRecarga) {
    cargarHorarioRejilla();
  }
}

function actualizarSelectorEntidadesVisor() {
  const sel = document.getElementById("selectEntidadVisor");
  sel.innerHTML = "";

  const lista = tipoVisorActual === "profesor"
    ? entidadesData.profesores
    : (tipoVisorActual === "grupo" ? entidadesData.grupos : entidadesData.aulas);

  lista.forEach(item => {
    const opt = document.createElement("option");
    opt.value = item.id;
    opt.textContent = item.nombre;
    sel.appendChild(opt);
  });
}

let requestIdHorarioActual = 0;

async function cargarHorarioRejilla() {
  const sel = document.getElementById("selectEntidadVisor");
  const entidadId = sel ? sel.value : null;
  const opt = (sel.selectedOptions && sel.selectedOptions.length > 0) ? sel.selectedOptions[0] : null;
  const entidadTexto = (opt ? opt.textContent : "") || entidadId;
  document.getElementById("visorTituloEntidad").textContent = `Horario de: ${entidadTexto}`;

  const thisRequestId = ++requestIdHorarioActual;

  try {
    let url = `/api/horarios/${tipoVisorActual}/${encodeURIComponent(entidadId)}?version=${encodeURIComponent(versionActiva)}`;
    if (versionComparar && versionComparar !== "ninguna") {
      url += `&comparar_con=${encodeURIComponent(versionComparar)}`;
    }

    const res = await fetch(url);
    const data = await res.json();
    if (thisRequestId === requestIdHorarioActual) {
      renderizarRejillaSemanal(data);
    }
  } catch (err) {
    console.error("Error al cargar horario:", err);
  }
}

function renderizarRejillaSemanal(data) {
  const contenedor = document.getElementById("rejillaSemanal");
  contenedor.innerHTML = "";

  const dias = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"];

  // Cabecera
  const headerTime = document.createElement("div");
  headerTime.className = "bg-slate-200 text-slate-700 font-bold p-2 text-center text-xs";
  headerTime.textContent = "Hora";
  contenedor.appendChild(headerTime);

  dias.forEach(d => {
    const headerDia = document.createElement("div");
    headerDia.className = "bg-slate-200 text-slate-700 font-bold p-2 text-center text-xs";
    headerDia.textContent = d;
    contenedor.appendChild(headerDia);
  });

  // Tramos horarios (0 a 16)
  data.tramosHorarios.forEach(tramoInfo => {
    const idx = tramoInfo.indice;
    const esRecreo = tramoInfo.tipo === "recreo";
    const esTutoria = idx === 8;

    const colHora = document.createElement("div");
    colHora.className = `p-1.5 text-center text-[10px] font-bold flex flex-col justify-center border-b border-slate-200 ${esRecreo ? 'recreo-row' : (esTutoria ? 'bg-amber-50 text-amber-900' : 'bg-slate-100 text-slate-600')}`;
    colHora.innerHTML = `
      <span>${tramoInfo.horaEntrada.slice(0, 5)}</span>
      <span class="text-[9px] text-slate-400 font-normal">${tramoInfo.horaSalida.slice(0, 5)}</span>
      ${esRecreo ? '<span class="text-[8px] uppercase text-slate-500 font-bold">Recreo</span>' : ''}
      ${esTutoria ? '<span class="text-[8px] text-amber-700 font-bold">Tutoría</span>' : ''}
    `;
    contenedor.appendChild(colHora);

    for (let dia = 0; dia < 5; dia++) {
      const celda = document.createElement("div");
      celda.className = `timetable-cell border-b border-slate-200 flex flex-col justify-center ${esRecreo ? 'recreo-row' : ''}`;

      const acts = data.rejilla[dia] ? data.rejilla[dia][idx] || [] : [];

      const cambioKey = `${dia}_${idx}`;
      let badgeCambio = "";
      if (data.diferencial && data.diferencial.cambios[cambioKey]) {
        badgeCambio = '<span class="bg-amber-500 text-white text-[9px] px-1 py-0.2 rounded font-bold mb-1 shadow-xs animate-pulse">MODIFICADO</span>';
      }

      if (acts.length > 0) {
        celda.innerHTML = badgeCambio;
        acts.forEach(act => {
          const actCard = document.createElement("div");
          if (act.tipo === "clase") {
            actCard.className = "bg-blue-50 border border-blue-200 text-blue-900 rounded p-1 mb-0.5 shadow-2xs";
            actCard.innerHTML = `
              <div class="font-bold text-[11px] truncate">${act.materia}</div>
              <div class="text-[10px] text-blue-700 flex justify-between">
                <span>${act.aula || ''}</span>
                <span class="font-medium">${act.grupo || act.profesor || ''}</span>
              </div>
            `;
          } else if (act.tipo === "guardia") {
            actCard.className = "bg-amber-50 border border-amber-300 text-amber-900 rounded p-1 mb-0.5 shadow-2xs";
            actCard.innerHTML = `<div class="font-bold text-[11px]"><i class="fa-solid fa-shield text-amber-600 mr-1"></i>${act.nombre}</div>`;
          } else if (act.tipo === "reunion") {
            actCard.className = "bg-purple-50 border border-purple-200 text-purple-900 rounded p-1 mb-0.5 shadow-2xs";
            actCard.innerHTML = `<div class="font-bold text-[11px]"><i class="fa-solid fa-handshake text-purple-600 mr-1"></i>${act.nombre}</div>`;
          } else if (act.tipo === "complementaria") {
            actCard.className = "bg-emerald-50 border border-emerald-200 text-emerald-900 rounded p-1 mb-0.5 shadow-2xs";
            actCard.innerHTML = `<div class="font-bold text-[10px] truncate"><i class="fa-solid fa-briefcase text-emerald-600 mr-1"></i>${act.tarea}</div>`;
          }
          celda.appendChild(actCard);
        });
      } else {
        if (esRecreo) {
          celda.innerHTML = '<span class="text-[10px] text-slate-400 font-semibold">RECREO</span>';
        }
      }

      contenedor.appendChild(celda);
    }
  });
}

async function saltarAHorario(tipo, id) {
  // 1. Asegurar que los datos de entidades estén en memoria
  if (!entidadesData || !entidadesData.grupos || entidadesData.grupos.length === 0) {
    await cargarEntidades();
  }

  // 2. Cambiar a la pestaña de horarios sin disparar petición anticipada
  cambiarPestana("horarios", true);

  // 3. Cambiar selector al tipo adecuado (grupo, profesor, aula) sin disparar petición anticipada
  cambiarTipoVisor(tipo, true);

  // 4. Seleccionar la entidad exacta en el desplegable
  const sel = document.getElementById("selectEntidadVisor");
  if (sel) {
    sel.value = id;
    // Si no coincide directamente por valor exacto, buscar por abreviatura o coincidencia
    if (!sel.value && id) {
      for (let i = 0; i < sel.options.length; i++) {
        const optVal = sel.options[i].value;
        const optText = sel.options[i].textContent;
        if (optVal === id || optVal.includes(id) || id.includes(optVal) || optText.startsWith(id)) {
          sel.selectedIndex = i;
          break;
        }
      }
    }
  }

  // 5. Cargar la rejilla una sola vez para la entidad seleccionada
  await cargarHorarioRejilla();
  window.scrollTo({ top: 0, behavior: "smooth" });
}
window.saltarAHorario = saltarAHorario;

function imprimirHorario() {
  window.print();
}
