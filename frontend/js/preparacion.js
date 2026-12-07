/**
 * Frontend interactivo para la Preparación de Horarios GHC Peñalara (.xghc).
 * Comparativa de grupos, edición de Tutores y Aulas, y cuadrícula semanal Peñalara.
 */

// Estado global de la aplicación
const state = {
  comparativa: [],
  gruposTrabajo: [],
  recursos: { aulas: [], docentes: [], departamentos: [] },
  grupoActivoCodigo: null,
  plantillaActiva: null,
  filtroComparativaTexto: '',
  filtroComparativaOrigen: 'todos',
  filtroTrabajoTexto: '',
  sortComparativa: { col: 'codigo', asc: true },
  sortGrupos: { col: 'codigo', asc: true },
  // Sesiones (Tramos Horarios)
  comparativaSesiones: [],
  sesionesTrabajo: [],
  filtroSesionesTexto: '',
  filtroSesionesOrigen: 'todos',
  filtroSesionesTrabajoTexto: '',
  sortComparativaSesiones: { col: 'codigo', asc: true },
  sortSesionesTrabajo: { col: 'codigo', asc: true },
  // Cursos
  comparativaCursos: [],
  cursosTrabajo: [],
  filtroCursosTexto: '',
  filtroCursosOrigen: 'todos',
  filtroCursosTrabajoTexto: '',
  sortComparativaCursos: { col: 'codigo_itaca', asc: true },
  sortCursosTrabajo: { col: 'codigo_itaca', asc: true },
  // Ocupaciones (Tareas)
  comparativaOcupaciones: [],
  ocupacionesTrabajo: [],
  filtroOcupacionesTexto: '',
  filtroOcupacionesOrigen: 'todos',
  filtroOcupacionesTrabajoTexto: '',
  sortComparativaOcupaciones: { col: 'nombre', asc: true },
  sortOcupacionesTrabajo: { col: 'nombre', asc: true },
  ocupacionActivaCodigo: null,
  plantillaOcupacionActiva: null,
  // Aulas (Espacios)
  comparativaAulas: [],
  aulasTrabajo: [],
  filtroAulasTexto: '',
  filtroAulasOrigen: 'todos',
  filtroAulasTrabajoTexto: '',
  sortComparativaAulas: { col: 'codigo', asc: true },
  sortAulasTrabajo: { col: 'codigo', asc: true },
  aulaActivaCodigo: null,
  plantillaAulaActiva: null,
  // Materias (Contenidos)
  comparativaMaterias: [],
  materiasTrabajo: [],
  filtroMateriasTexto: '',
  filtroMateriasOrigen: 'todos',
  filtroMateriasTrabajoTexto: '',
  sortComparativaMaterias: { col: 'codigo', asc: true },
  sortMateriasTrabajo: { col: 'codigo', asc: true },
  // Docentes (Profesores)
  comparativaDocentes: [],
  docentesTrabajo: [],
  filtroDocentesTexto: '',
  filtroDocentesOrigen: 'todos',
  filtroDocentesTrabajoTexto: '',
  sortComparativaDocentes: { col: 'nombre_completo', asc: true },
  sortDocentesTrabajo: { col: 'nombre_completo', asc: true },
  docenteActivoCodigo: null,
  plantillaDocenteActiva: null,
  // Departamentos
  departamentosTrabajo: [],
  filtroDepartamentosTrabajoTexto: '',
  filtroProfesoresDepartamentoTexto: '',
  sortDepartamentosTrabajo: { col: 'nombre', asc: true },
  sortProfesoresDepartamento: { col: 'abreviatura', asc: true },
  departamentoActivoCodigo: null,
  // Servicios de Guardias
  guardiasTrabajo: [],
  filtroGuardiasTrabajoTexto: '',
  filtroIntegrantesGuardiaTexto: '',
  sortGuardiasTrabajo: { col: 'nombre', asc: true },
  sortIntegrantesGuardia: { col: 'abreviatura', asc: true },
  guardiaActivaCodigo: null,
  plantillaGuardiaActiva: null,
  // Reuniones
  reunionesTrabajo: [],
  filtroReunionesTrabajoTexto: '',
  filtroIntegrantesReunionTexto: '',
  sortReunionesTrabajo: { col: 'nombre', asc: true },
  sortIntegrantesReunion: { col: 'abreviatura', asc: true },
  reunionActivaCodigo: null,
  plantillaReunionActiva: null,
  // Conjuntos de Aulas
  conjuntosAulasTrabajo: [],
  filtroConjuntosAulasTrabajoTexto: '',
  filtroAulasEnConjuntoTexto: '',
  sortConjuntosAulasTrabajo: { col: 'nombre', asc: true },
  sortAulasEnConjunto: { col: 'codigo', asc: true },
  conjuntoAulasActivoCodigo: null,
  // Actividades Complementarias
  complementariasData: { total: 0, items: [], por_ocupacion: [], por_profesor: [] },
  complementariasModo: 'por_ocupacion',
  complementariaMaestroActivo: null,
  complementariaActivaId: null,
  plantillaComplementariaActiva: null,
  filtroComplementariasMaestroTexto: '',
  filtroComplementariasDetalleTexto: '',
  sortComplementariasMaestro: { col: 'nombre', asc: true },
  sortComplementariasDetalle: { col: 'col1', asc: true },
  // Sesiones Lectivas
  sesionesLectivasResumen: { total: 0, por_grupo: [], por_profesor: [], catalogos: {} },
  sesionesLectivasModo: 'por_grupo',
  sesionesLectivasEntidad: null,
  sesionesLectivasLista: [],
  sesionesLectivasStats: null,
  sesionLectivaActivaId: null,
  plantillaSesionLectivaActiva: null,
  filtroSesionesLectivasTexto: '',
  relacionModalCtx: null,
  // Control de selección por bloques (Shift + Clic)
  ultimoSeleccionado: {
    grupos: null,
    sesiones: null,
    cursos: null,
    ocupaciones: null,
    aulas: null,
    materias: null,
    docentes: null
  }
};

// Iconos estilo Peñalara
const ICONOS_PEÑALARA = {
  disponible: `
    <svg class="penalara-icon" viewBox="0 0 36 36" fill="none">
      <circle cx="18" cy="18" r="16" fill="#4ade80" stroke="#16a34a" stroke-width="2"/>
      <circle cx="12" cy="14" r="2.5" fill="#14532d"/>
      <circle cx="24" cy="14" r="2.5" fill="#14532d"/>
      <path d="M11 22C13 26 23 26 25 22" stroke="#14532d" stroke-width="2.5" stroke-linecap="round"/>
    </svg>`,
  preferentementeNo: `
    <svg class="penalara-icon" viewBox="0 0 36 36" fill="none">
      <circle cx="18" cy="18" r="16" fill="#60a5fa" stroke="#2563eb" stroke-width="2"/>
      <circle cx="12" cy="14" r="2.5" fill="#1e3a8a"/>
      <circle cx="24" cy="14" r="2.5" fill="#1e3a8a"/>
      <line x1="12" y1="23" x2="24" y2="23" stroke="#1e3a8a" stroke-width="2.5" stroke-linecap="round"/>
    </svg>`,
  preferentementeNo1: `
    <svg class="penalara-icon" viewBox="0 0 36 36" fill="none">
      <circle cx="18" cy="18" r="16" fill="#60a5fa" stroke="#2563eb" stroke-width="2"/>
      <circle cx="12" cy="14" r="2.5" fill="#1e3a8a"/>
      <circle cx="24" cy="14" r="2.5" fill="#1e3a8a"/>
      <line x1="12" y1="23" x2="24" y2="23" stroke="#1e3a8a" stroke-width="2.5" stroke-linecap="round"/>
    </svg>`,
  preferentementeNo2: `
    <svg class="penalara-icon" viewBox="0 0 36 36" fill="none">
      <circle cx="18" cy="18" r="16" fill="#facc15" stroke="#ca8a04" stroke-width="2"/>
      <circle cx="12" cy="14" r="2.5" fill="#713f12"/>
      <circle cx="24" cy="14" r="2.5" fill="#713f12"/>
      <path d="M12 24C14 21 22 21 24 24" stroke="#713f12" stroke-width="2.5" stroke-linecap="round"/>
    </svg>`,
  prohibido: `
    <svg class="penalara-icon" viewBox="0 0 36 36" fill="none">
      <circle cx="18" cy="18" r="16" fill="#ffffff" stroke="#dc2626" stroke-width="3"/>
      <line x1="7" y1="29" x2="29" y2="7" stroke="#dc2626" stroke-width="3.5" stroke-linecap="round"/>
    </svg>`
};

const ICONOS_AULA = {
  disponible: `
    <svg class="penalara-icon" viewBox="0 0 36 36" fill="none">
      <rect x="4" y="4" width="28" height="28" rx="4" fill="#16a34a" stroke="#14532d" stroke-width="2"/>
      <rect x="9" y="10" width="18" height="12" rx="1.5" fill="#ffffff"/>
      <line x1="12" y1="26" x2="24" y2="26" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>
    </svg>`,
  prohibido: ICONOS_PEÑALARA.prohibido
};

const ICONOS_GUARDIA = {
  disponible: `
    <svg class="penalara-icon" viewBox="0 0 36 36" fill="none">
      <polygon points="28,7 8,18 28,29" fill="#f3e8ff" stroke="#7e22ce" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M25 11.5C22.5 14.5 22.5 21.5 25 24.5" stroke="#7e22ce" stroke-width="2" stroke-linecap="round"/>
    </svg>`,
  prohibido: ICONOS_PEÑALARA.prohibido
};

const ICONOS_COMPLEMENTARIA = {
  disponible: `
    <svg class="penalara-icon" viewBox="0 0 36 36" fill="none">
      <path d="M12 6C19 7 26 14 27 25L22 22L20 27C12 22 9 14 12 6Z" fill="#0d9488" stroke="#134e4a" stroke-width="1.8" stroke-linejoin="round"/>
      <path d="M13 10C17 13 21 18 23 24" stroke="#ccfbf1" stroke-width="2" stroke-linecap="round"/>
      <path d="M24 25L28 30" stroke="#134e4a" stroke-width="2" stroke-linecap="round"/>
    </svg>`,
  prohibido: ICONOS_PEÑALARA.prohibido,
  fijado: `
    <svg class="penalara-icon" viewBox="0 0 36 36" fill="none">
      <path d="M21 6L30 15L26 19L22 17L16 23L18 27L15 30L10 25L5 30L10 25L5 20L8 17L12 19L18 13L16 9L21 6Z" fill="#0284c7" stroke="#0c4a6e" stroke-width="1.8" stroke-linejoin="round"/>
    </svg>`
};

const ICONOS_REUNION = {
  disponible: `
    <svg class="penalara-icon" viewBox="0 0 36 36" fill="none">
      <circle cx="18" cy="18" r="2.2" fill="#0f766e"/>
      <path d="M18 4V13M18 13L14.5 9.5M18 13L21.5 9.5" stroke="#0f766e" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M18 32V23M18 23L14.5 26.5M18 23L21.5 26.5" stroke="#0f766e" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M4 18H13M13 18L9.5 14.5M13 18L9.5 21.5" stroke="#0f766e" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M32 18H23M23 18L26.5 14.5M23 18L26.5 21.5" stroke="#0f766e" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`,
  prohibido: ICONOS_PEÑALARA.prohibido,
  fijado: ICONOS_COMPLEMENTARIA.fijado
};


document.addEventListener('DOMContentLoaded', async () => {
  setupTabs();
  setupEventListeners();
  actualizarIconosSortComparativa();
  actualizarIconosSortGrupos();
  actualizarIconosSortComparativaCursos();
  actualizarIconosSortCursosTrabajo();
  actualizarIconosSortComparativaSesiones();
  actualizarIconosSortSesionesTrabajo();
  actualizarIconosSortComparativaOcupaciones();
  actualizarIconosSortOcupacionesTrabajo();
  actualizarIconosSortComparativaAulas();
  actualizarIconosSortAulasTrabajo();
  actualizarIconosSortComparativaMaterias();
  actualizarIconosSortMateriasTrabajo();
  actualizarIconosSortComparativaDocentes();
  actualizarIconosSortDocentesTrabajo();
  actualizarIconosSortDepartamentosTrabajo();
  actualizarIconosSortGuardiasTrabajo();
  actualizarIconosSortReunionesTrabajo();
  comprobarRutaInicial();
  window.addEventListener('hashchange', () => {
    const h = window.location.hash.replace('#', '');
    if (h) cambiarPestana(h);
  });
  await cargarRecursos();
  await cargarComparativa();
  await cargarGruposTrabajo();
  await cargarComparativaCursos();
  await cargarCursosTrabajo();
  await cargarComparativaSesiones();
  await cargarSesionesTrabajo();
  await cargarComparativaOcupaciones();
  await cargarOcupacionesTrabajo();
  await cargarComparativaAulas();
  await cargarAulasTrabajo();
  await cargarComparativaMaterias();
  await cargarMateriasTrabajo();
  await cargarComparativaDocentes();
  await cargarDepartamentosTrabajo();
  await cargarDocentesTrabajo();
  await cargarGuardiasTrabajo();
  await cargarReunionesTrabajo();
  await cargarConjuntosAulasTrabajo();
  await cargarComplementariasTrabajo();
  await cargarSesionesLectivasResumen();
});


// ----------------------------------------------------------------------------
// Gestión de Pestañas y Enlaces Directos
// ----------------------------------------------------------------------------
function normalizarTabId(targetTab) {
  if (!targetTab) return 'tab-importacion-grupos';
  const clean = targetTab.replace(/^tab-/, '').toLowerCase();
  if (['comparativa', 'importacion-grupos', 'importacion'].includes(clean)) {
    return 'tab-importacion-grupos';
  }
  if (['importacion-cursos', 'cursos-importacion'].includes(clean)) {
    return 'tab-importacion-cursos';
  }
  if (['importacion-sesiones', 'sesiones-importacion'].includes(clean)) {
    return 'tab-importacion-sesiones';
  }
  if (['importacion-ocupaciones', 'ocupaciones-importacion'].includes(clean)) {
    return 'tab-importacion-ocupaciones';
  }
  if (['importacion-aulas', 'aulas-importacion'].includes(clean)) {
    return 'tab-importacion-aulas';
  }
  if (['importacion-materias', 'materias-importacion', 'contenidos-importacion'].includes(clean)) {
    return 'tab-importacion-materias';
  }
  if (['importacion-docentes', 'docentes-importacion', 'profesores-importacion'].includes(clean)) {
    return 'tab-importacion-docentes';
  }
  if (['trabajo', 'grupos', 'edicion-grupos', 'edicion'].includes(clean)) {
    return 'tab-edicion-grupos';
  }
  if (['cursos', 'edicion-cursos', 'cursos-trabajo'].includes(clean)) {
    return 'tab-edicion-cursos';
  }
  if (['sesiones', 'edicion-sesiones', 'tramos', 'sesiones-trabajo'].includes(clean)) {
    return 'tab-edicion-sesiones';
  }
  if (['ocupaciones', 'edicion-ocupaciones', 'tareas', 'ocupaciones-trabajo'].includes(clean)) {
    return 'tab-edicion-ocupaciones';
  }
  if (['aulas', 'edicion-aulas', 'espacios', 'aulas-trabajo'].includes(clean)) {
    return 'tab-edicion-aulas';
  }
  if (['materias', 'edicion-materias', 'contenidos', 'materias-trabajo'].includes(clean)) {
    return 'tab-edicion-materias';
  }
  if (['docentes', 'edicion-docentes', 'profesores', 'docentes-trabajo'].includes(clean)) {
    return 'tab-edicion-docentes';
  }
  if (['departamentos', 'edicion-departamentos', 'departamentos-trabajo'].includes(clean)) {
    return 'tab-edicion-departamentos';
  }
  if (['guardias', 'edicion-guardias', 'servicios-guardias', 'guardias-trabajo'].includes(clean)) {
    return 'tab-edicion-guardias';
  }
  if (['reuniones', 'edicion-reuniones', 'reuniones-trabajo'].includes(clean)) {
    return 'tab-edicion-reuniones';
  }
  if (['conjuntos-aulas', 'edicion-conjuntos-aulas', 'conjuntos'].includes(clean)) {
    return 'tab-edicion-conjuntos-aulas';
  }
  if (['complementarias', 'edicion-complementarias'].includes(clean)) {
    return 'tab-edicion-complementarias';
  }
  if (['sesiones-lectivas', 'edicion-sesiones-lectivas', 'lectivas'].includes(clean)) {
    return 'tab-edicion-sesiones-lectivas';
  }
  return targetTab;
}

function setupTabs() {
  const tabButtons = document.querySelectorAll('.tab-btn');
  tabButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      const targetTab = btn.getAttribute('data-tab');
      cambiarPestana(targetTab);
    });
  });
}

function cambiarPestana(targetTab) {
  const tabId = normalizarTabId(targetTab);
  document.querySelectorAll('.tab-content').forEach(el => el.classList.add('hidden'));
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.classList.remove(
      'text-amber-800', 'bg-white', 'border-amber-300', 'shadow-sm', 'font-bold',
      'text-teal-800', 'border-teal-300',
      'text-amber-700', 'bg-amber-50', 'border-amber-200'
    );
    btn.classList.add('text-slate-600', 'hover:text-slate-900', 'hover:bg-white', 'font-semibold');
  });

  const activeContent = document.getElementById(tabId);
  const activeBtn = document.querySelector(`.tab-btn[data-tab="${tabId}"]`);

  if (activeContent) activeContent.classList.remove('hidden');
  if (activeBtn) {
    activeBtn.classList.remove('text-slate-600', 'hover:text-slate-900', 'hover:bg-white', 'font-semibold');
    if (tabId.startsWith('tab-importacion')) {
      activeBtn.classList.add('text-amber-800', 'bg-white', 'border', 'border-amber-300', 'shadow-sm', 'font-bold');
    } else {
      activeBtn.classList.add('text-teal-800', 'bg-white', 'border', 'border-teal-300', 'shadow-sm', 'font-bold');
    }
  }

  // Sincronizar hash en URL sin recarga
  const hash = tabId.replace('tab-', '');
  if (window.location.hash !== '#' + hash) {
    history.replaceState(null, '', '#' + hash);
  }

  // Refrescar datos automáticamente al cambiar de pestaña
  if (tabId === 'tab-importacion-grupos') {
    cargarComparativa();
  } else if (tabId === 'tab-edicion-grupos') {
    cargarGruposTrabajo();
  } else if (tabId === 'tab-importacion-cursos') {
    cargarComparativaCursos();
  } else if (tabId === 'tab-edicion-cursos') {
    cargarCursosTrabajo();
  } else if (tabId === 'tab-importacion-sesiones') {
    cargarComparativaSesiones();
  } else if (tabId === 'tab-edicion-sesiones') {
    cargarSesionesTrabajo();
  } else if (tabId === 'tab-importacion-ocupaciones') {
    cargarComparativaOcupaciones();
  } else if (tabId === 'tab-edicion-ocupaciones') {
    cargarOcupacionesTrabajo();
  } else if (tabId === 'tab-importacion-aulas') {
    cargarComparativaAulas();
  } else if (tabId === 'tab-edicion-aulas') {
    cargarAulasTrabajo();
  } else if (tabId === 'tab-importacion-materias') {
    cargarComparativaMaterias();
  } else if (tabId === 'tab-edicion-materias') {
    cargarMateriasTrabajo();
  } else if (tabId === 'tab-importacion-docentes') {
    cargarComparativaDocentes();
  } else if (tabId === 'tab-edicion-docentes') {
    cargarDocentesTrabajo();
  } else if (tabId === 'tab-edicion-departamentos') {
    cargarDepartamentosTrabajo();
  } else if (tabId === 'tab-edicion-guardias') {
    cargarGuardiasTrabajo();
  } else if (tabId === 'tab-edicion-reuniones') {
    cargarReunionesTrabajo();
  } else if (tabId === 'tab-edicion-conjuntos-aulas') {
    cargarConjuntosAulasTrabajo();
  } else if (tabId === 'tab-edicion-complementarias') {
    cargarComplementariasTrabajo();
  } else if (tabId === 'tab-edicion-sesiones-lectivas') {
    cargarSesionesLectivasResumen();
  }
}

function obtenerModoActual() {
  const params = new URLSearchParams(window.location.search);
  const modoParam = (params.get('modo') || '').toLowerCase();
  if (modoParam === 'edicion' || modoParam === 'importacion') {
    return modoParam;
  }
  const hash = (window.location.hash || '').replace('#', '');
  const seccion = params.get('seccion') || params.get('vista');
  const target = hash || seccion;
  if (target) {
    const tabId = normalizarTabId(target);
    if (tabId.startsWith('tab-edicion')) {
      return 'edicion';
    }
  }
  return 'importacion';
}

function aplicarModoVisual(modo) {
  const esEdicion = modo === 'edicion';
  const header = document.getElementById('prepHeader');
  const backLink = document.getElementById('prepHeaderBackLink');
  const iconBox = document.getElementById('prepHeaderIconBox');
  const icon = document.getElementById('prepHeaderIcon');
  const subtitle = document.getElementById('prepHeaderSubtitle');
  const grupoImp = document.getElementById('navGrupoImportacion');
  const grupoEd = document.getElementById('navGrupoEdicion');
  const sep = document.getElementById('navSeparadorModos');

  if (grupoImp) grupoImp.classList.toggle('hidden', esEdicion);
  if (grupoEd) grupoEd.classList.toggle('hidden', !esEdicion);
  if (sep) sep.classList.add('hidden');

  if (header) {
    header.classList.remove('bg-amber-700', 'bg-teal-700');
    header.classList.add(esEdicion ? 'bg-teal-700' : 'bg-amber-700');
  }
  if (backLink) {
    backLink.classList.remove('text-amber-200', 'text-teal-200');
    backLink.classList.add(esEdicion ? 'text-teal-200' : 'text-amber-200');
  }
  if (iconBox) {
    iconBox.classList.remove('bg-amber-600', 'text-amber-100', 'bg-teal-600', 'text-teal-100');
    iconBox.classList.add(esEdicion ? 'bg-teal-600' : 'bg-amber-600', esEdicion ? 'text-teal-100' : 'text-amber-100');
  }
  if (icon) {
    icon.className = esEdicion ? 'fa-solid fa-pen-to-square text-xl' : 'fa-solid fa-file-import text-xl';
  }
  if (subtitle) {
    subtitle.classList.remove('text-amber-200', 'text-teal-200');
    subtitle.classList.add(esEdicion ? 'text-teal-200' : 'text-amber-200');
    subtitle.textContent = esEdicion
      ? 'Edición de Tablas • Configuración de Horarios (.xghc)'
      : 'Sincronización ITACA • Consultas de Importación';
  }
}

function comprobarRutaInicial() {
  const modo = obtenerModoActual();
  aplicarModoVisual(modo);

  const hash = (window.location.hash || '').replace('#', '');
  const params = new URLSearchParams(window.location.search);
  const seccion = params.get('seccion') || params.get('vista');
  const target = hash || seccion;
  if (target) {
    cambiarPestana(target);
  } else {
    cambiarPestana(modo === 'edicion' ? 'tab-edicion-sesiones' : 'tab-importacion-sesiones');
  }
}


// ----------------------------------------------------------------------------
// Event Listeners y Filtros
// ----------------------------------------------------------------------------
function setupEventListeners() {
  // Filtro de texto comparativa
  const inputFiltroComp = document.getElementById('filtroTextoComparativa');
  if (inputFiltroComp) {
    inputFiltroComp.addEventListener('input', (e) => {
      state.filtroComparativaTexto = e.target.value.toLowerCase();
      renderComparativa();
    });
  }

  // Filtro de origen comparativa
  const selectOrigenComp = document.getElementById('filtroOrigenComparativa');
  if (selectOrigenComp) {
    selectOrigenComp.addEventListener('change', (e) => {
      state.filtroComparativaOrigen = e.target.value;
      renderComparativa();
    });
  }

  // Marcar / desmarcar todos
  document.getElementById('btnSeleccionarTodos')?.addEventListener('click', () => {
    state.comparativa.forEach(g => g.seleccionado = true);
    state.ultimoSeleccionado.grupos = null;
    actualizarContadorSeleccionados();
    renderComparativa();
  });

  document.getElementById('btnDesmarcarTodos')?.addEventListener('click', () => {
    state.comparativa.forEach(g => g.seleccionado = false);
    state.ultimoSeleccionado.grupos = null;
    actualizarContadorSeleccionados();
    renderComparativa();
  });

  // Checkbox cabecera
  document.getElementById('checkSelectAll')?.addEventListener('change', (e) => {
    const checked = e.target.checked;
    state.comparativa.forEach(g => g.seleccionado = checked);
    state.ultimoSeleccionado.grupos = null;
    actualizarContadorSeleccionados();
    renderComparativa();
  });

  // Botón Actualizar Grupos
  const btnActualizar = document.getElementById('btnActualizarGrupos') || document.getElementById('btnGenerarTrabajo');
  btnActualizar?.addEventListener('click', async () => {
    await ejecutarActualizarGrupos();
  });

  // Filtro de texto en grupos de trabajo
  document.getElementById('filtroTextoTrabajo')?.addEventListener('input', (e) => {
    state.filtroTrabajoTexto = e.target.value.toLowerCase();
    renderGruposTrabajo();
  });

  // --- Event Listeners para Sesiones ---
  // Filtro de texto comparativa sesiones
  document.getElementById('filtroTextoSesiones')?.addEventListener('input', (e) => {
    state.filtroSesionesTexto = e.target.value.toLowerCase();
    renderComparativaSesiones();
  });

  // Filtro de origen comparativa sesiones
  document.getElementById('filtroOrigenSesiones')?.addEventListener('change', (e) => {
    state.filtroSesionesOrigen = e.target.value;
    renderComparativaSesiones();
  });

  // Marcar / desmarcar todas las sesiones
  document.getElementById('btnMarcarTodasSesiones')?.addEventListener('click', () => {
    state.comparativaSesiones.forEach(s => s.seleccionado = true);
    state.ultimoSeleccionado.sesiones = null;
    actualizarContadorSesionesSeleccionadas();
    renderComparativaSesiones();
  });

  document.getElementById('btnDesmarcarTodasSesiones')?.addEventListener('click', () => {
    state.comparativaSesiones.forEach(s => s.seleccionado = false);
    state.ultimoSeleccionado.sesiones = null;
    actualizarContadorSesionesSeleccionadas();
    renderComparativaSesiones();
  });

  // Checkbox cabecera comparativa sesiones
  document.getElementById('checkSelectAllSesiones')?.addEventListener('change', (e) => {
    const checked = e.target.checked;
    state.comparativaSesiones.forEach(s => s.seleccionado = checked);
    state.ultimoSeleccionado.sesiones = null;
    actualizarContadorSesionesSeleccionadas();
    renderComparativaSesiones();
  });

  // Botón Actualizar Sesiones
  document.getElementById('btnActualizarSesiones')?.addEventListener('click', async () => {
    await ejecutarActualizarSesiones();
  });

  // Filtro de texto en sesiones de trabajo
  document.getElementById('filtroTextoSesionesTrabajo')?.addEventListener('input', (e) => {
    state.filtroSesionesTrabajoTexto = e.target.value.toLowerCase();
    renderSesionesTrabajo();
  });

  // --- Event Listeners para Cursos ---
  // Filtro de texto comparativa cursos
  document.getElementById('filtroTextoCursos')?.addEventListener('input', (e) => {
    state.filtroCursosTexto = e.target.value.toLowerCase();
    renderComparativaCursos();
  });

  // Filtro de origen comparativa cursos
  document.getElementById('filtroOrigenCursos')?.addEventListener('change', (e) => {
    state.filtroCursosOrigen = e.target.value;
    renderComparativaCursos();
  });

  // Marcar / desmarcar todos los cursos
  document.getElementById('btnMarcarTodosCursos')?.addEventListener('click', () => {
    state.comparativaCursos.forEach(c => c.seleccionado = true);
    state.ultimoSeleccionado.cursos = null;
    actualizarContadorCursosSeleccionados();
    renderComparativaCursos();
  });

  document.getElementById('btnDesmarcarTodosCursos')?.addEventListener('click', () => {
    state.comparativaCursos.forEach(c => c.seleccionado = false);
    state.ultimoSeleccionado.cursos = null;
    actualizarContadorCursosSeleccionados();
    renderComparativaCursos();
  });

  // Checkbox cabecera comparativa cursos
  document.getElementById('checkTodosCursos')?.addEventListener('change', (e) => {
    const checked = e.target.checked;
    state.comparativaCursos.forEach(c => c.seleccionado = checked);
    state.ultimoSeleccionado.cursos = null;
    actualizarContadorCursosSeleccionados();
    renderComparativaCursos();
  });

  // Botón Actualizar Cursos
  document.getElementById('btnActualizarCursos')?.addEventListener('click', async () => {
    await ejecutarActualizarCursos();
  });

  // Filtro de texto en cursos de trabajo
  document.getElementById('filtroTextoCursosTrabajo')?.addEventListener('input', (e) => {
    state.filtroCursosTrabajoTexto = e.target.value.toLowerCase();
    renderCursosTrabajo();
  });

  // --- Event Listeners para Ocupaciones ---
  // Filtro de texto comparativa ocupaciones
  document.getElementById('filtroTextoOcupaciones')?.addEventListener('input', (e) => {
    state.filtroOcupacionesTexto = e.target.value.toLowerCase();
    renderComparativaOcupaciones();
  });

  // Filtro de origen comparativa ocupaciones
  document.getElementById('filtroOrigenOcupaciones')?.addEventListener('change', (e) => {
    state.filtroOcupacionesOrigen = e.target.value;
    renderComparativaOcupaciones();
  });

  // Marcar / desmarcar todas las ocupaciones
  document.getElementById('btnMarcarTodasOcupaciones')?.addEventListener('click', () => {
    state.comparativaOcupaciones.forEach(o => o.seleccionado = true);
    state.ultimoSeleccionado.ocupaciones = null;
    actualizarContadorOcupacionesSeleccionadas();
    renderComparativaOcupaciones();
  });

  document.getElementById('btnDesmarcarTodasOcupaciones')?.addEventListener('click', () => {
    state.comparativaOcupaciones.forEach(o => o.seleccionado = false);
    state.ultimoSeleccionado.ocupaciones = null;
    actualizarContadorOcupacionesSeleccionadas();
    renderComparativaOcupaciones();
  });

  // Checkbox cabecera comparativa ocupaciones
  document.getElementById('checkSelectAllOcupaciones')?.addEventListener('change', (e) => {
    const checked = e.target.checked;
    state.comparativaOcupaciones.forEach(o => o.seleccionado = checked);
    state.ultimoSeleccionado.ocupaciones = null;
    actualizarContadorOcupacionesSeleccionadas();
    renderComparativaOcupaciones();
  });

  // Botón Actualizar Ocupaciones
  document.getElementById('btnActualizarOcupaciones')?.addEventListener('click', async () => {
    await ejecutarActualizarOcupaciones();
  });

  // Filtro de texto en ocupaciones de trabajo
  document.getElementById('filtroTextoOcupacionesTrabajo')?.addEventListener('input', (e) => {
    state.filtroOcupacionesTrabajoTexto = e.target.value.toLowerCase();
    renderOcupacionesTrabajo();
  });

  // --- Event Listeners para Aulas ---
  // Filtro de texto comparativa aulas
  document.getElementById('filtroTextoAulas')?.addEventListener('input', (e) => {
    state.filtroAulasTexto = e.target.value.toLowerCase();
    renderComparativaAulas();
  });

  // Filtro de origen comparativa aulas
  document.getElementById('filtroOrigenAulas')?.addEventListener('change', (e) => {
    state.filtroAulasOrigen = e.target.value;
    renderComparativaAulas();
  });

  // Marcar / desmarcar todas las aulas
  document.getElementById('btnMarcarTodasAulas')?.addEventListener('click', () => {
    state.comparativaAulas.forEach(a => a.seleccionado = true);
    state.ultimoSeleccionado.aulas = null;
    actualizarContadorAulasSeleccionadas();
    renderComparativaAulas();
  });

  document.getElementById('btnDesmarcarTodasAulas')?.addEventListener('click', () => {
    state.comparativaAulas.forEach(a => a.seleccionado = false);
    state.ultimoSeleccionado.aulas = null;
    actualizarContadorAulasSeleccionadas();
    renderComparativaAulas();
  });

  // Checkbox cabecera comparativa aulas
  document.getElementById('checkSelectAllAulas')?.addEventListener('change', (e) => {
    const checked = e.target.checked;
    state.comparativaAulas.forEach(a => a.seleccionado = checked);
    state.ultimoSeleccionado.aulas = null;
    actualizarContadorAulasSeleccionadas();
    renderComparativaAulas();
  });

  // Botón Actualizar Aulas
  document.getElementById('btnActualizarAulas')?.addEventListener('click', async () => {
    await ejecutarActualizarAulas();
  });

  // Filtro de texto en aulas de trabajo
  document.getElementById('filtroTextoAulasTrabajo')?.addEventListener('input', (e) => {
    state.filtroAulasTrabajoTexto = e.target.value.toLowerCase();
    renderAulasTrabajo();
  });

  // --- Event Listeners para Materias ---
  // Filtro de texto comparativa materias
  document.getElementById('filtroTextoMaterias')?.addEventListener('input', (e) => {
    state.filtroMateriasTexto = e.target.value.toLowerCase();
    renderComparativaMaterias();
  });

  // Filtro de origen comparativa materias
  document.getElementById('filtroOrigenMaterias')?.addEventListener('change', (e) => {
    state.filtroMateriasOrigen = e.target.value;
    renderComparativaMaterias();
  });

  // Marcar / desmarcar todas las materias
  document.getElementById('btnMarcarTodasMaterias')?.addEventListener('click', () => {
    state.comparativaMaterias.forEach(m => m.seleccionado = true);
    state.ultimoSeleccionado.materias = null;
    actualizarContadorMateriasSeleccionadas();
    renderComparativaMaterias();
  });

  document.getElementById('btnDesmarcarTodasMaterias')?.addEventListener('click', () => {
    state.comparativaMaterias.forEach(m => m.seleccionado = false);
    state.ultimoSeleccionado.materias = null;
    actualizarContadorMateriasSeleccionadas();
    renderComparativaMaterias();
  });

  // Checkbox cabecera comparativa materias
  document.getElementById('checkSelectAllMaterias')?.addEventListener('change', (e) => {
    const checked = e.target.checked;
    state.comparativaMaterias.forEach(m => m.seleccionado = checked);
    state.ultimoSeleccionado.materias = null;
    actualizarContadorMateriasSeleccionadas();
    renderComparativaMaterias();
  });

  // Botón Actualizar Materias
  document.getElementById('btnActualizarMaterias')?.addEventListener('click', async () => {
    await ejecutarActualizarMaterias();
  });

  // Filtro de texto en materias de trabajo
  document.getElementById('filtroTextoMateriasTrabajo')?.addEventListener('input', (e) => {
    state.filtroMateriasTrabajoTexto = e.target.value.toLowerCase();
    renderMateriasTrabajo();
  });

  // --- Event Listeners para Docentes ---
  // Filtro de texto comparativa docentes
  document.getElementById('filtroTextoComparativaDocentes')?.addEventListener('input', (e) => {
    state.filtroDocentesTexto = e.target.value.toLowerCase();
    renderComparativaDocentes();
  });

  // Filtro de origen comparativa docentes
  document.getElementById('filtroOrigenDocentes')?.addEventListener('change', (e) => {
    state.filtroDocentesOrigen = e.target.value;
    renderComparativaDocentes();
  });

  // Marcar / desmarcar todos los docentes
  document.getElementById('btnMarcarTodosDocentes')?.addEventListener('click', () => {
    state.comparativaDocentes.forEach(d => d.seleccionado = true);
    state.ultimoSeleccionado.docentes = null;
    actualizarContadorDocentesSeleccionados();
    renderComparativaDocentes();
  });

  document.getElementById('btnDesmarcarTodosDocentes')?.addEventListener('click', () => {
    state.comparativaDocentes.forEach(d => d.seleccionado = false);
    state.ultimoSeleccionado.docentes = null;
    actualizarContadorDocentesSeleccionados();
    renderComparativaDocentes();
  });

  // Checkbox cabecera comparativa docentes
  document.getElementById('checkTodosDocentes')?.addEventListener('change', (e) => {
    const checked = e.target.checked;
    state.comparativaDocentes.forEach(d => d.seleccionado = checked);
    state.ultimoSeleccionado.docentes = null;
    actualizarContadorDocentesSeleccionados();
    renderComparativaDocentes();
  });

  // Botón Actualizar Docentes
  document.getElementById('btnActualizarDocentes')?.addEventListener('click', async () => {
    await ejecutarActualizarDocentes();
  });

  // Filtro de texto en docentes de trabajo
  document.getElementById('filtroTextoDocentesTrabajo')?.addEventListener('input', (e) => {
    state.filtroDocentesTrabajoTexto = e.target.value.toLowerCase();
    renderDocentesTrabajo();
  });

  // Filtro de texto y creación en departamentos de trabajo
  document.getElementById('filtroTextoDepartamentosTrabajo')?.addEventListener('input', (e) => {
    state.filtroDepartamentosTrabajoTexto = e.target.value.toLowerCase();
    renderDepartamentosTrabajo();
  });

  document.getElementById('btnCrearDepartamento')?.addEventListener('click', async () => {
    await crearNuevoDepartamento();
  });

  document.getElementById('inputNuevoDepartamentoNombre')?.addEventListener('keydown', async (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      await crearNuevoDepartamento();
    }
  });

  document.getElementById('filtroProfesoresDepartamento')?.addEventListener('input', (e) => {
    state.filtroProfesoresDepartamentoTexto = e.target.value.toLowerCase();
    renderDetalleDepartamento();
  });

  document.getElementById('btnAgregarProfesorDepartamento')?.addEventListener('click', async () => {
    await agregarProfesorDepartamentoUI();
  });

  // Filtros y acciones de Servicios de Guardias
  document.getElementById('filtroTextoGuardiasTrabajo')?.addEventListener('input', (e) => {
    state.filtroGuardiasTrabajoTexto = e.target.value.toLowerCase();
    renderGuardiasTrabajo();
  });

  document.getElementById('filtroIntegrantesGuardia')?.addEventListener('input', (e) => {
    state.filtroIntegrantesGuardiaTexto = e.target.value.toLowerCase();
    renderDetalleGuardia();
  });

  document.getElementById('btnAgregarIntegranteGuardia')?.addEventListener('click', async () => {
    await agregarIntegranteGuardiaUI();
  });

  // Filtros y acciones de Reuniones
  document.getElementById('filtroTextoReunionesTrabajo')?.addEventListener('input', (e) => {
    state.filtroReunionesTrabajoTexto = e.target.value.toLowerCase();
    renderReunionesTrabajo();
  });

  document.getElementById('filtroIntegrantesReunion')?.addEventListener('input', (e) => {
    state.filtroIntegrantesReunionTexto = e.target.value.toLowerCase();
    renderDetalleReunion();
  });

  document.getElementById('btnCrearReunion')?.addEventListener('click', async () => {
    await crearNuevaReunionUI();
  });

  document.getElementById('inputNuevaReunionNombre')?.addEventListener('keydown', async (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      await crearNuevaReunionUI();
    }
  });

  document.getElementById('btnAgregarIntegranteReunion')?.addEventListener('click', async () => {
    await agregarIntegranteReunionUI();
  });

  document.getElementById('inputReunionNumSesiones')?.addEventListener('change', async () => {
    await guardarPropiedadesReunionUI();
  });

  document.getElementById('selectReunionTipoTarea')?.addEventListener('change', async () => {
    await guardarPropiedadesReunionUI();
  });

  document.getElementById('chkReunionLectiva')?.addEventListener('change', async () => {
    await guardarPropiedadesReunionUI();
  });

  document.getElementById('chkReunionDobleDuracion')?.addEventListener('change', async () => {
    await guardarPropiedadesReunionUI();
  });

  // Filtros y acciones de Conjuntos de Aulas
  document.getElementById('filtroTextoConjuntosAulasTrabajo')?.addEventListener('input', (e) => {
    state.filtroConjuntosAulasTrabajoTexto = e.target.value.toLowerCase();
    renderConjuntosAulasTrabajo();
  });

  document.getElementById('filtroAulasEnConjunto')?.addEventListener('input', (e) => {
    state.filtroAulasEnConjuntoTexto = e.target.value.toLowerCase();
    renderDetalleConjuntoAulas();
  });

  document.getElementById('btnCrearConjuntoAulas')?.addEventListener('click', async () => {
    await crearNuevoConjuntoAulasUI();
  });

  document.getElementById('inputNuevoConjuntoAulasNombre')?.addEventListener('keydown', async (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      await crearNuevoConjuntoAulasUI();
    }
  });

  document.getElementById('inputConjuntoAulasNombreEditar')?.addEventListener('change', async (e) => {
    await renombrarConjuntoAulasUI(e.target.value);
  });

  document.getElementById('btnAgregarAulaConjunto')?.addEventListener('click', async () => {
    await agregarAulaConjuntoUI();
  });

  // Filtros y acciones de Actividades Complementarias
  document.getElementById('filtroTextoComplementariasMaestro')?.addEventListener('input', (e) => {
    state.filtroComplementariasMaestroTexto = e.target.value.toLowerCase();
    renderComplementariasMaestro();
  });

  document.getElementById('filtroComplementariasDetalle')?.addEventListener('input', (e) => {
    state.filtroComplementariasDetalleTexto = e.target.value.toLowerCase();
    renderComplementariasDetalle();
  });

  document.getElementById('btnAgregarComplementaria')?.addEventListener('click', async () => {
    await agregarComplementariaUI();
  });

  // Patrones rápidos del panel Peñalara (Grupos)
  document.getElementById('btnPatronManana')?.addEventListener('click', () => aplicarPatron('solo_manana'));
  document.getElementById('btnPatronTarde')?.addEventListener('click', () => aplicarPatron('solo_tarde'));
  document.getElementById('btnPatronDisponible')?.addEventListener('click', () => aplicarPatron('todo_disponible'));

  // Patrones rápidos del panel Peñalara (Profesores)
  document.getElementById('btnDocentePatronManana')?.addEventListener('click', () => aplicarPatronDocente('solo_manana'));
  document.getElementById('btnDocentePatronTarde')?.addEventListener('click', () => aplicarPatronDocente('solo_tarde'));
  document.getElementById('btnDocentePatronDisponible')?.addEventListener('click', () => aplicarPatronDocente('todo_disponible'));

  // Patrones rápidos del panel Peñalara (Aulas)
  document.getElementById('btnAulaPatronManana')?.addEventListener('click', () => aplicarPatronAula('solo_manana'));
  document.getElementById('btnAulaPatronTarde')?.addEventListener('click', () => aplicarPatronAula('solo_tarde'));
  document.getElementById('btnAulaPatronDisponible')?.addEventListener('click', () => aplicarPatronAula('todo_disponible'));

  // Patrones rápidos del panel Peñalara (Guardias)
  document.getElementById('btnGuardiaPatronManana')?.addEventListener('click', () => aplicarPatronGuardia('solo_manana'));
  document.getElementById('btnGuardiaPatronTarde')?.addEventListener('click', () => aplicarPatronGuardia('solo_tarde'));
  document.getElementById('btnGuardiaPatronDisponible')?.addEventListener('click', () => aplicarPatronGuardia('todo_disponible'));

  // Patrones rápidos del panel Peñalara (Ocupaciones)
  document.getElementById('btnOcupacionPatronManana')?.addEventListener('click', () => aplicarPatronOcupacion('solo_manana'));
  document.getElementById('btnOcupacionPatronTarde')?.addEventListener('click', () => aplicarPatronOcupacion('solo_tarde'));
  document.getElementById('btnOcupacionPatronDisponible')?.addEventListener('click', () => aplicarPatronOcupacion('todo_disponible'));

  // Patrones rápidos del panel Peñalara (Complementarias)
  document.getElementById('btnCompPatronManana')?.addEventListener('click', () => aplicarPatronComplementaria('solo_manana'));
  document.getElementById('btnCompPatronTarde')?.addEventListener('click', () => aplicarPatronComplementaria('solo_tarde'));
  document.getElementById('btnCompPatronDisponible')?.addEventListener('click', () => aplicarPatronComplementaria('todo_disponible'));

  // Patrones rápidos del panel Peñalara (Reuniones)
  document.getElementById('btnReunionPatronManana')?.addEventListener('click', () => aplicarPatronReunion('solo_manana'));
  document.getElementById('btnReunionPatronTarde')?.addEventListener('click', () => aplicarPatronReunion('solo_tarde'));
  document.getElementById('btnReunionPatronDisponible')?.addEventListener('click', () => aplicarPatronReunion('todo_disponible'));

  // Filtros y acciones de Sesiones Lectivas
  document.getElementById('selectSesLectEntidad')?.addEventListener('change', async (e) => {
    state.sesionesLectivasEntidad = e.target.value;
    state.sesionLectivaActivaId = null;
    await cargarSesionesLectivasPorFiltro();
  });

  document.getElementById('filtroTextoSesionesLectivas')?.addEventListener('input', (e) => {
    state.filtroSesionesLectivasTexto = e.target.value.toLowerCase();
    renderSesionesLectivas();
  });

  document.getElementById('btnSesLectPatronManana')?.addEventListener('click', () => aplicarPatronSesionLectiva('solo_manana'));
  document.getElementById('btnSesLectPatronTarde')?.addEventListener('click', () => aplicarPatronSesionLectiva('solo_tarde'));
  document.getElementById('btnSesLectPatronDisponible')?.addEventListener('click', () => aplicarPatronSesionLectiva('todo_disponible'));

  document.getElementById('inputSesLectGrupoMateria')?.addEventListener('change', async (e) => {
    if (state.sesionLectivaActivaId) {
      await actualizarSesionLectivaCampo(state.sesionLectivaActivaId, { grupo_materia: e.target.value }, false);
    }
  });
  document.getElementById('selectSesLectDepto')?.addEventListener('change', async (e) => {
    if (state.sesionLectivaActivaId) {
      await actualizarSesionLectivaCampo(state.sesionLectivaActivaId, { departamento: e.target.value }, false);
    }
  });
  document.getElementById('selectSesLectTarea')?.addEventListener('change', async (e) => {
    if (state.sesionLectivaActivaId) {
      await actualizarSesionLectivaCampo(state.sesionLectivaActivaId, { tarea: e.target.value }, false);
    }
  });

  // Cerrar menús contextuales "+ Relación" al hacer clic fuera
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.seslect-rel-dropdown')) {
      document.querySelectorAll('.seslect-rel-menu').forEach(m => m.classList.add('hidden'));
    }
  });

  // Exportación .xghc
  document.getElementById('btnMenuExportar')?.addEventListener('click', () => {
    window.location.href = '/api/preparacion/exportar-xghc';
  });
}


// ----------------------------------------------------------------------------
// Carga de Recursos (Aulas y Docentes)
// ----------------------------------------------------------------------------
async function cargarRecursos() {
  try {
    const res = await fetch('/api/preparacion/recursos');
    if (!res.ok) throw new Error('Error al cargar recursos disponibles');
    state.recursos = await res.json();
  } catch (err) {
    console.error(err);
  }
}


// ----------------------------------------------------------------------------
// Carga y Renderizado de Comparativa de Grupos (Tab 1)
// ----------------------------------------------------------------------------
async function cargarComparativa() {
  try {
    const res = await fetch('/api/preparacion/comparativa-grupos');
    if (!res.ok) throw new Error('Error al cargar la comparativa de grupos');
    const data = await res.json();
    
    state.comparativa = data.grupos || [];
    
    // Actualizar métricas con verificación defensiva
    if (data.conteo) {
      const elAmbos = document.getElementById('metricaAmbos');
      if (elAmbos) elAmbos.textContent = data.conteo.ambos ?? 0;

      const elItaca = document.getElementById('metricaSoloItaca');
      if (elItaca) elItaca.textContent = data.conteo.solo_itaca ?? 0;

      const elXghc = document.getElementById('metricaSoloXghc');
      if (elXghc) elXghc.textContent = data.conteo.solo_xghc ?? 0;

      const elTotal = document.getElementById('badgeConteoGrupos');
      if (elTotal) elTotal.textContent = data.conteo.total ?? 0;
    }

    actualizarContadorSeleccionados();
    renderComparativa();
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyComparativa');
    if (tbody) {
      tbody.innerHTML = `
        <tr><td colspan="9" class="text-center py-6 text-rose-500 font-medium">Error al cargar datos: ${err.message}</td></tr>
      `;
    }
  }
}

// ----------------------------------------------------------------------------
// Selección Múltiple y Selección por Bloques/Rangos (Shift + Clic)
// ----------------------------------------------------------------------------
function configurarSeleccionPorRango({ tbody, selectorCheckbox, coleccionItems, entidadKey, onCambio }) {
  const checkboxes = Array.from(tbody.querySelectorAll(selectorCheckbox));
  if (checkboxes.length === 0) return;

  function aplicarSeleccionRango(chkTarget, nuevoEstado, esShift) {
    const targetCodigo = chkTarget.getAttribute('data-codigo');
    const ultimoCodigo = state.ultimoSeleccionado ? state.ultimoSeleccionado[entidadKey] : null;

    if (esShift && ultimoCodigo && ultimoCodigo !== targetCodigo) {
      const currentIndex = checkboxes.indexOf(chkTarget);
      const lastIndex = checkboxes.findIndex(c => c.getAttribute('data-codigo') === ultimoCodigo);

      if (currentIndex !== -1 && lastIndex !== -1) {
        const inicio = Math.min(currentIndex, lastIndex);
        const fin = Math.max(currentIndex, lastIndex);

        for (let i = inicio; i <= fin; i++) {
          const c = checkboxes[i];
          c.checked = nuevoEstado;
          const cod = c.getAttribute('data-codigo');
          const item = coleccionItems.find(x => x.codigo === cod);
          if (item) {
            item.seleccionado = nuevoEstado;
          }
          const row = c.closest('tr');
          if (row) {
            row.classList.toggle('bg-amber-50/30', nuevoEstado);
          }
        }

        const sel = window.getSelection ? window.getSelection() : null;
        if (sel && sel.removeAllRanges) {
          sel.removeAllRanges();
        }
        if (typeof onCambio === 'function') onCambio();
        if (state.ultimoSeleccionado) state.ultimoSeleccionado[entidadKey] = targetCodigo;
        return;
      }
    }

    // Selección individual
    chkTarget.checked = nuevoEstado;
    const item = coleccionItems.find(x => x.codigo === targetCodigo);
    if (item) {
      item.seleccionado = nuevoEstado;
    }
    const row = chkTarget.closest('tr');
    if (row) {
      row.classList.toggle('bg-amber-50/30', nuevoEstado);
    }

    if (typeof onCambio === 'function') onCambio();
    if (state.ultimoSeleccionado) state.ultimoSeleccionado[entidadKey] = targetCodigo;
  }

  // Evento click en cada checkbox
  checkboxes.forEach(chk => {
    chk.addEventListener('click', (e) => {
      // En evento click de checkbox nativo, chk.checked ya cambió al nuevo estado
      aplicarSeleccionRango(chk, chk.checked, e.shiftKey);
    });
  });

  // Evento en cada fila (soporte Shift+Clic o clic en celda checkbox)
  tbody.querySelectorAll('tr').forEach(row => {
    row.addEventListener('click', (e) => {
      // Ignorar si el clic fue en el propio input o en enlaces/botones
      if (e.target.closest('input, button, select, a')) return;

      const chk = row.querySelector(selectorCheckbox);
      if (!chk) return;

      if (e.shiftKey) {
        const ultimoCodigo = state.ultimoSeleccionado ? state.ultimoSeleccionado[entidadKey] : null;
        const ultimoChk = ultimoCodigo ? checkboxes.find(c => c.getAttribute('data-codigo') === ultimoCodigo) : null;
        const estadoDeseado = ultimoChk ? ultimoChk.checked : true;
        aplicarSeleccionRango(chk, estadoDeseado, true);
      } else if (e.target.closest('td:first-child')) {
        aplicarSeleccionRango(chk, !chk.checked, false);
      }
    });
  });
}

// ----------------------------------------------------------------------------
// Ordenación Genérica de Tablas
// ----------------------------------------------------------------------------
function compararValores(valA, valB, asc) {
  if (valA === undefined || valA === null) valA = '';
  if (valB === undefined || valB === null) valB = '';

  const numA = Number(valA);
  const numB = Number(valB);
  if (valA !== '' && valB !== '' && !isNaN(numA) && !isNaN(numB)) {
    return asc ? numA - numB : numB - numA;
  }

  const strA = String(valA).trim();
  const strB = String(valB).trim();
  const res = strA.localeCompare(strB, 'es', { numeric: true, sensitivity: 'base' });
  return asc ? res : -res;
}

function ordenarComparativa(columna) {
  if (state.sortComparativa.col === columna) {
    state.sortComparativa.asc = !state.sortComparativa.asc;
  } else {
    state.sortComparativa.col = columna;
    state.sortComparativa.asc = true;
  }
  actualizarIconosSortComparativa();
  renderComparativa();
}
window.ordenarComparativa = ordenarComparativa;

function actualizarIconosSortComparativa() {
  const columnas = ['codigo', 'curso_nombre', 'origen', 'misma_clave', 'clave_itaca', 'clave_xghc', 'aula_actual', 'tutor_nombre'];
  columnas.forEach(col => {
    const icon = document.getElementById(`sort-icon-comp-${col}`);
    if (icon) {
      if (col === state.sortComparativa.col) {
        icon.className = `fa-solid ${state.sortComparativa.asc ? 'fa-arrow-up-short-wide text-amber-600' : 'fa-arrow-down-wide-short text-amber-600'} text-xs`;
      } else {
        icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
      }
    }
  });
}

function ordenarGrupos(columna) {
  if (state.sortGrupos.col === columna) {
    state.sortGrupos.asc = !state.sortGrupos.asc;
  } else {
    state.sortGrupos.col = columna;
    state.sortGrupos.asc = true;
  }
  actualizarIconosSortGrupos();
  renderGruposTrabajo();
}
window.ordenarGrupos = ordenarGrupos;

function actualizarIconosSortGrupos() {
  const columnas = ['codigo', 'curso_nombre', 'clave_itaca', 'aula_codigo', 'tutor_nombre'];
  columnas.forEach(col => {
    const icon = document.getElementById(`sort-icon-grp-${col}`);
    if (icon) {
      if (col === state.sortGrupos.col) {
        icon.className = `fa-solid ${state.sortGrupos.asc ? 'fa-arrow-up-short-wide text-amber-600' : 'fa-arrow-down-wide-short text-amber-600'} text-xs`;
      } else {
        icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
      }
    }
  });
}

function actualizarContadorSeleccionados() {
  const badge = document.getElementById('badgeNumSeleccionados');
  if (badge) {
    const seleccionados = state.comparativa.filter(g => g.seleccionado).length;
    badge.textContent = `${seleccionados}`;
  }
  const chkAll = document.getElementById('checkSelectAll');
  if (chkAll && state.comparativa.length > 0) {
    chkAll.checked = state.comparativa.every(g => g.seleccionado);
  }
}

function renderComparativa() {
  const tbody = document.getElementById('tbodyComparativa');
  if (!tbody) return;

  const q = state.filtroComparativaTexto;
  const origen = state.filtroComparativaOrigen;

  let filtrados = state.comparativa.filter(g => {
    const matchesTexto = !q || g.codigo.toLowerCase().includes(q) || (g.curso_nombre || '').toLowerCase().includes(q) || (g.nombre || '').toLowerCase().includes(q);
    const matchesOrigen = (origen === 'todos') || (g.origen === origen);
    return matchesTexto && matchesOrigen;
  });

  const { col, asc } = state.sortComparativa;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    if (col === 'curso_nombre') {
      valA = a.curso_nombre || a.nombre || '';
      valB = b.curso_nombre || b.nombre || '';
    } else if (col === 'tutor_nombre') {
      valA = a.tutor_nombre || a.tutor_id || '';
      valB = b.tutor_nombre || b.tutor_id || '';
    } else if (col === 'misma_clave') {
      valA = a.misma_clave === true ? '2' : a.misma_clave === false ? '1' : '0';
      valB = b.misma_clave === true ? '2' : b.misma_clave === false ? '1' : '0';
    }
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center py-8 text-slate-400">No hay grupos que coincidan con los filtros aplicados.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(g => {
    let badgeOrigen = '';
    let tdMismaClave = '';
    let tdClaveItaca = '';
    let tdClaveXghc = '';

    if (g.origen === 'ambos') {
      const coincide = (g.misma_clave === true) || (
        g.misma_clave === undefined &&
        Boolean(g.clave_itaca && g.clave_xghc && g.clave_itaca !== '—' && g.clave_xghc !== '—' && g.clave_itaca.trim() === g.clave_xghc.trim())
      );

      if (coincide) {
        badgeOrigen = `<span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> Si</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block">${g.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block">${g.clave_xghc}</span></td>`;
      } else {
        badgeOrigen = `<span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-triangle-exclamation mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-xmark mr-1 text-[10px]"></i> No</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block">${g.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block">${g.clave_xghc}</span></td>`;
      }
    } else if (g.origen === 'solo_itaca') {
      badgeOrigen = `<span class="bg-sky-100 text-sky-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-cloud-arrow-down mr-1 text-[10px]"></i> ITACA</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-600">${g.clave_itaca}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-400">${g.clave_xghc}</td>`;
    } else {
      badgeOrigen = `<span class="bg-amber-100 text-amber-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-file-lines mr-1 text-[10px]"></i> .xghc</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-400">${g.clave_itaca}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-600">${g.clave_xghc}</td>`;
    }

    return `
      <tr class="hover:bg-slate-50 transition-colors ${g.seleccionado ? 'bg-amber-50/30' : ''}">
        <td class="py-2.5 px-3 text-center cursor-pointer">
          <input type="checkbox" class="check-grupo rounded text-amber-600 focus:ring-amber-500 cursor-pointer" data-codigo="${g.codigo}" ${g.seleccionado ? 'checked' : ''} title="Shift+Clic para seleccionar rango">
        </td>
        <td class="py-2.5 px-3 font-bold text-slate-900">${g.codigo}</td>
        <td class="py-2.5 px-4">
          <div class="font-medium text-slate-900">${g.curso_nombre || g.nombre || '—'}</div>
          ${g.curso_codigo ? `<div class="text-[10px] text-slate-400">Código Curso: ${g.curso_codigo}</div>` : ''}
        </td>
        <td class="py-2.5 px-3">${badgeOrigen}</td>
        ${tdMismaClave}
        ${tdClaveItaca}
        ${tdClaveXghc}
        <td class="py-2.5 px-3 font-semibold text-slate-700">${g.aula_actual || '—'}</td>
        <td class="py-2.5 px-3 text-slate-600 truncate max-w-[150px]" title="${g.tutor_nombre || g.tutor_id}">${g.tutor_nombre || g.tutor_id || '—'}</td>
      </tr>
    `;
  }).join('');

  // Vincular eventos en checkboxes individuales y selección por rango (Shift+Clic)
  configurarSeleccionPorRango({
    tbody,
    selectorCheckbox: '.check-grupo',
    coleccionItems: state.comparativa,
    entidadKey: 'grupos',
    onCambio: actualizarContadorSeleccionados
  });
}


// ----------------------------------------------------------------------------
// Procedimiento de Actualización de Grupos (Tab 1 -> Tab 2)
// ----------------------------------------------------------------------------
async function ejecutarActualizarGrupos() {
  const codigosSeleccionados = state.comparativa.filter(g => g.seleccionado).map(g => g.codigo);
  if (codigosSeleccionados.length === 0) {
    alert('Por favor, selecciona al menos un grupo para actualizar.');
    return;
  }

  const btn = document.getElementById('btnActualizarGrupos') || document.getElementById('btnGenerarTrabajo');
  const originalHTML = btn ? btn.innerHTML : '';
  if (btn) {
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin mr-1"></i> Actualizando grupos...`;
    btn.disabled = true;
  }

  try {
    const res = await fetch('/api/preparacion/actualizar-grupos', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ codigos: codigosSeleccionados })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al actualizar grupos');
    }

    const data = await res.json();

    // Restaurar inmediatamente el botón para que sus elementos hijos (badge) existan de nuevo en el DOM
    if (btn) {
      btn.innerHTML = originalHTML;
      btn.disabled = false;
    }

    // Construir mensaje detallado de actualización
    const lineas = ['Resumen de la actualización de grupos:'];
    if (data.total_anadidos > 0) {
      lineas.push(`• ${data.total_anadidos} grupos nuevos de ITACA añadidos a los datos internos: ${data.anadidos.join(', ')}`);
    }
    if (data.total_actualizados > 0) {
      lineas.push(`• ${data.total_actualizados} grupos coincidentes actualizados con clave externa oficial.`);
    }
    if (data.total_no_borrados_xghc > 0) {
      lineas.push('');
      lineas.push(`⚠️ Aviso: Los siguientes grupos seleccionados no están en ITACA y no se borrarán automáticamente:`);
      lineas.push(`  ${data.no_borrados_xghc.join(', ')}`);
      lineas.push(`  Si deseas eliminarlos, bórralos desde la ventana de edición de grupos.`);
    }

    alert(lineas.join('\n'));

    // Recargar datos internos y comparativa
    await cargarComparativa();
    await cargarGruposTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  } finally {
    if (btn) {
      btn.innerHTML = originalHTML;
      btn.disabled = false;
    }
  }
}

async function cargarGruposTrabajo() {
  try {
    const res = await fetch('/api/preparacion/grupos-trabajo?solo_seleccionados=true');
    if (!res.ok) throw new Error('Error al obtener grupos de trabajo');
    const data = await res.json();
    state.gruposTrabajo = data || [];

    const elTotal = document.getElementById('badgeTrabajoTotal');
    if (elTotal) elTotal.textContent = state.gruposTrabajo.length;

    const elConteo = document.getElementById('badgeConteoTrabajo');
    if (elConteo) elConteo.textContent = state.gruposTrabajo.length;

    renderGruposTrabajo();

    // Si hay grupos y no hay activo, seleccionar el primero (o 1CFMR si existe)
    if (state.gruposTrabajo.length > 0) {
      const candidato = state.gruposTrabajo.find(g => g.codigo === '1CFMR') || state.gruposTrabajo[0];
      if (!state.grupoActivoCodigo || !state.gruposTrabajo.some(g => g.codigo === state.grupoActivoCodigo)) {
        seleccionarGrupoParaVisor(candidato.codigo);
      }
    }
  } catch (err) {
    console.error(err);
  }
}

function renderGruposTrabajo() {
  const tbody = document.getElementById('tbodyGruposTrabajo');
  if (!tbody) return;

  const q = state.filtroTrabajoTexto;
  let filtrados = state.gruposTrabajo.filter(g => {
    return !q || g.codigo.toLowerCase().includes(q) || (g.curso_nombre || '').toLowerCase().includes(q);
  });

  const { col, asc } = state.sortGrupos;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    if (col === 'curso_nombre') {
      valA = a.curso_nombre || a.nombre || '';
      valB = b.curso_nombre || b.nombre || '';
    } else if (col === 'clave_itaca') {
      valA = a.clave_itaca || a.clave_xghc || '';
      valB = b.clave_itaca || b.clave_xghc || '';
    } else if (col === 'aula_codigo') {
      valA = a.aula_codigo || '';
      valB = b.aula_codigo || '';
    } else if (col === 'tutor_nombre') {
      valA = a.tutor_nombre || (state.recursos.docentes.find(d => d.id === a.tutor_id)?.nombre_completo || a.tutor_id || '');
      valB = b.tutor_nombre || (state.recursos.docentes.find(d => d.id === b.tutor_id)?.nombre_completo || b.tutor_id || '');
    }
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" class="text-center py-8 text-slate-400">No hay grupos. Genera la tabla desde la pestaña 1.</td></tr>`;
    return;
  }

  // Opciones de aulas para el desplegable
  const optionsAulas = `<option value="">— Sin Aula —</option>` + state.recursos.aulas.map(a => {
    return `<option value="${a.codigo}">${a.codigo} (${a.nombre})</option>`;
  }).join('');

  // Opciones de docentes para el desplegable
  const optionsDocentes = `<option value="">— Sin Tutor —</option>` + state.recursos.docentes.map(d => {
    return `<option value="${d.id}">${d.nombre_completo}</option>`;
  }).join('');

  tbody.innerHTML = filtrados.map(g => {
    const isActive = g.codigo === state.grupoActivoCodigo;
    const claveItaca = g.clave_itaca || g.clave_xghc || '—';
    return `
      <tr class="cursor-pointer transition-colors border-b border-slate-100 ${isActive ? 'active-row bg-amber-50/40' : 'hover:bg-slate-50'}" data-codigo="${g.codigo}">
        <td class="py-2 px-3 font-bold text-slate-900 group-click-area">
          <div class="flex items-center space-x-1.5">
            <i class="fa-solid fa-users text-amber-600 text-xs flex-shrink-0"></i>
            <input type="text"
                   class="input-codigo-grupo font-bold text-slate-900 bg-transparent hover:bg-white focus:bg-white border border-transparent hover:border-slate-300 focus:border-amber-500 rounded px-1.5 py-0.5 text-xs outline-none w-28 transition-all"
                   value="${g.codigo}"
                   data-codigo-original="${g.codigo}"
                   title="Haz clic para modificar el nombre del grupo"
                   onclick="event.stopPropagation()">
          </div>
        </td>
        <td class="py-2 px-3 text-slate-800 text-xs group-click-area">
          <div class="font-medium text-slate-900 truncate max-w-[200px]" title="${g.curso_nombre || ''}">
            ${g.curso_nombre || '—'}
          </div>
          ${g.curso_id ? `<div class="text-[10px] text-slate-400 font-mono">ID: ${g.curso_id}</div>` : ''}
        </td>
        <td class="py-2.5 px-3 font-mono text-[11px] text-slate-700 font-semibold group-click-area">
          ${claveItaca}
        </td>
        <td class="py-2 px-3">
          <select class="select-aula w-full text-xs bg-slate-50 border border-slate-300 rounded px-2 py-1 focus:ring-1 focus:ring-amber-500 font-medium" data-codigo="${g.codigo}">
            ${optionsAulas}
          </select>
        </td>
        <td class="py-2 px-3">
          <select class="select-tutor w-full text-xs bg-slate-50 border border-slate-300 rounded px-2 py-1 focus:ring-1 focus:ring-amber-500 font-medium truncate" data-codigo="${g.codigo}">
            ${optionsDocentes}
          </select>
        </td>
        <td class="py-2 px-2 text-center" id="syncStatus-${g.codigo}">
          <i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs" title="Sincronizado"></i>
        </td>
      </tr>
    `;
  }).join('');

  // Asignar valores seleccionados en los selects y vincular eventos
  filtrados.forEach(g => {
    const row = tbody.querySelector(`tr[data-codigo="${g.codigo}"]`);
    if (!row) return;

    // Asignar valor del aula
    const selAula = row.querySelector('.select-aula');
    if (selAula && g.aula_codigo) {
      selAula.value = g.aula_codigo;
    }

    // Asignar valor del tutor
    const selTutor = row.querySelector('.select-tutor');
    if (selTutor && g.tutor_id) {
      selTutor.value = g.tutor_id;
    }

    // Evento de edición de nombre/código de grupo
    const inputCod = row.querySelector('.input-codigo-grupo');
    if (inputCod) {
      inputCod.addEventListener('focus', () => {
        seleccionarGrupoParaVisor(inputCod.getAttribute('data-codigo-original'));
      });

      const procesarCambioNombre = async () => {
        const nuevoCodigo = inputCod.value.trim();
        const codigoOriginal = inputCod.getAttribute('data-codigo-original');
        if (!nuevoCodigo) {
          alert('El nombre del grupo no puede estar vacío.');
          inputCod.value = codigoOriginal;
          return;
        }
        if (nuevoCodigo === codigoOriginal) return;

        const syncIcon = document.getElementById(`syncStatus-${codigoOriginal}`);
        if (syncIcon) {
          syncIcon.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-amber-500 text-xs"></i>`;
        }

        try {
          const res = await fetch(`/api/preparacion/grupos-trabajo/${encodeURIComponent(codigoOriginal)}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nuevo_codigo: nuevoCodigo, nombre: nuevoCodigo })
          });
          if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || 'Error al cambiar nombre del grupo');
          }

          // Actualizar en el estado local
          const item = state.gruposTrabajo.find(grp => grp.codigo === codigoOriginal);
          if (item) {
            item.codigo = nuevoCodigo;
            item.nombre = nuevoCodigo;
          }
          if (state.grupoActivoCodigo === codigoOriginal) {
            state.grupoActivoCodigo = nuevoCodigo;
            const pTitulo = document.getElementById('panelGrupoTitulo');
            if (pTitulo) pTitulo.textContent = `${nuevoCodigo} (${nuevoCodigo})`;
          }

          inputCod.setAttribute('data-codigo-original', nuevoCodigo);
          row.setAttribute('data-codigo', nuevoCodigo);
          if (syncIcon) {
            syncIcon.id = `syncStatus-${nuevoCodigo}`;
            syncIcon.innerHTML = `<i class="fa-solid fa-check text-emerald-500 text-xs" title="Nombre modificado correctamente"></i>`;
            setTimeout(() => {
              syncIcon.innerHTML = `<i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs"></i>`;
            }, 2000);
          }

          // Notificar recarga de comparativa para que sincronice de inmediato
          cargarComparativa();
        } catch (err) {
          alert(`No se pudo renombrar el grupo: ${err.message}`);
          inputCod.value = codigoOriginal;
          if (syncIcon) {
            syncIcon.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-rose-500 text-xs" title="Error"></i>`;
          }
        }
      };

      inputCod.addEventListener('change', procesarCambioNombre);
      inputCod.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          inputCod.blur();
        } else if (e.key === 'Escape') {
          inputCod.value = inputCod.getAttribute('data-codigo-original');
          inputCod.blur();
        }
      });
    }

    // Evento de cambio de aula
    selAula?.addEventListener('change', async (e) => {
      const codActual = inputCod ? inputCod.getAttribute('data-codigo-original') : g.codigo;
      await guardarCambioGrupo(codActual, { aula_codigo: e.target.value });
    });

    // Evento de cambio de tutor
    selTutor?.addEventListener('change', async (e) => {
      const codActual = inputCod ? inputCod.getAttribute('data-codigo-original') : g.codigo;
      const tutorId = e.target.value;
      const tutorNom = e.target.options[e.target.selectedIndex]?.text || '';
      await guardarCambioGrupo(codActual, { tutor_id: tutorId, tutor_nombre: tutorNom === '— Sin Tutor —' ? '' : tutorNom });
    });

    // Clic en fila para seleccionar grupo y ver cuadrícula Peñalara
    row.querySelectorAll('.group-click-area').forEach(el => {
      el.addEventListener('click', () => {
        const codActual = inputCod ? inputCod.getAttribute('data-codigo-original') : g.codigo;
        seleccionarGrupoParaVisor(codActual);
      });
    });
  });
}

async function guardarCambioGrupo(codigo, payload) {
  const syncIcon = document.getElementById(`syncStatus-${codigo}`);
  if (syncIcon) {
    syncIcon.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-amber-500 text-xs"></i>`;
  }

  try {
    const res = await fetch(`/api/preparacion/grupos-trabajo/${codigo}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Error al guardar cambio');

    // Actualizar estado local
    const item = state.gruposTrabajo.find(g => g.codigo === codigo);
    if (item) {
      Object.assign(item, payload);
    }

    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-check text-emerald-500 text-xs" title="Guardado con éxito"></i>`;
      setTimeout(() => {
        syncIcon.innerHTML = `<i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs"></i>`;
      }, 2000);
    }
  } catch (err) {
    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-rose-500 text-xs" title="Error"></i>`;
    }
    console.error(err);
  }
}


// ----------------------------------------------------------------------------
// Cuadrícula Peñalara (Panel Lateral Derecho)
// ----------------------------------------------------------------------------
async function seleccionarGrupoParaVisor(codigo) {
  state.grupoActivoCodigo = codigo;
  
  // Resaltar fila activa en la tabla
  document.querySelectorAll('#tbodyGruposTrabajo tr').forEach(r => {
    if (r.getAttribute('data-codigo') === codigo) {
      r.classList.add('active-row', 'bg-amber-50/40');
    } else {
      r.classList.remove('active-row', 'bg-amber-50/40');
    }
  });

  try {
    const res = await fetch(`/api/preparacion/plantilla/${codigo}`);
    if (!res.ok) throw new Error('Error al obtener la plantilla del grupo');
    state.plantillaActiva = await res.json();
    renderPlantillaPeñalara();
  } catch (err) {
    console.error(err);
  }
}

function construirHtmlRejillaPenalara(p, iconosMap = ICONOS_PEÑALARA, incluirSeparadores = true) {
  let html = `
    <!-- Cabecera de Días -->
    <div class="penalara-header cursor-pointer hover:bg-amber-200" id="headerAllCells" title="Haz clic en '#' para cambiar toda la tabla">
      <span class="text-[11px] font-black">#</span>
    </div>
    ${p.dias_encabezado.map(d => `
      <div class="penalara-header cursor-pointer hover:bg-amber-200" data-col-dia="${d.dia}" title="Haz clic para cambiar toda la columna del ${d.nombre}">
        <span>${d.letra}</span>
      </div>
    `).join('')}
  `;

  p.filas.forEach((f) => {
    const horaTexto = f.hora_inicio || (f.hora ? f.hora.split(' - ')[0] : '');

    html += `
      <div class="penalara-cell-idx cursor-pointer hover:bg-amber-200" data-row-num="${f.num}" title="Haz clic para cambiar toda la sesión ${f.num} (${f.hora})">
        <span class="font-bold text-[11px] text-slate-900 leading-none">${f.num}</span>
        <span class="text-[10px] text-slate-500 font-medium leading-none">${horaTexto}</span>
      </div>
    `;

    for (let dia = 0; dia <= 4; dia++) {
      const estado = f.dias[String(dia)] || 'disponible';
      const iconoSVG = iconosMap[estado] || iconosMap.disponible;
      const ctx = f.contextos?.[String(dia)];
      let bgClass = '';
      const extraTitle = [];
      if (ctx?.prohibido_origen) {
        bgClass = '!bg-red-500';
        if (ctx.motivo_prohibido) extraTitle.push(ctx.motivo_prohibido);
      } else if (ctx?.prefijado_otro) {
        bgClass = '!bg-slate-400';
        if (ctx.motivo_prefijado) extraTitle.push(ctx.motivo_prefijado);
      } else if (ctx?.pref_no_origen === 'preferentementeNo2') {
        bgClass = '!bg-amber-100';
        if (ctx.motivo_pref_no) extraTitle.push(ctx.motivo_pref_no);
      } else if (ctx?.pref_no_origen === 'preferentementeNo1') {
        bgClass = '!bg-sky-100';
        if (ctx.motivo_pref_no) extraTitle.push(ctx.motivo_pref_no);
      }
      const titleSuffix = extraTitle.length ? ` | ${extraTitle.join(' · ')}` : '';

      html += `
        <div class="penalara-cell ${bgClass}" 
             data-dia="${dia}" 
             data-tramo="${f.tramo_idx}" 
             data-estado="${estado}"
             title="Día: ${dia}, Sesión: ${f.num} (${f.hora}) - Estado: ${estado}${titleSuffix}">
          ${iconoSVG}
        </div>
      `;
    }

    if (incluirSeparadores) {
      if (f.num === 3) {
        html += `<div class="penalara-recreo-row"><i class="fa-solid fa-mug-hot text-amber-600 text-[10px]"></i> Patio Mañana (10:45 - 11:10)</div>`;
      } else if (f.num === 6) {
        html += `<div class="penalara-recreo-row"><i class="fa-solid fa-mug-hot text-amber-600 text-[10px]"></i> Patio Mediodía (13:55 - 14:05)</div>`;
      } else if (f.num === 7) {
        html += `<div class="penalara-recreo-row penalara-recreo-turno"><i class="fa-solid fa-sun text-amber-600 text-[10px]"></i> Turno de Tarde (15:00 - 20:55)</div>`;
      } else if (f.num === 10) {
        html += `<div class="penalara-recreo-row"><i class="fa-solid fa-mug-hot text-amber-600 text-[10px]"></i> Patio Tarde (17:45 - 18:10)</div>`;
      }
    }
  });

  return html;
}

function renderPlantillaPeñalara() {
  const p = state.plantillaActiva;
  if (!p) return;

  // Actualizar encabezado del panel
  const elTitulo = document.getElementById('panelGrupoTitulo');
  if (elTitulo) elTitulo.textContent = `${p.grupo_codigo} (${p.grupo_nombre})`;
  const elSub = document.getElementById('panelGrupoSubtitulo');
  if (elSub) elSub.textContent = `Aula: ${p.aula || 'No asignada'} • Tutor: ${p.tutor || 'No asignado'}`;

  const container = document.getElementById('penalaraGridContainer');
  if (!container) return;

  container.innerHTML = construirHtmlRejillaPenalara(p);

  // Clic en # -> Cambiar toda la tabla
  container.querySelector('#headerAllCells')?.addEventListener('click', async () => {
    await cambiarBloque('todo');
  });

  // Clic en L, M, X, J, V -> Cambiar columna del día
  container.querySelectorAll('.penalara-header[data-col-dia]').forEach(el => {
    el.addEventListener('click', async () => {
      const dia = parseInt(el.getAttribute('data-col-dia'), 10);
      await cambiarBloque('columna', dia);
    });
  });

  // Clic en índice de fila -> Cambiar fila de la sesión
  container.querySelectorAll('.penalara-cell-idx[data-row-num]').forEach(el => {
    el.addEventListener('click', async () => {
      const sesNum = parseInt(el.getAttribute('data-row-num'), 10);
      await cambiarBloque('fila', sesNum);
    });
  });

  // Evento interactivo de clic en cada celda individual
  container.querySelectorAll('.penalara-cell').forEach(cell => {
    cell.addEventListener('click', async () => {
      const dia = parseInt(cell.getAttribute('data-dia'), 10);
      const tramoIdx = parseInt(cell.getAttribute('data-tramo'), 10);
      await alternarCeldaPlantilla(dia, tramoIdx, cell);
    });
  });
}

async function cambiarBloque(tipo, valor = null) {
  if (!state.grupoActivoCodigo) return;

  try {
    const res = await fetch(`/api/preparacion/plantilla/${state.grupoActivoCodigo}/bloque`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tipo, valor })
    });
    if (!res.ok) throw new Error('Error al cambiar en lote');

    // Recargar visor del grupo
    await seleccionarGrupoParaVisor(state.grupoActivoCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function alternarCeldaPlantilla(dia, tramoIdx, cellElem) {
  if (!state.grupoActivoCodigo) return;

  try {
    const res = await fetch(`/api/preparacion/plantilla/${state.grupoActivoCodigo}/alternar`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dia, tramo_idx: tramoIdx })
    });
    if (!res.ok) throw new Error('Error al actualizar disponibilidad');
    const data = await res.json();

    const nuevoEstado = data.nuevo_estado;
    cellElem.setAttribute('data-estado', nuevoEstado);
    cellElem.innerHTML = ICONOS_PEÑALARA[nuevoEstado] || ICONOS_PEÑALARA.disponible;

    // Actualizar en el estado local
    if (state.plantillaActiva) {
      const fila = state.plantillaActiva.filas.find(f => f.tramo_idx === tramoIdx);
      if (fila) fila.dias[String(dia)] = nuevoEstado;
    }
  } catch (err) {
    console.error(err);
  }
}

async function aplicarPatron(patron) {
  if (!state.grupoActivoCodigo) {
    alert('Selecciona un grupo primero.');
    return;
  }

  try {
    const res = await fetch(`/api/preparacion/plantilla/${state.grupoActivoCodigo}/patron`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ patron })
    });
    if (!res.ok) throw new Error('Error al aplicar patrón');

    // Recargar visor del grupo
    await seleccionarGrupoParaVisor(state.grupoActivoCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}


// ----------------------------------------------------------------------------
// Módulo de Sesiones (Tramos Horarios)
// ----------------------------------------------------------------------------

const DIAS_MAPA_ORDEN = { 'L': 1, 'M': 2, 'X': 3, 'J': 4, 'V': 5, 'S': 6, 'D': 7 };
const DIAS_MAPA_NOMBRES = {
  'L': 'Lunes',
  'M': 'Martes',
  'X': 'Miércoles',
  'J': 'Jueves',
  'V': 'Viernes',
  'S': 'Sábado',
  'D': 'Domingo'
};

function calcularOrdenSesion(codigo, dia, sesion_orden) {
  let diaLetra = dia || '';
  let ordenPart = sesion_orden;
  if (!diaLetra && codigo && codigo.includes('_')) {
    const parts = codigo.split('_');
    diaLetra = parts[0];
    ordenPart = parts[1];
  }
  const dVal = DIAS_MAPA_ORDEN[diaLetra] || 99;
  let oVal = 0;
  if (String(ordenPart).toUpperCase() === 'MEDIODIA') {
    oVal = 9.5;
  } else {
    oVal = parseFloat(ordenPart) || 0;
  }
  return dVal * 100 + oVal;
}

function ordenarComparativaSesiones(columna) {
  if (state.sortComparativaSesiones.col === columna) {
    state.sortComparativaSesiones.asc = !state.sortComparativaSesiones.asc;
  } else {
    state.sortComparativaSesiones.col = columna;
    state.sortComparativaSesiones.asc = true;
  }
  actualizarIconosSortComparativaSesiones();
  renderComparativaSesiones();
}
window.ordenarComparativaSesiones = ordenarComparativaSesiones;

function actualizarIconosSortComparativaSesiones() {
  const columnas = ['dia', 'sesion_orden', 'hora_desde', 'tipo', 'origen', 'misma_clave', 'clave_itaca', 'clave_xghc'];
  columnas.forEach(col => {
    const icon = document.getElementById(`sort-icon-ses-${col}`);
    if (icon) {
      if (col === state.sortComparativaSesiones.col) {
        icon.className = `fa-solid ${state.sortComparativaSesiones.asc ? 'fa-arrow-up-short-wide text-amber-600' : 'fa-arrow-down-wide-short text-amber-600'} text-xs`;
      } else {
        icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
      }
    }
  });
}

function ordenarSesionesTrabajo(columna) {
  if (state.sortSesionesTrabajo.col === columna) {
    state.sortSesionesTrabajo.asc = !state.sortSesionesTrabajo.asc;
  } else {
    state.sortSesionesTrabajo.col = columna;
    state.sortSesionesTrabajo.asc = true;
  }
  actualizarIconosSortSesionesTrabajo();
  renderSesionesTrabajo();
}
window.ordenarSesionesTrabajo = ordenarSesionesTrabajo;

function actualizarIconosSortSesionesTrabajo() {
  const columnas = ['dia', 'sesion_orden', 'clave_itaca'];
  columnas.forEach(col => {
    const icon = document.getElementById(`sort-icon-sestrab-${col}`);
    if (icon) {
      if (col === state.sortSesionesTrabajo.col) {
        icon.className = `fa-solid ${state.sortSesionesTrabajo.asc ? 'fa-arrow-up-short-wide text-amber-600' : 'fa-arrow-down-wide-short text-amber-600'} text-xs`;
      } else {
        icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
      }
    }
  });
}

function actualizarContadorSesionesSeleccionadas() {
  const badge = document.getElementById('badgeNumSesionesSeleccionadas');
  if (badge) {
    const seleccionados = state.comparativaSesiones.filter(s => s.seleccionado).length;
    badge.textContent = `${seleccionados}`;
  }
  const chkAll = document.getElementById('checkSelectAllSesiones');
  if (chkAll && state.comparativaSesiones.length > 0) {
    chkAll.checked = state.comparativaSesiones.every(s => s.seleccionado);
  }
}

async function cargarComparativaSesiones() {
  try {
    const res = await fetch('/api/preparacion/comparativa-sesiones', { cache: 'no-store' });
    if (!res.ok) throw new Error('Error al obtener comparativa de sesiones');
    const data = await res.json();

    const sesiones = data.sesiones || [];
    // Mantener selección existente si ya había
    const mapaSeleccion = new Map(state.comparativaSesiones.map(s => [s.codigo, s.seleccionado]));
    state.comparativaSesiones = sesiones.map(s => ({
      ...s,
      seleccionado: mapaSeleccion.has(s.codigo) ? mapaSeleccion.get(s.codigo) : true
    }));

    // Métricas en la cabecera
    const conteo = data.conteo || {};
    const elAmbos = document.getElementById('metricaSesionesAmbos');
    if (elAmbos) elAmbos.textContent = conteo.en_ambos ?? 0;

    const elItaca = document.getElementById('metricaSesionesSoloItaca');
    if (elItaca) elItaca.textContent = conteo.solo_itaca ?? 0;

    const elXghc = document.getElementById('metricaSesionesSoloXghc');
    if (elXghc) elXghc.textContent = conteo.solo_xghc ?? 0;

    const elBadgeConteo = document.getElementById('badgeConteoSesiones');
    if (elBadgeConteo) elBadgeConteo.textContent = conteo.total ?? sesiones.length;

    actualizarContadorSesionesSeleccionadas();
    renderComparativaSesiones();
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyComparativaSesiones');
    if (tbody) {
      tbody.innerHTML = `
        <tr><td colspan="9" class="text-center py-6 text-rose-500 font-medium">Error al cargar comparativa de sesiones: ${err.message}</td></tr>
      `;
    }
  }
}

function renderComparativaSesiones() {
  const tbody = document.getElementById('tbodyComparativaSesiones');
  if (!tbody) return;

  const q = state.filtroSesionesTexto;
  const origen = state.filtroSesionesOrigen;

  let filtrados = state.comparativaSesiones.filter(s => {
    const diaLetra = s.dia || s.dia_semana || (s.codigo ? s.codigo.split('_')[0] : '');
    const diaNombre = (s.dia_nombre || DIAS_MAPA_NOMBRES[diaLetra] || '').toLowerCase();
    const matchesTexto = !q ||
      (s.codigo || '').toLowerCase().includes(q) ||
      diaLetra.toLowerCase().includes(q) ||
      diaNombre.includes(q) ||
      String(s.sesion_orden || '').toLowerCase().includes(q) ||
      (s.tipo || '').toLowerCase().includes(q) ||
      (s.hora_desde || '').includes(q) ||
      (s.hora_hasta || '').includes(q) ||
      (s.clave_itaca || '').toLowerCase().includes(q) ||
      (s.clave_xghc || '').toLowerCase().includes(q);
    const matchesOrigen = (origen === 'todos') || (s.origen === origen);
    return matchesTexto && matchesOrigen;
  });

  const { col, asc } = state.sortComparativaSesiones;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';

    if (col === 'dia') {
      const dA = a.dia || a.dia_semana || (a.codigo ? a.codigo.split('_')[0] : '');
      const dB = b.dia || b.dia_semana || (b.codigo ? b.codigo.split('_')[0] : '');
      valA = DIAS_MAPA_ORDEN[dA] || 99;
      valB = DIAS_MAPA_ORDEN[dB] || 99;
    } else if (col === 'sesion_orden') {
      valA = a.sesion_orden === 'MEDIODIA' ? 9.5 : (parseFloat(a.sesion_orden) || 0);
      valB = b.sesion_orden === 'MEDIODIA' ? 9.5 : (parseFloat(b.sesion_orden) || 0);
    } else if (col === 'misma_clave') {
      valA = a.misma_clave === true ? '2' : a.misma_clave === false ? '1' : '0';
      valB = b.misma_clave === true ? '2' : b.misma_clave === false ? '1' : '0';
    } else if (col === 'codigo') {
      valA = calcularOrdenSesion(a.codigo, a.dia || a.dia_semana, a.sesion_orden);
      valB = calcularOrdenSesion(b.codigo, b.dia || b.dia_semana, b.sesion_orden);
    }
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center py-8 text-slate-400">No hay sesiones que coincidan con los filtros aplicados.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(s => {
    let badgeOrigen = '';
    let tdMismaClave = '';
    let tdClaveItaca = '';
    let tdClaveXghc = '';

    if (s.origen === 'ambos') {
      const coincide = (s.misma_clave === true) || (
        s.misma_clave === undefined &&
        Boolean(s.clave_itaca && s.clave_xghc && s.clave_itaca !== '—' && s.clave_xghc !== '—' && s.clave_itaca.trim() === s.clave_xghc.trim())
      );

      if (coincide) {
        badgeOrigen = `<span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> Si</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[220px]" title="${s.clave_itaca}">${s.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[220px]" title="${s.clave_xghc}">${s.clave_xghc}</span></td>`;
      } else {
        badgeOrigen = `<span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-triangle-exclamation mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-xmark mr-1 text-[10px]"></i> No</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[220px]" title="${s.clave_itaca}">${s.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[220px]" title="${s.clave_xghc}">${s.clave_xghc}</span></td>`;
      }
    } else if (s.origen === 'solo_itaca') {
      badgeOrigen = `<span class="bg-sky-100 text-sky-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-cloud-arrow-down mr-1 text-[10px]"></i> ITACA</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-600 truncate max-w-[220px]" title="${s.clave_itaca}">${s.clave_itaca}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-400">${s.clave_xghc}</td>`;
    } else {
      badgeOrigen = `<span class="bg-amber-100 text-amber-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-file-lines mr-1 text-[10px]"></i> .xghc</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-400">${s.clave_itaca}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-600 truncate max-w-[220px]" title="${s.clave_xghc}">${s.clave_xghc}</td>`;
    }

    const diaLetra = s.dia || s.dia_semana || (s.codigo ? s.codigo.split('_')[0] : '');
    const diaNombre = s.dia_nombre || DIAS_MAPA_NOMBRES[diaLetra] || diaLetra || '—';
    const sesionOrdenBadge = s.sesion_orden === 'MEDIODIA'
      ? `<span class="font-bold text-amber-700 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded text-[11px]">Mediodía</span>`
      : `<span class="font-bold text-slate-900">Sesión ${s.sesion_orden}</span>`;

    let badgeTipo = '';
    if (s.tipo === 'lectiva' || s.tipo === 'lectivo') {
      badgeTipo = `<span class="bg-blue-50 text-blue-700 border border-blue-200 font-semibold px-2 py-0.5 rounded text-[11px]">Lectiva</span>`;
    } else if (s.tipo === 'recreo') {
      badgeTipo = `<span class="bg-orange-50 text-orange-700 border border-orange-200 font-semibold px-2 py-0.5 rounded text-[11px]">Recreo</span>`;
    } else if (s.tipo === 'mediodia') {
      badgeTipo = `<span class="bg-amber-50 text-amber-700 border border-amber-200 font-semibold px-2 py-0.5 rounded text-[11px]">Mediodía</span>`;
    } else {
      badgeTipo = `<span class="bg-slate-50 text-slate-700 border border-slate-200 font-semibold px-2 py-0.5 rounded text-[11px]">${s.tipo || '—'}</span>`;
    }

    const horarioTexto = `${s.hora_desde || '—'} - ${s.hora_hasta || '—'}`;

    return `
      <tr class="hover:bg-slate-50 transition-colors ${s.seleccionado ? 'bg-amber-50/30' : ''}">
        <td class="py-2.5 px-3 text-center cursor-pointer">
          <input type="checkbox" class="check-sesion rounded text-amber-600 focus:ring-amber-500 cursor-pointer" data-codigo="${s.codigo}" ${s.seleccionado ? 'checked' : ''} title="Shift+Clic para seleccionar rango">
        </td>
        <td class="py-2.5 px-3 font-semibold text-slate-900">
          <span>${diaNombre}</span>
          <span class="text-[10px] text-slate-400 ml-1">(${diaLetra})</span>
        </td>
        <td class="py-2.5 px-3">${sesionOrdenBadge}</td>
        <td class="py-2.5 px-4 font-mono font-medium text-slate-700">${horarioTexto}</td>
        <td class="py-2.5 px-3">${badgeTipo}</td>
        <td class="py-2.5 px-3">${badgeOrigen}</td>
        ${tdMismaClave}
        ${tdClaveItaca}
        ${tdClaveXghc}
      </tr>
    `;
  }).join('');

  // Vincular eventos en checkboxes individuales y selección por rango (Shift+Clic)
  configurarSeleccionPorRango({
    tbody,
    selectorCheckbox: '.check-sesion',
    coleccionItems: state.comparativaSesiones,
    entidadKey: 'sesiones',
    onCambio: actualizarContadorSesionesSeleccionadas
  });
}

async function ejecutarActualizarSesiones() {
  const codigosSeleccionados = state.comparativaSesiones.filter(s => s.seleccionado).map(s => s.codigo);
  if (codigosSeleccionados.length === 0) {
    alert('Por favor, selecciona al menos una sesión para actualizar.');
    return;
  }

  const btn = document.getElementById('btnActualizarSesiones');
  const originalHTML = btn ? btn.innerHTML : '';
  if (btn) {
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin mr-1"></i> Actualizando sesiones...`;
    btn.disabled = true;
  }

  try {
    const res = await fetch('/api/preparacion/actualizar-sesiones', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ codigos: codigosSeleccionados })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al actualizar sesiones');
    }

    const data = await res.json();

    if (btn) {
      btn.innerHTML = originalHTML;
      btn.disabled = false;
    }

    const lineas = ['Resumen de la actualización de sesiones:'];
    if (data.total_anadidos > 0) {
      lineas.push(`• ${data.total_anadidos} sesiones nuevas de ITACA añadidas a los datos internos: ${data.anadidos.join(', ')}`);
    }
    if (data.total_actualizados > 0) {
      lineas.push(`• ${data.total_actualizados} sesiones coincidentes actualizadas con clave externa oficial.`);
    }
    if (data.total_no_borrados_xghc > 0) {
      lineas.push('');
      lineas.push(`⚠️ Aviso: Las siguientes sesiones seleccionadas son de .xghc (ej. mediodías) y no se borrarán automáticamente:`);
      lineas.push(`  ${data.no_borrados_xghc.join(', ')}`);
    }

    alert(lineas.join('\n'));

    // Recargar comparativa y sesiones de trabajo
    await cargarComparativaSesiones();
    await cargarSesionesTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  } finally {
    if (btn) {
      btn.innerHTML = originalHTML;
      btn.disabled = false;
    }
  }
}

async function cargarSesionesTrabajo() {
  try {
    const res = await fetch('/api/preparacion/sesiones-trabajo', { cache: 'no-store' });
    if (!res.ok) throw new Error('Error al obtener sesiones de trabajo');
    const data = await res.json();
    state.sesionesTrabajo = data || [];

    const elTotal = document.getElementById('badgeSesionesTrabajoTotal');
    if (elTotal) elTotal.textContent = state.sesionesTrabajo.length;

    const elConteo = document.getElementById('badgeConteoSesionesTrabajo');
    if (elConteo) elConteo.textContent = state.sesionesTrabajo.length;

    renderSesionesTrabajo();
  } catch (err) {
    console.error(err);
  }
}

function renderSesionesTrabajo() {
  const tbody = document.getElementById('tbodySesionesTrabajo');
  if (!tbody) return;

  const q = state.filtroSesionesTrabajoTexto;
  let filtrados = state.sesionesTrabajo.filter(s => {
    const diaLetra = s.dia || s.dia_semana || (s.codigo ? s.codigo.split('_')[0] : '');
    const diaNombre = (s.dia_nombre || DIAS_MAPA_NOMBRES[diaLetra] || '').toLowerCase();
    return !q ||
      (s.codigo || '').toLowerCase().includes(q) ||
      diaLetra.toLowerCase().includes(q) ||
      diaNombre.includes(q) ||
      String(s.sesion_orden || '').toLowerCase().includes(q) ||
      (s.tipo || '').toLowerCase().includes(q) ||
      (s.hora_desde || '').includes(q) ||
      (s.hora_hasta || '').includes(q) ||
      (s.clave_itaca || '').toLowerCase().includes(q) ||
      (s.clave_xghc || '').toLowerCase().includes(q);
  });

  const { col, asc } = state.sortSesionesTrabajo;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    if (col === 'dia') {
      const dA = a.dia || a.dia_semana || (a.codigo ? a.codigo.split('_')[0] : '');
      const dB = b.dia || b.dia_semana || (b.codigo ? b.codigo.split('_')[0] : '');
      valA = DIAS_MAPA_ORDEN[dA] || 99;
      valB = DIAS_MAPA_ORDEN[dB] || 99;
    } else if (col === 'sesion_orden') {
      valA = a.sesion_orden === 'MEDIODIA' ? 9.5 : (parseFloat(a.sesion_orden) || 0);
      valB = b.sesion_orden === 'MEDIODIA' ? 9.5 : (parseFloat(b.sesion_orden) || 0);
    } else if (col === 'clave_itaca') {
      valA = a.clave_itaca || a.clave_xghc || '';
      valB = b.clave_itaca || b.clave_xghc || '';
    } else if (col === 'codigo') {
      valA = calcularOrdenSesion(a.codigo, a.dia || a.dia_semana, a.sesion_orden);
      valB = calcularOrdenSesion(b.codigo, b.dia || b.dia_semana, b.sesion_orden);
    }
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" class="text-center py-8 text-slate-400">No hay sesiones en la base de datos interna. Actualízalas desde Importación sesiones o carga un fichero .xghc.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(s => {
    const diaLetra = s.dia || s.dia_semana || (s.codigo ? s.codigo.split('_')[0] : '');
    const diaNombre = s.dia_nombre || DIAS_MAPA_NOMBRES[diaLetra] || diaLetra || '—';
    const sesionOrdenBadge = s.sesion_orden === 'MEDIODIA'
      ? `<span class="font-bold text-amber-700 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded text-[11px]">Mediodía</span>`
      : `<span class="font-bold text-slate-900">Sesión ${s.sesion_orden}</span>`;

    const claveExterna = s.clave_itaca || s.clave_xghc || '—';

    return `
      <tr class="hover:bg-slate-50 transition-colors border-b border-slate-100" data-codigo="${s.codigo}">
        <td class="py-2.5 px-3 font-semibold text-slate-900">
          <span>${diaNombre}</span>
          <span class="text-[10px] text-slate-400 ml-1">(${diaLetra})</span>
        </td>
        <td class="py-2.5 px-3">${sesionOrdenBadge}</td>
        <td class="py-2 px-3">
          <input type="time" class="input-sesion-desde text-xs bg-slate-50 border border-slate-300 rounded px-2 py-1 focus:ring-1 focus:ring-amber-500 font-mono w-24" value="${s.hora_desde || ''}" data-codigo="${s.codigo}">
        </td>
        <td class="py-2 px-3">
          <input type="time" class="input-sesion-hasta text-xs bg-slate-50 border border-slate-300 rounded px-2 py-1 focus:ring-1 focus:ring-amber-500 font-mono w-24" value="${s.hora_hasta || ''}" data-codigo="${s.codigo}">
        </td>
        <td class="py-2 px-3">
          <select class="select-sesion-tipo text-xs bg-slate-50 border border-slate-300 rounded px-2 py-1 focus:ring-1 focus:ring-amber-500 font-medium" data-codigo="${s.codigo}">
            <option value="lectivo" ${s.tipo === 'lectivo' || s.tipo === 'lectiva' ? 'selected' : ''}>Lectiva</option>
            <option value="recreo" ${s.tipo === 'recreo' ? 'selected' : ''}>Recreo</option>
            <option value="mediodia" ${s.tipo === 'mediodia' ? 'selected' : ''}>Mediodía</option>
            <option value="otro" ${s.tipo === 'otro' ? 'selected' : ''}>Otro</option>
          </select>
        </td>
        <td class="py-2.5 px-3 font-mono text-[11px] text-slate-700 font-semibold truncate max-w-[240px]" title="${claveExterna}">
          ${claveExterna}
        </td>
        <td class="py-2 px-2 text-center" id="syncStatusSesion-${s.codigo}">
          <i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs" title="Sincronizado"></i>
        </td>
      </tr>
    `;
  }).join('');

  // Eventos de edición inline
  filtrados.forEach(s => {
    const row = tbody.querySelector(`tr[data-codigo="${s.codigo}"]`);
    if (!row) return;

    const inputDesde = row.querySelector('.input-sesion-desde');
    const inputHasta = row.querySelector('.input-sesion-hasta');
    const selectTipo = row.querySelector('.select-tipo-sesion');

    inputDesde?.addEventListener('change', async (e) => {
      await guardarCambioSesion(s.codigo, { hora_desde: e.target.value });
    });

    inputHasta?.addEventListener('change', async (e) => {
      await guardarCambioSesion(s.codigo, { hora_hasta: e.target.value });
    });

    selectTipo?.addEventListener('change', async (e) => {
      await guardarCambioSesion(s.codigo, { tipo: e.target.value });
    });
  });
}

async function guardarCambioSesion(codigo, payload) {
  const syncIcon = document.getElementById(`syncStatusSesion-${codigo}`);
  if (syncIcon) {
    syncIcon.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-amber-500 text-xs"></i>`;
  }

  try {
    const res = await fetch(`/api/preparacion/sesiones-trabajo/${codigo}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Error al guardar cambio en sesión');

    const item = state.sesionesTrabajo.find(s => s.codigo === codigo);
    if (item) {
      Object.assign(item, payload);
    }

    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-check text-emerald-500 text-xs" title="Guardado con éxito"></i>`;
      setTimeout(() => {
        syncIcon.innerHTML = `<i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs"></i>`;
      }, 2000);
    }

    // Actualizar también la comparativa en memoria si existe
    const itemComp = state.comparativaSesiones.find(s => s.codigo === codigo);
    if (itemComp) {
      Object.assign(itemComp, payload);
    }
  } catch (err) {
    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-rose-500 text-xs" title="Error"></i>`;
    }
    console.error(err);
  }
}


// ============================================================================
// MÓDULOS DE CURSOS (Comparativa y Edición)
// ============================================================================

function ordenarComparativaCursos(columna) {
  if (state.sortComparativaCursos.col === columna) {
    state.sortComparativaCursos.asc = !state.sortComparativaCursos.asc;
  } else {
    state.sortComparativaCursos.col = columna;
    state.sortComparativaCursos.asc = true;
  }
  actualizarIconosSortComparativaCursos();
  renderComparativaCursos();
}
window.ordenarComparativaCursos = ordenarComparativaCursos;

function actualizarIconosSortComparativaCursos() {
  const columnas = [
    { col: 'codigo_itaca', id: 'sort-icon-cur-codigo' },
    { col: 'nombre', id: 'sort-icon-cur-nombre' },
    { col: 'ensenanza', id: 'sort-icon-cur-ensenanza' },
    { col: 'origen', id: 'sort-icon-cur-origen' },
    { col: 'misma_clave', id: 'sort-icon-cur-misma_clave' },
    { col: 'clave_itaca', id: 'sort-icon-cur-clave_itaca' },
    { col: 'clave_xghc', id: 'sort-icon-cur-clave_xghc' },
    { col: 'grupos_asociados', id: 'sort-icon-cur-grupos_asociados' }
  ];
  columnas.forEach(({ col, id }) => {
    const icon = document.getElementById(id);
    if (icon) {
      if (col === state.sortComparativaCursos.col) {
        icon.className = `fa-solid ${state.sortComparativaCursos.asc ? 'fa-arrow-up-short-wide text-amber-600' : 'fa-arrow-down-wide-short text-amber-600'} text-xs`;
      } else {
        icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
      }
    }
  });
}

function ordenarCursosTrabajo(columna) {
  if (state.sortCursosTrabajo.col === columna) {
    state.sortCursosTrabajo.asc = !state.sortCursosTrabajo.asc;
  } else {
    state.sortCursosTrabajo.col = columna;
    state.sortCursosTrabajo.asc = true;
  }
  actualizarIconosSortCursosTrabajo();
  renderCursosTrabajo();
}
window.ordenarCursosTrabajo = ordenarCursosTrabajo;

function actualizarIconosSortCursosTrabajo() {
  const columnas = [
    { col: 'codigo_itaca', id: 'sort-icon-curtrab-codigo' },
    { col: 'nombre', id: 'sort-icon-curtrab-nombre' },
    { col: 'ensenanza', id: 'sort-icon-curtrab-ensenanza' },
    { col: 'clave_itaca', id: 'sort-icon-curtrab-clave_itaca' },
    { col: 'grupos_asociados', id: 'sort-icon-curtrab-grupos_asociados' }
  ];
  columnas.forEach(({ col, id }) => {
    const icon = document.getElementById(id);
    if (icon) {
      if (col === state.sortCursosTrabajo.col) {
        icon.className = `fa-solid ${state.sortCursosTrabajo.asc ? 'fa-arrow-up-short-wide text-amber-600' : 'fa-arrow-down-wide-short text-amber-600'} text-xs`;
      } else {
        icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
      }
    }
  });
}

function actualizarContadorCursosSeleccionados() {
  const badge = document.getElementById('badgeNumCursosSeleccionados');
  if (badge) {
    const seleccionados = state.comparativaCursos.filter(c => c.seleccionado).length;
    badge.textContent = `${seleccionados}`;
  }
  const chkAll = document.getElementById('checkTodosCursos');
  if (chkAll && state.comparativaCursos.length > 0) {
    chkAll.checked = state.comparativaCursos.every(c => c.seleccionado);
  }
}

async function cargarComparativaCursos() {
  try {
    const res = await fetch('/api/preparacion/comparativa-cursos');
    if (!res.ok) throw new Error('Error al obtener comparativa de cursos');
    const data = await res.json();

    const cursos = data.cursos || [];
    // Preservar estado de selección si ya existía
    const mapaSeleccion = new Map(state.comparativaCursos.map(c => [c.codigo, c.seleccionado]));
    state.comparativaCursos = cursos.map(c => ({
      ...c,
      seleccionado: mapaSeleccion.has(c.codigo) ? mapaSeleccion.get(c.codigo) : true
    }));

    // Métricas
    const conteo = data.conteo || {};
    const elAmbos = document.getElementById('metricaCursosAmbos');
    if (elAmbos) elAmbos.textContent = conteo.en_ambos ?? conteo.ambos ?? 0;

    const elItaca = document.getElementById('metricaCursosSoloItaca');
    if (elItaca) elItaca.textContent = conteo.solo_itaca ?? 0;

    const elXghc = document.getElementById('metricaCursosSoloXghc');
    if (elXghc) elXghc.textContent = conteo.solo_xghc ?? 0;

    const badgeNav = document.getElementById('badgeConteoCursos');
    if (badgeNav) badgeNav.textContent = conteo.total ?? cursos.length;

    actualizarContadorCursosSeleccionados();
    renderComparativaCursos();
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyComparativaCursos');
    if (tbody) {
      tbody.innerHTML = `
        <tr><td colspan="9" class="text-center py-6 text-rose-500 font-medium">Error al cargar comparativa de cursos: ${err.message}</td></tr>
      `;
    }
  }
}

function renderComparativaCursos() {
  const tbody = document.getElementById('tbodyComparativaCursos');
  if (!tbody) return;

  const q = state.filtroCursosTexto;
  const origen = state.filtroCursosOrigen;

  let filtrados = state.comparativaCursos.filter(c => {
    const gruposStr = (c.grupos_asociados || []).join(' ').toLowerCase();
    const matchesTexto = !q ||
      (c.codigo || '').toLowerCase().includes(q) ||
      (c.codigo_itaca || '').toLowerCase().includes(q) ||
      (c.nombre || '').toLowerCase().includes(q) ||
      (c.ensenanza || '').toLowerCase().includes(q) ||
      (c.clave_itaca || '').toLowerCase().includes(q) ||
      (c.clave_xghc || '').toLowerCase().includes(q) ||
      gruposStr.includes(q);
    const matchesOrigen = (origen === 'todos') || (c.origen === origen);
    return matchesTexto && matchesOrigen;
  });

  const { col, asc } = state.sortComparativaCursos;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    if (col === 'misma_clave') {
      valA = a.misma_clave === true ? '2' : a.misma_clave === false ? '1' : '0';
      valB = b.misma_clave === true ? '2' : b.misma_clave === false ? '1' : '0';
    } else if (col === 'grupos_asociados') {
      valA = (a.grupos_asociados || []).join(', ');
      valB = (b.grupos_asociados || []).join(', ');
    }
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center py-8 text-slate-400">No hay cursos que coincidan con los filtros aplicados.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(c => {
    let badgeOrigen = '';
    let tdMismaClave = '';
    let tdClaveItaca = '';
    let tdClaveXghc = '';

    if (c.origen === 'ambos') {
      const coincide = (c.misma_clave === true) || (
        c.misma_clave === undefined &&
        Boolean(c.clave_itaca && c.clave_xghc && c.clave_itaca !== '—' && c.clave_xghc !== '—' && c.clave_itaca.trim() === c.clave_xghc.trim())
      );

      if (coincide) {
        badgeOrigen = `<span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> Si</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-3"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[220px]" title="${c.clave_itaca}">${c.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-3"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[220px]" title="${c.clave_xghc}">${c.clave_xghc}</span></td>`;
      } else {
        badgeOrigen = `<span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-triangle-exclamation mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-xmark mr-1 text-[10px]"></i> No</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-3"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[220px]" title="${c.clave_itaca}">${c.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-3"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[220px]" title="${c.clave_xghc}">${c.clave_xghc}</span></td>`;
      }
    } else if (c.origen === 'solo_itaca') {
      badgeOrigen = `<span class="bg-sky-100 text-sky-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-cloud-arrow-down mr-1 text-[10px]"></i> ITACA</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-3 font-mono text-[11px] text-slate-600 truncate max-w-[220px]" title="${c.clave_itaca}">${c.clave_itaca}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-3 font-mono text-[11px] text-slate-400">${c.clave_xghc || '—'}</td>`;
    } else {
      badgeOrigen = `<span class="bg-amber-100 text-amber-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-file-lines mr-1 text-[10px]"></i> .xghc</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-3 font-mono text-[11px] text-slate-400">${c.clave_itaca || '—'}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-3 font-mono text-[11px] text-slate-600 truncate max-w-[220px]" title="${c.clave_xghc}">${c.clave_xghc}</td>`;
    }

    const gruposHtml = (c.grupos_asociados && c.grupos_asociados.length > 0)
      ? c.grupos_asociados.map(g => `<span class="bg-slate-100 text-slate-700 font-semibold px-1.5 py-0.5 rounded text-[10px] mr-1 inline-block mb-0.5">${g}</span>`).join('')
      : `<span class="text-slate-400 text-[11px] italic">Ninguno</span>`;

    return `
      <tr class="hover:bg-slate-50 transition-colors ${c.seleccionado ? 'bg-amber-50/30' : ''}">
        <td class="py-2.5 px-3 text-center cursor-pointer">
          <input type="checkbox" class="check-curso rounded text-amber-600 focus:ring-amber-500 cursor-pointer" data-codigo="${c.codigo}" ${c.seleccionado ? 'checked' : ''} title="Shift+Clic para seleccionar rango">
        </td>
        <td class="py-2.5 px-3 font-semibold text-slate-900">
          <span>${c.codigo_itaca || c.codigo}</span>
        </td>
        <td class="py-2.5 px-3 font-medium text-slate-800">
          <span>${c.nombre || '—'}</span>
        </td>
        <td class="py-2.5 px-3 text-slate-600">
          <span>${c.ensenanza || '—'}</span>
        </td>
        <td class="py-2.5 px-3 text-center">${badgeOrigen}</td>
        ${tdMismaClave}
        ${tdClaveItaca}
        ${tdClaveXghc}
        <td class="py-2.5 px-3">${gruposHtml}</td>
      </tr>
    `;
  }).join('');

  // Vincular eventos en checkboxes individuales y selección por rango (Shift+Clic)
  configurarSeleccionPorRango({
    tbody,
    selectorCheckbox: '.check-curso',
    coleccionItems: state.comparativaCursos,
    entidadKey: 'cursos',
    onCambio: actualizarContadorCursosSeleccionados
  });
}

async function ejecutarActualizarCursos() {
  const codigosSeleccionados = state.comparativaCursos.filter(c => c.seleccionado).map(c => c.codigo);
  if (codigosSeleccionados.length === 0) {
    alert('Por favor, selecciona al menos un curso para actualizar.');
    return;
  }

  const btn = document.getElementById('btnActualizarCursos');
  const originalHTML = btn ? btn.innerHTML : '';
  if (btn) {
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin mr-1"></i> Actualizando cursos...`;
    btn.disabled = true;
  }

  try {
    const res = await fetch('/api/preparacion/actualizar-cursos', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ codigos: codigosSeleccionados })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al actualizar cursos');
    }

    const data = await res.json();

    const lineas = ['Resumen de la actualización de cursos:'];
    if (data.total_anadidos > 0) {
      lineas.push(`• ${data.total_anadidos} cursos nuevos de ITACA añadidos a los datos internos: ${data.anadidos.join(', ')}`);
    }
    if (data.total_actualizados > 0) {
      lineas.push(`• ${data.total_actualizados} cursos coincidentes actualizados con clave externa oficial.`);
    }
    if (data.total_grupos_sincronizados > 0) {
      lineas.push(`• ${data.total_grupos_sincronizados} referencias de curso sincronizadas en los grupos de trabajo.`);
    }
    if (data.total_no_borrados_xghc > 0) {
      lineas.push('');
      lineas.push(`⚠️ Aviso: Los siguientes cursos seleccionados proceden de .xghc y no se borrarán automáticamente:`);
      lineas.push(`  ${data.no_borrados_xghc.join(', ')}`);
    }

    alert(lineas.join('\n'));

    // Recargar comparativa, cursos de trabajo y grupos de trabajo
    await cargarComparativaCursos();
    await cargarCursosTrabajo();
    await cargarGruposTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  } finally {
    if (btn) {
      btn.innerHTML = originalHTML;
      btn.disabled = false;
    }
  }
}

async function cargarCursosTrabajo() {
  try {
    const res = await fetch('/api/preparacion/cursos');
    if (!res.ok) throw new Error('Error al obtener cursos de trabajo');
    const data = await res.json();
    state.cursosTrabajo = data || [];

    const elTotal = document.getElementById('badgeCursosTrabajoTotal');
    if (elTotal) elTotal.textContent = state.cursosTrabajo.length;

    const badgeNav = document.getElementById('badgeConteoCursosTrabajo');
    if (badgeNav) badgeNav.textContent = state.cursosTrabajo.length;

    renderCursosTrabajo();
  } catch (err) {
    console.error(err);
  }
}

function renderCursosTrabajo() {
  const tbody = document.getElementById('tbodyCursosTrabajo');
  if (!tbody) return;

  const q = state.filtroCursosTrabajoTexto;
  let filtrados = state.cursosTrabajo.filter(c => {
    const gruposStr = (c.grupos_asociados || []).join(' ').toLowerCase();
    return !q ||
      (c.codigo || '').toLowerCase().includes(q) ||
      (c.codigo_itaca || '').toLowerCase().includes(q) ||
      (c.nombre || '').toLowerCase().includes(q) ||
      (c.ensenanza || '').toLowerCase().includes(q) ||
      (c.clave_itaca || '').toLowerCase().includes(q) ||
      (c.clave_xghc || '').toLowerCase().includes(q) ||
      gruposStr.includes(q);
  });

  const { col, asc } = state.sortCursosTrabajo;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" class="text-center py-8 text-slate-400">No hay cursos en la base de datos interna. Actualízalos desde Importación cursos o carga un fichero .xghc.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(c => {
    const claveExterna = c.clave_itaca || c.clave_xghc || '—';
    const gruposHtml = (c.grupos_asociados && c.grupos_asociados.length > 0)
      ? c.grupos_asociados.map(g => `<span class="bg-slate-100 text-slate-700 font-semibold px-1.5 py-0.5 rounded text-[10px] mr-1 inline-block mb-0.5">${g}</span>`).join('')
      : `<span class="text-slate-400 text-[11px] italic">Ninguno</span>`;

    return `
      <tr class="hover:bg-slate-50 transition-colors border-b border-slate-100" data-codigo="${c.codigo}">
        <td class="py-2.5 px-3 font-semibold text-slate-900">
          <span>${c.codigo_itaca || c.codigo}</span>
        </td>
        <td class="py-2 px-3">
          <input type="text" class="input-curso-nombre text-xs bg-slate-50 border border-slate-300 rounded px-2.5 py-1 focus:ring-1 focus:ring-amber-500 font-semibold text-slate-900 w-full" value="${c.nombre || ''}" data-codigo="${c.codigo}">
        </td>
        <td class="py-2.5 px-3 text-slate-600">
          <span>${c.ensenanza || '—'}</span>
        </td>
        <td class="py-2.5 px-3 font-mono text-[11px] text-slate-700 font-semibold truncate max-w-[260px]" title="${claveExterna}">
          ${claveExterna}
        </td>
        <td class="py-2.5 px-3">${gruposHtml}</td>
        <td class="py-2 px-2 text-center" id="syncStatusCurso-${c.codigo}">
          <i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs" title="Sincronizado"></i>
        </td>
      </tr>
    `;
  }).join('');

  // Eventos de edición inline
  filtrados.forEach(c => {
    const row = tbody.querySelector(`tr[data-codigo="${c.codigo}"]`);
    if (!row) return;

    const inputNombre = row.querySelector('.input-curso-nombre');
    inputNombre?.addEventListener('change', async (e) => {
      await guardarCambioCurso(c.codigo, { nombre: e.target.value });
    });
  });
}

async function guardarCambioCurso(codigo, payload) {
  const syncIcon = document.getElementById(`syncStatusCurso-${codigo}`);
  if (syncIcon) {
    syncIcon.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-amber-500 text-xs"></i>`;
  }

  try {
    const res = await fetch(`/api/preparacion/cursos/${codigo}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Error al guardar cambio en curso');

    const item = state.cursosTrabajo.find(c => c.codigo === codigo);
    if (item) {
      Object.assign(item, payload);
    }

    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-check text-emerald-500 text-xs" title="Guardado con éxito"></i>`;
      setTimeout(() => {
        syncIcon.innerHTML = `<i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs"></i>`;
      }, 2000);
    }

    // Actualizar también la comparativa en memoria si existe
    const itemComp = state.comparativaCursos.find(c => c.codigo === codigo);
    if (itemComp) {
      Object.assign(itemComp, payload);
    }
  } catch (err) {
    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-rose-500 text-xs" title="Error"></i>`;
    }
    console.error(err);
  }
}


// ============================================================================
// MÓDULOS DE OCUPACIONES (Comparativa y Edición)
// ============================================================================

function ordenarComparativaOcupaciones(columna) {
  if (state.sortComparativaOcupaciones.col === columna) {
    state.sortComparativaOcupaciones.asc = !state.sortComparativaOcupaciones.asc;
  } else {
    state.sortComparativaOcupaciones.col = columna;
    state.sortComparativaOcupaciones.asc = true;
  }
  actualizarIconosSortComparativaOcupaciones();
  renderComparativaOcupaciones();
}
window.ordenarComparativaOcupaciones = ordenarComparativaOcupaciones;

function actualizarIconosSortComparativaOcupaciones() {
  const columnas = [
    { col: 'codigo', id: 'sort-icon-ocup-codigo' },
    { col: 'nombre', id: 'sort-icon-ocup-nombre' },
    { col: 'ensenanza', id: 'sort-icon-ocup-ensenanza' },
    { col: 'origen', id: 'sort-icon-ocup-origen' },
    { col: 'misma_clave', id: 'sort-icon-ocup-misma_clave' },
    { col: 'clave_itaca', id: 'sort-icon-ocup-clave_itaca' },
    { col: 'clave_xghc', id: 'sort-icon-ocup-clave_xghc' }
  ];
  columnas.forEach(({ col, id }) => {
    const icon = document.getElementById(id);
    if (icon) {
      if (col === state.sortComparativaOcupaciones.col) {
        icon.className = `fa-solid ${state.sortComparativaOcupaciones.asc ? 'fa-arrow-up-short-wide text-amber-600' : 'fa-arrow-down-wide-short text-amber-600'} text-xs`;
      } else {
        icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
      }
    }
  });
}

function ordenarOcupacionesTrabajo(columna) {
  if (state.sortOcupacionesTrabajo.col === columna) {
    state.sortOcupacionesTrabajo.asc = !state.sortOcupacionesTrabajo.asc;
  } else {
    state.sortOcupacionesTrabajo.col = columna;
    state.sortOcupacionesTrabajo.asc = true;
  }
  actualizarIconosSortOcupacionesTrabajo();
  renderOcupacionesTrabajo();
}
window.ordenarOcupacionesTrabajo = ordenarOcupacionesTrabajo;

function actualizarIconosSortOcupacionesTrabajo() {
  const columnas = [
    { col: 'codigo', id: 'sort-icon-ocuptrab-codigo' },
    { col: 'nombre', id: 'sort-icon-ocuptrab-nombre' },
    { col: 'ensenanza', id: 'sort-icon-ocuptrab-ensenanza' },
    { col: 'vinculacion', id: 'sort-icon-ocuptrab-vinculacion' },
    { col: 'clave_xghc', id: 'sort-icon-ocuptrab-clave_xghc' }
  ];
  columnas.forEach(({ col, id }) => {
    const icon = document.getElementById(id);
    if (icon) {
      if (col === state.sortOcupacionesTrabajo.col) {
        icon.className = `fa-solid ${state.sortOcupacionesTrabajo.asc ? 'fa-arrow-up-short-wide text-amber-600' : 'fa-arrow-down-wide-short text-amber-600'} text-xs`;
      } else {
        icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
      }
    }
  });
}

function actualizarContadorOcupacionesSeleccionadas() {
  const badge = document.getElementById('badgeNumOcupacionesSeleccionadas');
  if (badge) {
    const seleccionados = state.comparativaOcupaciones.filter(o => o.seleccionado).length;
    badge.textContent = `${seleccionados}`;
  }
  const chkAll = document.getElementById('checkSelectAllOcupaciones');
  if (chkAll && state.comparativaOcupaciones.length > 0) {
    chkAll.checked = state.comparativaOcupaciones.every(o => o.seleccionado);
  }
}

async function cargarComparativaOcupaciones() {
  try {
    const res = await fetch('/api/preparacion/comparativa-ocupaciones');
    if (!res.ok) throw new Error('Error al obtener comparativa de ocupaciones');
    const data = await res.json();

    const ocupaciones = data.ocupaciones || [];
    // Preservar estado de selección si ya existía
    const mapaSeleccion = new Map(state.comparativaOcupaciones.map(o => [o.codigo, o.seleccionado]));
    state.comparativaOcupaciones = ocupaciones.map(o => ({
      ...o,
      seleccionado: mapaSeleccion.has(o.codigo) ? mapaSeleccion.get(o.codigo) : true
    }));

    // Métricas
    const conteo = data.conteo || {};
    const elAmbos = document.getElementById('metricaOcupacionesAmbos');
    if (elAmbos) elAmbos.textContent = conteo.en_ambos ?? conteo.ambos ?? 0;

    const elItaca = document.getElementById('metricaOcupacionesSoloItaca');
    if (elItaca) elItaca.textContent = conteo.solo_itaca ?? 0;

    const elXghc = document.getElementById('metricaOcupacionesSoloXghc');
    if (elXghc) elXghc.textContent = conteo.solo_xghc ?? 0;

    const badgeNav = document.getElementById('badgeConteoOcupaciones');
    if (badgeNav) badgeNav.textContent = conteo.total ?? ocupaciones.length;

    actualizarContadorOcupacionesSeleccionadas();
    renderComparativaOcupaciones();
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyComparativaOcupaciones');
    if (tbody) {
      tbody.innerHTML = `
        <tr><td colspan="8" class="text-center py-6 text-rose-500 font-medium">Error al cargar comparativa de ocupaciones: ${err.message}</td></tr>
      `;
    }
  }
}

function renderComparativaOcupaciones() {
  const tbody = document.getElementById('tbodyComparativaOcupaciones');
  if (!tbody) return;

  const q = state.filtroOcupacionesTexto;
  const origen = state.filtroOcupacionesOrigen;

  let filtrados = state.comparativaOcupaciones.filter(o => {
    const matchesTexto = !q ||
      (o.codigo || '').toLowerCase().includes(q) ||
      (o.nombre || '').toLowerCase().includes(q) ||
      (o.ensenanza || '').toLowerCase().includes(q) ||
      (o.clave_itaca || '').toLowerCase().includes(q) ||
      (o.clave_xghc || '').toLowerCase().includes(q);
    const matchesOrigen = (origen === 'todos') || (o.origen === origen);
    return matchesTexto && matchesOrigen;
  });

  const { col, asc } = state.sortComparativaOcupaciones;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    if (col === 'misma_clave') {
      valA = a.misma_clave === true ? '2' : a.misma_clave === false ? '1' : '0';
      valB = b.misma_clave === true ? '2' : b.misma_clave === false ? '1' : '0';
    } else if (col === 'grupos_asociados') {
      valA = (a.grupos_asociados || []).join(', ');
      valB = (b.grupos_asociados || []).join(', ');
    }
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="8" class="text-center py-8 text-slate-400">No hay ocupaciones que coincidan con los filtros aplicados.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(o => {
    let badgeOrigen = '';
    let tdMismaClave = '';
    let tdClaveItaca = '';
    let tdClaveXghc = '';

    if (o.origen === 'ambos') {
      const coincide = (o.misma_clave === true) || (
        o.misma_clave === undefined &&
        Boolean(o.clave_itaca && o.clave_xghc && o.clave_itaca !== '—' && o.clave_xghc !== '—' && o.clave_itaca.trim() === o.clave_xghc.trim())
      );

      if (coincide) {
        badgeOrigen = `<span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> Si</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${o.clave_itaca}">${o.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${o.clave_xghc}">${o.clave_xghc}</span></td>`;
      } else {
        badgeOrigen = `<span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-triangle-exclamation mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-xmark mr-1 text-[10px]"></i> No</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${o.clave_itaca}">${o.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${o.clave_xghc}">${o.clave_xghc}</span></td>`;
      }
    } else if (o.origen === 'solo_itaca') {
      badgeOrigen = `<span class="bg-sky-100 text-sky-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-cloud-arrow-down mr-1 text-[10px]"></i> ITACA</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-600 truncate max-w-[240px]" title="${o.clave_itaca}">${o.clave_itaca}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-400">${o.clave_xghc || '—'}</td>`;
    } else {
      badgeOrigen = `<span class="bg-amber-100 text-amber-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-file-lines mr-1 text-[10px]"></i> .xghc</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-400">${o.clave_itaca || '—'}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-600 truncate max-w-[240px]" title="${o.clave_xghc}">${o.clave_xghc}</td>`;
    }

    return `
      <tr class="hover:bg-slate-50 transition-colors ${o.seleccionado ? 'bg-amber-50/30' : ''}">
        <td class="py-2.5 px-3 text-center cursor-pointer">
          <input type="checkbox" class="check-ocupacion rounded text-amber-600 focus:ring-amber-500 cursor-pointer" data-codigo="${o.codigo}" ${o.seleccionado ? 'checked' : ''} title="Shift+Clic para seleccionar rango">
        </td>
        <td class="py-2.5 px-3 font-semibold text-slate-900">
          <span>${o.codigo}</span>
        </td>
        <td class="py-2.5 px-4 font-medium text-slate-800">
          <div>${o.nombre || '—'}</div>
          ${o.alias_de ? `<span class="inline-flex items-center text-[10px] text-amber-800 bg-amber-50 border border-amber-200 px-1.5 py-0.5 rounded font-medium mt-0.5" title="Tarea de centro vinculada a la ocupación oficial de ITACA"><i class="fa-solid fa-link mr-1 text-[9px]"></i>Vinculada a: ${o.alias_de}</span>` : ''}
        </td>
        <td class="py-2.5 px-3 text-slate-600">
          <span>${o.ensenanza || '—'}</span>
        </td>
        <td class="py-2.5 px-3 text-center">${badgeOrigen}</td>
        ${tdMismaClave}
        ${tdClaveItaca}
        ${tdClaveXghc}
      </tr>
    `;
  }).join('');

  // Vincular eventos en checkboxes individuales y selección por rango (Shift+Clic)
  configurarSeleccionPorRango({
    tbody,
    selectorCheckbox: '.check-ocupacion',
    coleccionItems: state.comparativaOcupaciones,
    entidadKey: 'ocupaciones',
    onCambio: actualizarContadorOcupacionesSeleccionadas
  });
}

async function ejecutarActualizarOcupaciones() {
  const codigosSeleccionados = state.comparativaOcupaciones.filter(o => o.seleccionado).map(o => o.codigo);
  if (codigosSeleccionados.length === 0) {
    alert('Por favor, selecciona al menos una ocupación para actualizar.');
    return;
  }

  const btn = document.getElementById('btnActualizarOcupaciones');
  const originalHTML = btn ? btn.innerHTML : '';
  if (btn) {
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin mr-1"></i> Actualizando ocupaciones...`;
    btn.disabled = true;
  }

  try {
    const res = await fetch('/api/preparacion/actualizar-ocupaciones', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ codigos: codigosSeleccionados })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al actualizar ocupaciones');
    }

    const data = await res.json();

    const lineas = ['Resumen de la actualización de ocupaciones:'];
    if (data.total_anadidos > 0) {
      lineas.push(`• ${data.total_anadidos} ocupaciones nuevas de ITACA añadidas a los datos internos: ${data.anadidos.join(', ')}`);
    }
    if (data.total_actualizados > 0) {
      lineas.push(`• ${data.total_actualizados} ocupaciones coincidentes actualizadas con clave externa oficial.`);
    }
    if (data.total_actualizados_cascada > 0) {
      lineas.push(`• 🔗 ${data.total_actualizados_cascada} tareas de centro vinculadas sincronizadas en cascada: ${data.actualizados_cascada.join(', ')}`);
    }
    if (data.total_no_borrados_xghc > 0) {
      lineas.push('');
      lineas.push(`⚠️ Aviso: Las siguientes tareas seleccionadas proceden de .xghc y no se borrarán automáticamente:`);
      lineas.push(`  ${data.no_borrados_xghc.join(', ')}`);
    }

    alert(lineas.join('\n'));

    // Recargar comparativa y ocupaciones de trabajo
    await cargarComparativaOcupaciones();
    await cargarOcupacionesTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  } finally {
    if (btn) {
      btn.innerHTML = originalHTML;
      btn.disabled = false;
    }
  }
}

async function cargarOcupacionesTrabajo() {
  try {
    const res = await fetch('/api/preparacion/ocupaciones');
    if (!res.ok) throw new Error('Error al obtener ocupaciones de trabajo');
    const data = await res.json();
    state.ocupacionesTrabajo = data || [];

    const elTotal = document.getElementById('badgeOcupacionesTrabajoTotal');
    if (elTotal) elTotal.textContent = state.ocupacionesTrabajo.length;

    const badgeNav = document.getElementById('badgeConteoOcupacionesTrabajo');
    if (badgeNav) badgeNav.textContent = state.ocupacionesTrabajo.length;

    renderOcupacionesTrabajo();

    if (state.ocupacionesTrabajo.length > 0 && (!state.ocupacionActivaCodigo || !state.ocupacionesTrabajo.some(o => o.codigo === state.ocupacionActivaCodigo))) {
      await seleccionarOcupacionParaVisor(state.ocupacionesTrabajo[0].codigo);
    } else if (state.ocupacionActivaCodigo) {
      await seleccionarOcupacionParaVisor(state.ocupacionActivaCodigo);
    }
  } catch (err) {
    console.error(err);
  }
}

function renderOcupacionesTrabajo() {
  const tbody = document.getElementById('tbodyOcupacionesTrabajo');
  if (!tbody) return;

  const q = state.filtroOcupacionesTrabajoTexto;
  let filtrados = state.ocupacionesTrabajo.filter(o => {
    const vinc = o.vinculacion_itaca || {};
    const vincStr = `${vinc.nombre_oficial || ''} ${vinc.ensenanza || ''}`.toLowerCase();
    return !q ||
      (o.codigo || '').toLowerCase().includes(q) ||
      (o.nombre || '').toLowerCase().includes(q) ||
      (o.ensenanza || '').toLowerCase().includes(q) ||
      (o.clave_xghc || '').toLowerCase().includes(q) ||
      (o.clave_itaca || '').toLowerCase().includes(q) ||
      vincStr.includes(q);
  });

  const { col, asc } = state.sortOcupacionesTrabajo;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    if (col === 'vinculacion') {
      valA = (a.vinculacion_itaca?.nombre_oficial || '') + (a.vinculacion_itaca?.ensenanza || '');
      valB = (b.vinculacion_itaca?.nombre_oficial || '') + (b.vinculacion_itaca?.ensenanza || '');
    }
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" class="text-center py-8 text-slate-400">No hay ocupaciones en la base de datos interna. Actualízalas desde Importación ocupaciones o carga un fichero .xghc.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(o => {
    const claveExterna = o.clave_xghc || o.clave_itaca || '—';
    const vinc = o.vinculacion_itaca || {};

    let tdVinculacion = '';
    if (vinc.estado === 'sincronizada') {
      tdVinculacion = `
        <td class="py-2.5 px-3">
          <span class="inline-flex items-center text-[11px] font-medium text-emerald-800 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded" title="Clave externa sincronizada con el catálogo oficial de ITACA">
            <i class="fa-solid fa-circle-check text-emerald-600 mr-1.5 text-[10px]"></i>
            <span class="truncate max-w-[200px]">${vinc.nombre_oficial} (${vinc.ensenanza})</span>
          </span>
        </td>`;
    } else if (vinc.estado === 'desactualizada') {
      tdVinculacion = `
        <td class="py-2.5 px-3">
          <span class="inline-flex items-center text-[11px] font-medium text-amber-800 bg-amber-50 border border-amber-300 px-2 py-0.5 rounded" title="Clave desactualizada respecto a ITACA. Sincronízala en Importación ocupaciones.">
            <i class="fa-solid fa-triangle-exclamation text-amber-600 mr-1.5 text-[10px]"></i>
            <span class="truncate max-w-[200px]">${vinc.nombre_oficial} (${vinc.ensenanza})</span>
          </span>
        </td>`;
    } else if (vinc.estado === 'no_encontrada') {
      tdVinculacion = `
        <td class="py-2.5 px-3">
          <span class="inline-flex items-center text-[11px] font-medium text-rose-700 bg-rose-50 border border-rose-200 px-2 py-0.5 rounded" title="Esta clave externa no coincide con ninguna ocupación en ITACA">
            <i class="fa-solid fa-circle-xmark text-rose-500 mr-1.5 text-[10px]"></i>
            <span class="truncate max-w-[200px]">No reconocida en ITACA</span>
          </span>
        </td>`;
    } else {
      tdVinculacion = `
        <td class="py-2.5 px-3 text-slate-400 text-[11px] italic">
          Sin clave externa
        </td>`;
    }

    const isActive = o.codigo === state.ocupacionActivaCodigo;
    return `
      <tr class="hover:bg-slate-50 transition-colors border-b border-slate-100 cursor-pointer ${isActive ? 'active-row' : ''}" data-codigo="${o.codigo}">
        <td class="py-2.5 px-3 font-semibold text-slate-900">
          <span>${o.codigo}</span>
        </td>
        <td class="py-2 px-3">
          <input type="text" class="input-ocupacion-nombre text-xs bg-slate-50 border border-slate-300 rounded px-2.5 py-1 focus:ring-1 focus:ring-amber-500 font-semibold text-slate-900 w-full" value="${o.nombre || ''}" data-codigo="${o.codigo}">
        </td>
        <td class="py-2.5 px-3 text-slate-600">
          <span>${o.ensenanza || '—'}</span>
        </td>
        ${tdVinculacion}
        <td class="py-2.5 px-3 font-mono text-[11px] text-slate-700 font-semibold truncate max-w-[240px]" title="${claveExterna}">
          ${claveExterna}
        </td>
        <td class="py-2 px-2 text-center" id="syncStatusOcupacion-${o.codigo}">
          <i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs" title="Sincronizado"></i>
        </td>
      </tr>
    `;
  }).join('');

  // Eventos de edición inline y selección de fila
  filtrados.forEach(o => {
    const row = tbody.querySelector(`tr[data-codigo="${CSS.escape(o.codigo)}"]`);
    if (!row) return;

    row.addEventListener('click', (e) => {
      if (e.target.closest('label, select, button')) return;
      seleccionarOcupacionParaVisor(o.codigo);
    });

    const inputNombre = row.querySelector('.input-ocupacion-nombre');
    inputNombre?.addEventListener('focus', () => {
      seleccionarOcupacionParaVisor(o.codigo);
    });
    inputNombre?.addEventListener('change', async (e) => {
      await guardarCambioOcupacion(o.codigo, { nombre: e.target.value });
    });
  });
}

async function seleccionarOcupacionParaVisor(codigo) {
  state.ocupacionActivaCodigo = codigo;
  document.querySelectorAll('#tbodyOcupacionesTrabajo tr').forEach(tr => {
    if (tr.getAttribute('data-codigo') === codigo) {
      tr.classList.add('active-row');
    } else {
      tr.classList.remove('active-row');
    }
  });

  try {
    const res = await fetch(`/api/preparacion/ocupaciones/plantilla/${encodeURIComponent(codigo)}`);
    if (!res.ok) throw new Error(`HTTP ${res.status} al cargar plantilla de la ocupación`);
    state.plantillaOcupacionActiva = await res.json();
    renderPlantillaOcupacionPeñalara();
  } catch (err) {
    console.error(err);
    const container = document.getElementById('penalaraGridOcupacionContainer');
    if (container) {
      container.innerHTML = `<div class="col-span-full p-3 text-[11px] text-rose-600 text-center bg-rose-50">${err.message}</div>`;
    }
  }
}

function renderPlantillaOcupacionPeñalara() {
  const p = state.plantillaOcupacionActiva;
  if (!p) return;

  const elTitulo = document.getElementById('panelOcupacionTitulo');
  if (elTitulo) elTitulo.textContent = p.ocupacion_codigo;
  const elSub = document.getElementById('panelOcupacionSubtitulo');
  if (elSub) {
    const partes = [p.ocupacion_nombre, p.ensenanza ? `Ens.: ${p.ensenanza}` : ''].filter(Boolean);
    elSub.textContent = partes.join(' • ') || '—';
  }

  const container = document.getElementById('penalaraGridOcupacionContainer');
  if (!container) return;

  container.innerHTML = construirHtmlRejillaPenalara(p, ICONOS_PEÑALARA, true);

  container.querySelector('#headerAllCells')?.addEventListener('click', async () => {
    await cambiarBloqueOcupacion('todo');
  });

  container.querySelectorAll('.penalara-header[data-col-dia]').forEach(el => {
    el.addEventListener('click', async () => {
      const dia = parseInt(el.getAttribute('data-col-dia'), 10);
      await cambiarBloqueOcupacion('columna', dia);
    });
  });

  container.querySelectorAll('.penalara-cell-idx[data-row-num]').forEach(el => {
    el.addEventListener('click', async () => {
      const sesNum = parseInt(el.getAttribute('data-row-num'), 10);
      await cambiarBloqueOcupacion('fila', sesNum);
    });
  });

  container.querySelectorAll('.penalara-cell').forEach(cell => {
    cell.addEventListener('click', async () => {
      const dia = parseInt(cell.getAttribute('data-dia'), 10);
      const tramoIdx = parseInt(cell.getAttribute('data-tramo'), 10);
      await alternarCeldaPlantillaOcupacion(dia, tramoIdx, cell);
    });
  });
}

async function cambiarBloqueOcupacion(tipo, valor = null) {
  if (!state.ocupacionActivaCodigo) return;
  try {
    const res = await fetch(`/api/preparacion/ocupaciones/plantilla/${encodeURIComponent(state.ocupacionActivaCodigo)}/bloque`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tipo, valor })
    });
    if (!res.ok) throw new Error('Error al cambiar en lote');
    await seleccionarOcupacionParaVisor(state.ocupacionActivaCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function alternarCeldaPlantillaOcupacion(dia, tramoIdx, cellElem) {
  if (!state.ocupacionActivaCodigo) return;
  try {
    const res = await fetch(`/api/preparacion/ocupaciones/plantilla/${encodeURIComponent(state.ocupacionActivaCodigo)}/alternar`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dia, tramo_idx: tramoIdx })
    });
    if (!res.ok) throw new Error('Error al actualizar disponibilidad');
    const data = await res.json();
    const nuevoEstado = data.nuevo_estado;

    cellElem.setAttribute('data-estado', nuevoEstado);
    cellElem.innerHTML = ICONOS_PEÑALARA[nuevoEstado] || ICONOS_PEÑALARA.disponible;

    if (state.plantillaOcupacionActiva) {
      const fila = state.plantillaOcupacionActiva.filas.find(f => f.tramo_idx === tramoIdx);
      if (fila) fila.dias[String(dia)] = nuevoEstado;
    }
  } catch (err) {
    console.error(err);
  }
}

async function aplicarPatronOcupacion(patron) {
  if (!state.ocupacionActivaCodigo) {
    alert('Selecciona una ocupación primero.');
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/ocupaciones/plantilla/${encodeURIComponent(state.ocupacionActivaCodigo)}/patron`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ patron })
    });
    if (!res.ok) throw new Error('Error al aplicar patrón');
    await seleccionarOcupacionParaVisor(state.ocupacionActivaCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function guardarCambioOcupacion(codigo, payload) {
  const syncIcon = document.getElementById(`syncStatusOcupacion-${codigo}`);
  if (syncIcon) {
    syncIcon.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-amber-500 text-xs"></i>`;
  }

  try {
    const res = await fetch(`/api/preparacion/ocupaciones/${codigo}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Error al guardar cambio en ocupación');

    const item = state.ocupacionesTrabajo.find(o => o.codigo === codigo);
    if (item) {
      Object.assign(item, payload);
    }

    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-check text-emerald-500 text-xs" title="Guardado con éxito"></i>`;
      setTimeout(() => {
        syncIcon.innerHTML = `<i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs"></i>`;
      }, 2000);
    }

    // Actualizar también la comparativa en memoria si existe
    const itemComp = state.comparativaOcupaciones.find(o => o.codigo === codigo);
    if (itemComp) {
      Object.assign(itemComp, payload);
    }
  } catch (err) {
    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-rose-500 text-xs" title="Error"></i>`;
    }
    console.error(err);
  }
}


// ============================================================================
// MÓDULO: COMPARATIVA Y EDICIÓN DE AULAS (ITACA vs .XGHC)
// ============================================================================

function actualizarIconosSortComparativaAulas() {
  const { col, asc } = state.sortComparativaAulas;
  const cols = ['codigo', 'nombre', 'capacidad', 'observaciones', 'origen', 'misma_clave', 'clave_itaca', 'clave_xghc'];
  cols.forEach(c => {
    const icon = document.getElementById(`sort-icon-aula-${c}`);
    if (!icon) return;
    if (c === col) {
      icon.className = asc ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs' : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
}

function ordenarComparativaAulas(col) {
  if (state.sortComparativaAulas.col === col) {
    state.sortComparativaAulas.asc = !state.sortComparativaAulas.asc;
  } else {
    state.sortComparativaAulas.col = col;
    state.sortComparativaAulas.asc = true;
  }
  actualizarIconosSortComparativaAulas();
  renderComparativaAulas();
}

function actualizarIconosSortAulasTrabajo() {
  const { col, asc } = state.sortAulasTrabajo;
  const cols = ['codigo', 'abreviatura', 'clave_xghc', 'dedicada', 'en_conjuntos'];
  cols.forEach(c => {
    const icon = document.getElementById(`sort-icon-aulatrab-${c}`);
    if (!icon) return;
    if (c === col) {
      icon.className = asc ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs' : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
}

function ordenarAulasTrabajo(col) {
  if (state.sortAulasTrabajo.col === col) {
    state.sortAulasTrabajo.asc = !state.sortAulasTrabajo.asc;
  } else {
    state.sortAulasTrabajo.col = col;
    state.sortAulasTrabajo.asc = true;
  }
  actualizarIconosSortAulasTrabajo();
  renderAulasTrabajo();
}

function actualizarContadorAulasSeleccionadas() {
  const total = state.comparativaAulas.length;
  const seleccionados = state.comparativaAulas.filter(a => a.seleccionado).length;

  const badgeBtn = document.getElementById('badgeNumAulasSeleccionadas');
  if (badgeBtn) badgeBtn.textContent = seleccionados;

  const badgeTab = document.getElementById('badgeConteoAulas');
  if (badgeTab) badgeTab.textContent = total;

  const chkAll = document.getElementById('checkSelectAllAulas');
  if (chkAll && total > 0) {
    chkAll.checked = state.comparativaAulas.every(a => a.seleccionado);
  }
}

async function cargarComparativaAulas() {
  try {
    const res = await fetch('/api/preparacion/comparativa-aulas');
    if (!res.ok) throw new Error('Error al obtener comparativa de aulas');
    const data = await res.json();

    const aulas = data.aulas || [];
    // Preservar estado de selección previo si existía
    const mapaSeleccion = new Map((state.comparativaAulas || []).map(a => [a.codigo, a.seleccionado]));
    state.comparativaAulas = aulas.map(a => ({
      ...a,
      seleccionado: mapaSeleccion.has(a.codigo) ? mapaSeleccion.get(a.codigo) : true
    }));

    // Métricas
    const conteo = data.conteo || {};
    const elAmbos = document.getElementById('metricaAulasAmbos');
    if (elAmbos) elAmbos.textContent = conteo.en_ambos ?? conteo.ambos ?? 0;

    const elItaca = document.getElementById('metricaAulasSoloItaca');
    if (elItaca) elItaca.textContent = conteo.solo_itaca ?? 0;

    const elXghc = document.getElementById('metricaAulasSoloXghc');
    if (elXghc) elXghc.textContent = conteo.solo_xghc ?? 0;

    actualizarContadorAulasSeleccionadas();
    renderComparativaAulas();
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyComparativaAulas');
    if (tbody) {
      tbody.innerHTML = `
        <tr><td colspan="9" class="text-center py-6 text-rose-500 font-medium">Error al cargar comparativa de aulas: ${err.message}</td></tr>
      `;
    }
  }
}

function renderComparativaAulas() {
  const tbody = document.getElementById('tbodyComparativaAulas');
  if (!tbody) return;

  const q = state.filtroAulasTexto;
  const origen = state.filtroAulasOrigen;

  let filtrados = state.comparativaAulas.filter(a => {
    const matchesTexto = !q ||
      (a.codigo || '').toLowerCase().includes(q) ||
      (a.nombre || '').toLowerCase().includes(q) ||
      (a.observaciones || '').toLowerCase().includes(q) ||
      (a.clave_itaca || '').toLowerCase().includes(q) ||
      (a.clave_xghc || '').toLowerCase().includes(q);

    let matchesOrigen = true;
    if (origen === 'ambos') {
      matchesOrigen = a.origen === 'ambos';
    } else if (origen === 'solo_itaca') {
      matchesOrigen = a.origen === 'solo_itaca';
    } else if (origen === 'solo_xghc') {
      matchesOrigen = a.origen === 'solo_xghc';
    } else if (origen === 'misma_clave_si') {
      matchesOrigen = a.origen === 'ambos' && a.misma_clave === true;
    } else if (origen === 'misma_clave_no') {
      matchesOrigen = a.origen === 'ambos' && a.misma_clave === false;
    }

    return matchesTexto && matchesOrigen;
  });

  const { col, asc } = state.sortComparativaAulas;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    if (col === 'capacidad') {
      valA = Number(valA) || 0;
      valB = Number(valB) || 0;
      return asc ? valA - valB : valB - valA;
    }
    if (col === 'misma_clave') {
      valA = a.misma_clave === true ? '2' : a.misma_clave === false ? '1' : '0';
      valB = b.misma_clave === true ? '2' : b.misma_clave === false ? '1' : '0';
    } else if (col === 'grupos_asociados') {
      valA = (a.grupos_asociados || []).join(', ');
      valB = (b.grupos_asociados || []).join(', ');
    }
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center py-8 text-slate-400">No hay aulas que coincidan con los filtros aplicados.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(a => {
    let badgeOrigen = '';
    let tdMismaClave = '';
    let tdClaveItaca = '';
    let tdClaveXghc = '';

    if (a.origen === 'ambos') {
      const coincide = (a.misma_clave === true) || (
        a.misma_clave === undefined &&
        Boolean(a.clave_itaca && a.clave_xghc && a.clave_itaca !== '—' && a.clave_xghc !== '—' && a.clave_itaca.trim() === a.clave_xghc.trim())
      );

      if (coincide) {
        badgeOrigen = `<span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> Si</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${a.clave_itaca}">${a.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${a.clave_xghc}">${a.clave_xghc}</span></td>`;
      } else {
        badgeOrigen = `<span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-triangle-exclamation mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-xmark mr-1 text-[10px]"></i> No</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${a.clave_itaca}">${a.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${a.clave_xghc}">${a.clave_xghc}</span></td>`;
      }
    } else if (a.origen === 'solo_itaca') {
      badgeOrigen = `<span class="bg-sky-100 text-sky-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-cloud-arrow-down mr-1 text-[10px]"></i> ITACA</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-600 truncate max-w-[240px]" title="${a.clave_itaca}">${a.clave_itaca}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-400">${a.clave_xghc || '—'}</td>`;
    } else {
      badgeOrigen = `<span class="bg-amber-100 text-amber-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-file-lines mr-1 text-[10px]"></i> .xghc</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-400">${a.clave_itaca || '—'}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-600 truncate max-w-[240px]" title="${a.clave_xghc}">${a.clave_xghc}</td>`;
    }

    return `
      <tr class="hover:bg-slate-50 transition-colors ${a.seleccionado ? 'bg-amber-50/30' : ''}">
        <td class="py-2.5 px-3 text-center cursor-pointer">
          <input type="checkbox" class="check-aula rounded text-amber-600 focus:ring-amber-500 cursor-pointer" data-codigo="${a.codigo}" ${a.seleccionado ? 'checked' : ''} title="Shift+Clic para seleccionar rango">
        </td>
        <td class="py-2.5 px-3 font-semibold text-slate-900">
          <span>${a.codigo}</span>
        </td>
        <td class="py-2.5 px-4 font-medium text-slate-800">
          <span>${a.nombre || '—'}</span>
        </td>
        <td class="py-2.5 px-3 text-center text-slate-700">
          <span>${a.capacidad > 0 ? a.capacidad : '—'}</span>
        </td>
        <td class="py-2.5 px-4 text-slate-500 text-[11px]">
          <span>${a.observaciones || '—'}</span>
        </td>
        <td class="py-2.5 px-3 text-center">${badgeOrigen}</td>
        ${tdMismaClave}
        ${tdClaveItaca}
        ${tdClaveXghc}
      </tr>
    `;
  }).join('');

  // Vincular eventos en checkboxes individuales y selección por rango (Shift+Clic)
  configurarSeleccionPorRango({
    tbody,
    selectorCheckbox: '.check-aula',
    coleccionItems: state.comparativaAulas,
    entidadKey: 'aulas',
    onCambio: actualizarContadorAulasSeleccionadas
  });
}

async function ejecutarActualizarAulas() {
  const codigosSeleccionados = state.comparativaAulas.filter(a => a.seleccionado).map(a => a.codigo);
  if (codigosSeleccionados.length === 0) {
    alert('Por favor, selecciona al menos una aula para actualizar.');
    return;
  }

  const btn = document.getElementById('btnActualizarAulas');
  const originalHTML = btn ? btn.innerHTML : '';
  if (btn) {
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin mr-1"></i> Actualizando aulas...`;
    btn.disabled = true;
  }

  try {
    const res = await fetch('/api/preparacion/actualizar-aulas', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ codigos: codigosSeleccionados })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al actualizar aulas');
    }

    const data = await res.json();

    const lineas = ['Resumen de la actualización de aulas:'];
    if (data.total_anadidos > 0) {
      lineas.push(`• ${data.total_anadidos} aulas nuevas de ITACA añadidas a los datos internos: ${data.anadidos.join(', ')}`);
    }
    if (data.total_actualizados > 0) {
      lineas.push(`• ${data.total_actualizados} aulas actualizadas con su clave externa oficial de ITACA: ${data.actualizados.join(', ')}`);
    }
    if (data.total_no_borrados_xghc > 0) {
      lineas.push(`• ${data.total_no_borrados_xghc} aulas exclusivas de .xghc NO se han eliminado: ${data.no_borrados_xghc.join(', ')}`);
    }

    alert(lineas.join('\n'));

    // Recargar datos actualizados
    await cargarComparativaAulas();
    await cargarAulasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  } finally {
    if (btn) {
      btn.innerHTML = originalHTML;
      btn.disabled = false;
    }
  }
}

async function cargarAulasTrabajo() {
  try {
    const res = await fetch('/api/preparacion/aulas');
    if (!res.ok) throw new Error('Error al obtener aulas de trabajo');
    const data = await res.json();
    state.aulasTrabajo = Array.isArray(data) ? data : (data.aulas || []);

    const badgeTotal = document.getElementById('badgeAulasTrabajoTotal');
    if (badgeTotal) badgeTotal.textContent = state.aulasTrabajo.length;

    const badgeNav = document.getElementById('badgeConteoAulasTrabajo');
    if (badgeNav) badgeNav.textContent = state.aulasTrabajo.length;

    renderAulasTrabajo();

    if (state.aulasTrabajo.length > 0 && (!state.aulaActivaCodigo || !state.aulasTrabajo.some(a => a.codigo === state.aulaActivaCodigo))) {
      await seleccionarAulaParaVisor(state.aulasTrabajo[0].codigo);
    } else if (state.aulaActivaCodigo) {
      await seleccionarAulaParaVisor(state.aulaActivaCodigo);
    }
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyAulasTrabajo');
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="7" class="text-center py-6 text-rose-500 font-medium">Error al cargar aulas de trabajo: ${err.message}</td></tr>`;
    }
  }
}

function renderAulasTrabajo() {
  const tbody = document.getElementById('tbodyAulasTrabajo');
  if (!tbody) return;

  // Mapa de respaldo desde state.conjuntosAulasTrabajo
  const aulaConjuntosMap = {};
  (state.conjuntosAulasTrabajo || []).forEach(c => {
    const cNom = c.nombre || c.codigo;
    (c.aulas || []).forEach(item => {
      const aCod = typeof item === 'string' ? item : (item?.codigo || item?.aula || '');
      if (aCod) {
        if (!aulaConjuntosMap[aCod]) aulaConjuntosMap[aCod] = [];
        if (!aulaConjuntosMap[aCod].includes(cNom)) aulaConjuntosMap[aCod].push(cNom);
      }
    });
  });

  state.aulasTrabajo.forEach(a => {
    if (!Array.isArray(a.conjuntos) || a.conjuntos.length === 0) {
      a.conjuntos = aulaConjuntosMap[a.codigo] || [];
    }
    a.en_conjuntos = (a.conjuntos || []).join(', ');
  });

  const q = state.filtroAulasTrabajoTexto;
  let filtrados = state.aulasTrabajo.filter(a => {
    return !q ||
      (a.codigo || '').toLowerCase().includes(q) ||
      (a.abreviatura || '').toLowerCase().includes(q) ||
      (a.nombre || '').toLowerCase().includes(q) ||
      (a.clave_xghc || '').toLowerCase().includes(q) ||
      (a.en_conjuntos || '').toLowerCase().includes(q);
  });

  const { col, asc } = state.sortAulasTrabajo;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" class="text-center py-8 text-slate-400">No se encontraron aulas en la base de datos interna.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(a => {
    const claveExterna = a.clave_xghc || a.clave_itaca || '—';
    const isActive = a.codigo === state.aulaActivaCodigo;
    const conjuntos = Array.isArray(a.conjuntos) ? a.conjuntos : [];
    const conjuntosHtml = conjuntos.length > 0
      ? `<div class="flex flex-wrap gap-1">${conjuntos.map(c => `<span class="inline-block px-1.5 py-0.5 rounded bg-indigo-50 text-indigo-800 border border-indigo-200 text-[10px] font-semibold">${escapeHtml(c)}</span>`).join('')}</div>`
      : `<span class="text-slate-400 text-[11px]">—</span>`;
    return `
      <tr class="hover:bg-slate-50 transition-colors border-b border-slate-100 cursor-pointer ${isActive ? 'active-row' : ''}" data-codigo="${a.codigo}">
        <td class="py-2 px-3">
          <input type="text" class="input-aula-codigo text-xs bg-slate-50 border border-slate-300 rounded px-2.5 py-1 focus:ring-1 focus:ring-amber-500 font-bold text-slate-900 w-44" value="${a.codigo}" data-original="${a.codigo}" title="Modifica el código del aula (Enter para guardar)">
        </td>
        <td class="py-2 px-3">
          <input type="text" class="input-aula-abreviatura text-xs bg-slate-50 border border-slate-300 rounded px-2.5 py-1 focus:ring-1 focus:ring-amber-500 font-medium text-slate-900 w-full" value="${(a.abreviatura || a.nombre || '').replace(/"/g, '&quot;')}" data-codigo="${a.codigo}" title="Abreviatura del aula">
        </td>
        <td class="py-2.5 px-3 font-mono text-[11px] text-slate-700 font-semibold truncate max-w-[280px]" title="${claveExterna}">
          ${claveExterna}
        </td>
        <td class="py-2.5 px-3 text-center">
          <label class="inline-flex items-center space-x-1.5 cursor-pointer">
            <input type="checkbox" class="check-aula-dedicada rounded text-teal-600 focus:ring-teal-500 cursor-pointer" ${a.dedicada ? 'checked' : ''} data-codigo="${a.codigo}">
            <span class="text-[11px] font-semibold ${a.dedicada ? 'text-emerald-700' : 'text-slate-500'}">${a.dedicada ? 'Sí' : 'No'}</span>
          </label>
        </td>
        <td class="py-2.5 px-3">
          ${conjuntosHtml}
        </td>
        <td class="py-2 px-2 text-center" id="syncStatusAula-${a.codigo}">
          <i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs" title="Sincronizado"></i>
        </td>
      </tr>
    `;
  }).join('');

  // Eventos de edición inline y selección de fila
  filtrados.forEach(a => {
    const row = tbody.querySelector(`tr[data-codigo="${CSS.escape(a.codigo)}"]`);
    if (!row) return;

    row.addEventListener('click', (e) => {
      if (e.target.closest('label, select, button') || e.target.type === 'checkbox') return;
      seleccionarAulaParaVisor(a.codigo);
    });

    // Renombrar código
    const inputCodigo = row.querySelector('.input-aula-codigo');
    inputCodigo?.addEventListener('focus', () => {
      seleccionarAulaParaVisor(a.codigo);
    });
    inputCodigo?.addEventListener('change', async (e) => {
      const nuevoCodigo = e.target.value.trim();
      const original = inputCodigo.dataset.original;
      if (!nuevoCodigo || nuevoCodigo === original) return;
      await guardarCambioAula(original, { nuevo_codigo: nuevoCodigo, nombre: nuevoCodigo });
    });

    // Abreviatura
    const inputAbrev = row.querySelector('.input-aula-abreviatura');
    inputAbrev?.addEventListener('focus', () => {
      seleccionarAulaParaVisor(a.codigo);
    });
    inputAbrev?.addEventListener('change', async (e) => {
      await guardarCambioAula(a.codigo, { abreviatura: e.target.value });
    });

    // Dedicada
    const checkDedicada = row.querySelector('.check-aula-dedicada');
    checkDedicada?.addEventListener('change', async (e) => {
      await guardarCambioAula(a.codigo, { dedicada: e.target.checked });
      const labelSpan = checkDedicada.nextElementSibling;
      if (labelSpan) {
        labelSpan.textContent = e.target.checked ? 'Sí' : 'No';
        labelSpan.className = `text-[11px] font-semibold ${e.target.checked ? 'text-emerald-700' : 'text-slate-500'}`;
      }
    });
  });
}

async function seleccionarAulaParaVisor(codigo) {
  state.aulaActivaCodigo = codigo;
  document.querySelectorAll('#tbodyAulasTrabajo tr').forEach(tr => {
    if (tr.getAttribute('data-codigo') === codigo) {
      tr.classList.add('active-row');
    } else {
      tr.classList.remove('active-row');
    }
  });

  try {
    const res = await fetch(`/api/preparacion/aulas/plantilla/${encodeURIComponent(codigo)}`);
    if (!res.ok) throw new Error(`HTTP ${res.status} al cargar plantilla del aula`);
    state.plantillaAulaActiva = await res.json();
    renderPlantillaAulaPeñalara();
  } catch (err) {
    console.error(err);
    const container = document.getElementById('penalaraGridAulaContainer');
    if (container) {
      container.innerHTML = `<div class="col-span-full p-3 text-[11px] text-rose-600 text-center bg-rose-50">${err.message}</div>`;
    }
  }
}

function renderPlantillaAulaPeñalara() {
  const p = state.plantillaAulaActiva;
  if (!p) return;

  const elTitulo = document.getElementById('panelAulaTitulo');
  if (elTitulo) elTitulo.textContent = `${p.aula_codigo}${p.abreviatura && p.abreviatura !== p.aula_codigo ? ` (${p.abreviatura})` : ''}`;
  const elSub = document.getElementById('panelAulaSubtitulo');
  if (elSub) {
    elSub.textContent = p.dedicada ? 'Tipo: Dedicada' : 'Tipo: General';
  }

  const container = document.getElementById('penalaraGridAulaContainer');
  if (!container) return;

  container.innerHTML = construirHtmlRejillaPenalara(p, ICONOS_AULA);

  container.querySelector('#headerAllCells')?.addEventListener('click', async () => {
    await cambiarBloqueAula('todo');
  });

  container.querySelectorAll('.penalara-header[data-col-dia]').forEach(el => {
    el.addEventListener('click', async () => {
      const dia = parseInt(el.getAttribute('data-col-dia'), 10);
      await cambiarBloqueAula('columna', dia);
    });
  });

  container.querySelectorAll('.penalara-cell-idx[data-row-num]').forEach(el => {
    el.addEventListener('click', async () => {
      const sesNum = parseInt(el.getAttribute('data-row-num'), 10);
      await cambiarBloqueAula('fila', sesNum);
    });
  });

  container.querySelectorAll('.penalara-cell').forEach(cell => {
    cell.addEventListener('click', async () => {
      const dia = parseInt(cell.getAttribute('data-dia'), 10);
      const tramoIdx = parseInt(cell.getAttribute('data-tramo'), 10);
      await alternarCeldaPlantillaAula(dia, tramoIdx, cell);
    });
  });
}

async function cambiarBloqueAula(tipo, valor = null) {
  if (!state.aulaActivaCodigo) return;
  try {
    const res = await fetch(`/api/preparacion/aulas/plantilla/${encodeURIComponent(state.aulaActivaCodigo)}/bloque`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tipo, valor })
    });
    if (!res.ok) throw new Error('Error al cambiar en lote');
    await seleccionarAulaParaVisor(state.aulaActivaCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function alternarCeldaPlantillaAula(dia, tramoIdx, cellElem) {
  if (!state.aulaActivaCodigo) return;
  try {
    const res = await fetch(`/api/preparacion/aulas/plantilla/${encodeURIComponent(state.aulaActivaCodigo)}/alternar`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dia, tramo_idx: tramoIdx })
    });
    if (!res.ok) throw new Error('Error al actualizar disponibilidad');
    const data = await res.json();
    const nuevoEstado = data.nuevo_estado;

    cellElem.setAttribute('data-estado', nuevoEstado);
    cellElem.innerHTML = ICONOS_AULA[nuevoEstado] || ICONOS_AULA.disponible;

    if (state.plantillaAulaActiva) {
      const fila = state.plantillaAulaActiva.filas.find(f => f.tramo_idx === tramoIdx);
      if (fila) fila.dias[String(dia)] = nuevoEstado;
    }
  } catch (err) {
    console.error(err);
  }
}

async function aplicarPatronAula(patron) {
  if (!state.aulaActivaCodigo) {
    alert('Selecciona un aula primero.');
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/aulas/plantilla/${encodeURIComponent(state.aulaActivaCodigo)}/patron`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ patron })
    });
    if (!res.ok) throw new Error('Error al aplicar patrón');
    await seleccionarAulaParaVisor(state.aulaActivaCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function guardarCambioAula(codigoOriginal, payload) {
  const syncIcon = document.getElementById(`syncStatusAula-${codigoOriginal}`);
  if (syncIcon) {
    syncIcon.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-amber-500 text-xs"></i>`;
  }

  try {
    const res = await fetch(`/api/preparacion/aulas/${encodeURIComponent(codigoOriginal)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al guardar cambio en aula');
    }

    const data = await res.json();
    const codigoFinal = data.codigo || payload.nuevo_codigo || codigoOriginal;

    // Si se renombró el código
    if (payload.nuevo_codigo && payload.nuevo_codigo !== codigoOriginal) {
      await cargarAulasTrabajo();
      await cargarComparativaAulas();
      return;
    }

    const item = state.aulasTrabajo.find(a => a.codigo === codigoOriginal);
    if (item) {
      Object.assign(item, payload);
    }

    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-check text-emerald-500 text-xs" title="Guardado con éxito"></i>`;
      setTimeout(() => {
        syncIcon.innerHTML = `<i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs"></i>`;
      }, 2000);
    }

    // Actualizar también la comparativa en memoria si existe
    const itemComp = state.comparativaAulas.find(a => a.codigo === codigoOriginal);
    if (itemComp) {
      Object.assign(itemComp, payload);
    }
  } catch (err) {
    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-rose-500 text-xs" title="Error"></i>`;
    }
    alert(`Error al actualizar aula: ${err.message}`);
    await cargarAulasTrabajo();
  }
}


// ============================================================================
// MÓDULO: COMPARATIVA Y EDICIÓN DE MATERIAS (ITACA vs .XGHC)
// ============================================================================

function actualizarIconosSortComparativaMaterias() {
  const { col, asc } = state.sortComparativaMaterias;
  const cols = ['codigo', 'nombre', 'departamento', 'curso_nombre', 'origen', 'misma_clave', 'clave_itaca', 'clave_xghc'];
  cols.forEach(c => {
    const idKey = c === 'curso_nombre' ? 'curso' : c;
    const icon = document.getElementById(`sort-icon-materia-${idKey}`);
    if (!icon) return;
    if (c === col) {
      icon.className = asc ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs' : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
}

function ordenarComparativaMaterias(col) {
  if (state.sortComparativaMaterias.col === col) {
    state.sortComparativaMaterias.asc = !state.sortComparativaMaterias.asc;
  } else {
    state.sortComparativaMaterias.col = col;
    state.sortComparativaMaterias.asc = true;
  }
  actualizarIconosSortComparativaMaterias();
  renderComparativaMaterias();
}

function actualizarIconosSortMateriasTrabajo() {
  const { col, asc } = state.sortMateriasTrabajo;
  const cols = ['codigo', 'abreviatura', 'nombre_completo', 'clave_xghc', 'departamento', 'curso_nombre'];
  cols.forEach(c => {
    const idKey = c === 'curso_nombre' ? 'curso' : c;
    const icon = document.getElementById(`sort-icon-mattrab-${idKey}`);
    if (!icon) return;
    if (c === col) {
      icon.className = asc ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs' : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
}

function ordenarMateriasTrabajo(col) {
  if (state.sortMateriasTrabajo.col === col) {
    state.sortMateriasTrabajo.asc = !state.sortMateriasTrabajo.asc;
  } else {
    state.sortMateriasTrabajo.col = col;
    state.sortMateriasTrabajo.asc = true;
  }
  actualizarIconosSortMateriasTrabajo();
  renderMateriasTrabajo();
}

function actualizarContadorMateriasSeleccionadas() {
  const selCount = state.comparativaMaterias.filter(m => m.seleccionado).length;
  const badgeSel = document.getElementById('badgeNumMateriasSeleccionadas');
  if (badgeSel) badgeSel.textContent = selCount;

  const q = state.filtroMateriasTexto;
  const origen = state.filtroMateriasOrigen;
  const visibles = state.comparativaMaterias.filter(m => {
    const matchesTexto = !q ||
      (m.codigo || '').toLowerCase().includes(q) ||
      (m.nombre || '').toLowerCase().includes(q) ||
      (m.departamento || '').toLowerCase().includes(q) ||
      (m.curso_codigo || '').toLowerCase().includes(q) ||
      (m.curso_nombre || '').toLowerCase().includes(q) ||
      (m.clave_itaca || '').toLowerCase().includes(q) ||
      (m.clave_xghc || '').toLowerCase().includes(q);

    let matchesOrigen = true;
    if (origen === 'ambos') matchesOrigen = m.origen === 'ambos';
    else if (origen === 'solo_itaca') matchesOrigen = m.origen === 'solo_itaca';
    else if (origen === 'solo_xghc') matchesOrigen = m.origen === 'solo_xghc';
    else if (origen === 'misma_clave_si') matchesOrigen = m.origen === 'ambos' && m.misma_clave === true;
    else if (origen === 'misma_clave_no') matchesOrigen = m.origen === 'ambos' && m.misma_clave === false;

    return matchesTexto && matchesOrigen;
  });

  const checkAll = document.getElementById('checkSelectAllMaterias');
  if (checkAll) {
    const todosVisiblesSeleccionados = visibles.length > 0 && visibles.every(m => m.seleccionado);
    checkAll.checked = todosVisiblesSeleccionados;
  }
}

async function cargarComparativaMaterias() {
  try {
    const res = await fetch('/api/preparacion/comparativa-materias');
    if (!res.ok) throw new Error('Error al obtener comparativa de materias');
    const data = await res.json();

    const materias = data.materias || [];
    const mapaSeleccion = new Map((state.comparativaMaterias || []).map(m => [m.codigo, m.seleccionado]));
    state.comparativaMaterias = materias.map(m => ({
      ...m,
      seleccionado: mapaSeleccion.has(m.codigo) ? mapaSeleccion.get(m.codigo) : true
    }));

    // Métricas
    const conteo = data.conteo || {};
    const elAmbos = document.getElementById('metricaMateriasAmbos');
    if (elAmbos) elAmbos.textContent = conteo.en_ambos ?? conteo.ambos ?? 0;

    const elItaca = document.getElementById('metricaMateriasSoloItaca');
    if (elItaca) elItaca.textContent = conteo.solo_itaca ?? 0;

    const elXghc = document.getElementById('metricaMateriasSoloXghc');
    if (elXghc) elXghc.textContent = conteo.solo_xghc ?? 0;

    const badgeNav = document.getElementById('badgeConteoMaterias');
    if (badgeNav) badgeNav.textContent = conteo.en_ambos ?? conteo.ambos ?? state.comparativaMaterias.length;

    actualizarContadorMateriasSeleccionadas();
    renderComparativaMaterias();
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyComparativaMaterias');
    if (tbody) {
      tbody.innerHTML = `
        <tr><td colspan="9" class="text-center py-6 text-rose-500 font-medium">Error al cargar comparativa de materias: ${err.message}</td></tr>
      `;
    }
  }
}

function renderComparativaMaterias() {
  const tbody = document.getElementById('tbodyComparativaMaterias');
  if (!tbody) return;

  const q = state.filtroMateriasTexto;
  const origen = state.filtroMateriasOrigen;

  let filtrados = state.comparativaMaterias.filter(m => {
    const matchesTexto = !q ||
      (m.codigo || '').toLowerCase().includes(q) ||
      (m.nombre || '').toLowerCase().includes(q) ||
      (m.departamento || '').toLowerCase().includes(q) ||
      (m.curso_codigo || '').toLowerCase().includes(q) ||
      (m.curso_nombre || '').toLowerCase().includes(q) ||
      (m.clave_itaca || '').toLowerCase().includes(q) ||
      (m.clave_xghc || '').toLowerCase().includes(q);

    let matchesOrigen = true;
    if (origen === 'ambos') {
      matchesOrigen = m.origen === 'ambos';
    } else if (origen === 'solo_itaca') {
      matchesOrigen = m.origen === 'solo_itaca';
    } else if (origen === 'solo_xghc') {
      matchesOrigen = m.origen === 'solo_xghc';
    } else if (origen === 'misma_clave_si') {
      matchesOrigen = m.origen === 'ambos' && m.misma_clave === true;
    } else if (origen === 'misma_clave_no') {
      matchesOrigen = m.origen === 'ambos' && m.misma_clave === false;
    }

    return matchesTexto && matchesOrigen;
  });

  const { col, asc } = state.sortComparativaMaterias;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    if (col === 'misma_clave') {
      valA = a.misma_clave === true ? '2' : a.misma_clave === false ? '1' : '0';
      valB = b.misma_clave === true ? '2' : b.misma_clave === false ? '1' : '0';
    } else if (col === 'grupos_asociados') {
      valA = (a.grupos_asociados || []).join(', ');
      valB = (b.grupos_asociados || []).join(', ');
    }
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center py-8 text-slate-400">No hay materias que coincidan con los filtros aplicados.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(m => {
    let badgeOrigen = '';
    let tdMismaClave = '';
    let tdClaveItaca = '';
    let tdClaveXghc = '';

    if (m.origen === 'ambos') {
      const coincide = (m.misma_clave === true) || (
        m.misma_clave === undefined &&
        Boolean(m.clave_itaca && m.clave_xghc && m.clave_itaca !== '—' && m.clave_xghc !== '—' && m.clave_itaca.trim() === m.clave_xghc.trim())
      );

      if (coincide) {
        badgeOrigen = `<span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> Si</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${m.clave_itaca}">${m.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${m.clave_xghc}">${m.clave_xghc}</span></td>`;
      } else {
        badgeOrigen = `<span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-triangle-exclamation mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-xmark mr-1 text-[10px]"></i> No</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${m.clave_itaca}">${m.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-4"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${m.clave_xghc}">${m.clave_xghc}</span></td>`;
      }
    } else if (m.origen === 'solo_itaca') {
      badgeOrigen = `<span class="bg-sky-100 text-sky-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-cloud-arrow-down mr-1 text-[10px]"></i> ITACA</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-600 truncate max-w-[240px]" title="${m.clave_itaca}">${m.clave_itaca}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-400">${m.clave_xghc || '—'}</td>`;
    } else {
      badgeOrigen = `<span class="bg-amber-100 text-amber-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-file-lines mr-1 text-[10px]"></i> .xghc</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-400">${m.clave_itaca || '—'}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-4 font-mono text-[11px] text-slate-600 truncate max-w-[240px]" title="${m.clave_xghc}">${m.clave_xghc}</td>`;
    }

    const cursoTexto = m.curso_nombre || m.curso_codigo || '—';
    const cursoEtiqueta = cursoTexto !== '—'
      ? `<span class="px-2 py-0.5 bg-slate-100 text-slate-700 rounded font-medium text-[11px] inline-block" title="${cursoTexto}">${cursoTexto}</span>`
      : '—';

    return `
      <tr class="hover:bg-slate-50 transition-colors ${m.seleccionado ? 'bg-amber-50/30' : ''}">
        <td class="py-2.5 px-3 text-center cursor-pointer">
          <input type="checkbox" class="check-materia rounded text-amber-600 focus:ring-amber-500 cursor-pointer" data-codigo="${m.codigo}" ${m.seleccionado ? 'checked' : ''} title="Shift+Clic para seleccionar rango">
        </td>
        <td class="py-2.5 px-3 font-semibold text-slate-900">
          <span>${m.codigo}</span>
        </td>
        <td class="py-2.5 px-4 font-medium text-slate-800">
          <span>${m.nombre || '—'}</span>
        </td>
        <td class="py-2.5 px-3 text-slate-600">
          <span>${m.departamento || '—'}</span>
        </td>
        <td class="py-2.5 px-3">
          ${cursoEtiqueta}
        </td>
        <td class="py-2.5 px-3 text-center">${badgeOrigen}</td>
        ${tdMismaClave}
        ${tdClaveItaca}
        ${tdClaveXghc}
      </tr>
    `;
  }).join('');

  // Vincular eventos en checkboxes individuales y selección por rango (Shift+Clic)
  configurarSeleccionPorRango({
    tbody,
    selectorCheckbox: '.check-materia',
    coleccionItems: state.comparativaMaterias,
    entidadKey: 'materias',
    onCambio: actualizarContadorMateriasSeleccionadas
  });
}

async function ejecutarActualizarMaterias() {
  const codigosSeleccionados = state.comparativaMaterias.filter(m => m.seleccionado).map(m => m.codigo);
  if (codigosSeleccionados.length === 0) {
    alert('Por favor, selecciona al menos una materia para actualizar.');
    return;
  }

  const btn = document.getElementById('btnActualizarMaterias');
  const originalHTML = btn ? btn.innerHTML : '';
  if (btn) {
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin mr-1"></i> Actualizando materias...`;
    btn.disabled = true;
  }

  try {
    const res = await fetch('/api/preparacion/actualizar-materias', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ codigos: codigosSeleccionados })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al actualizar materias');
    }

    const data = await res.json();

    const lineas = ['Resumen de la actualización de materias:'];
    if (data.total_anadidos > 0) {
      lineas.push(`• ${data.total_anadidos} materias nuevas de ITACA añadidas a los datos internos: ${data.anadidos.join(', ')}`);
    }
    if (data.total_actualizados > 0) {
      lineas.push(`• ${data.total_actualizados} materias actualizadas con su clave externa oficial de ITACA: ${data.actualizados.join(', ')}`);
    }
    if (data.total_no_borrados_xghc > 0) {
      lineas.push(`• ${data.total_no_borrados_xghc} materias exclusivas de .xghc NO se han eliminado: ${data.no_borrados_xghc.join(', ')}`);
    }

    alert(lineas.join('\n'));

    // Recargar datos actualizados
    await cargarComparativaMaterias();
    await cargarMateriasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  } finally {
    if (btn) {
      btn.innerHTML = originalHTML;
      btn.disabled = false;
    }
  }
}

async function cargarMateriasTrabajo() {
  try {
    const res = await fetch('/api/preparacion/materias');
    if (!res.ok) throw new Error('Error al obtener materias de trabajo');
    const data = await res.json();
    state.materiasTrabajo = Array.isArray(data) ? data : (data.materias || []);

    const badgeTotal = document.getElementById('badgeMateriasTrabajoTotal');
    if (badgeTotal) badgeTotal.textContent = state.materiasTrabajo.length;

    const badgeNav = document.getElementById('badgeConteoMateriasTrabajo');
    if (badgeNav) badgeNav.textContent = state.materiasTrabajo.length;

    renderMateriasTrabajo();
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyMateriasTrabajo');
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="7" class="text-center py-6 text-rose-500 font-medium">Error al cargar materias de trabajo: ${err.message}</td></tr>`;
    }
  }
}

function renderMateriasTrabajo() {
  const tbody = document.getElementById('tbodyMateriasTrabajo');
  if (!tbody) return;

  const q = state.filtroMateriasTrabajoTexto;
  let filtrados = state.materiasTrabajo.filter(m => {
    return !q ||
      (m.codigo || '').toLowerCase().includes(q) ||
      (m.abreviatura || '').toLowerCase().includes(q) ||
      (m.nombre || '').toLowerCase().includes(q) ||
      (m.nombre_completo || '').toLowerCase().includes(q) ||
      (m.departamento || '').toLowerCase().includes(q) ||
      (m.curso_codigo || '').toLowerCase().includes(q) ||
      (m.curso_nombre || '').toLowerCase().includes(q) ||
      (m.clave_xghc || '').toLowerCase().includes(q);
  });

  const { col, asc } = state.sortMateriasTrabajo;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" class="text-center py-8 text-slate-400">No se encontraron materias en la base de datos interna.</td></tr>`;
    return;
  }

  const listaDepartamentos = (state.departamentosTrabajo && state.departamentosTrabajo.length > 0)
    ? state.departamentosTrabajo
    : (state.recursos.departamentos || []);
  const nombresDptos = new Set(listaDepartamentos.map(dep => dep.nombre || dep.codigo));

  tbody.innerHTML = filtrados.map(m => {
    const claveExterna = m.clave_xghc || m.clave_itaca || '—';
    const abrevVal = (m.abreviatura && m.abreviatura !== m.codigo) ? m.abreviatura : (m.nombre !== m.codigo ? m.nombre : '');
    const cursoTexto = m.curso_nombre || m.curso_codigo || '—';
    const dptoActual = m.departamento || '';
    const optionsDptos = `<option value="">— Sin Departamento —</option>` +
      listaDepartamentos.map(dep => {
        const val = dep.nombre || dep.codigo;
        const selected = val === dptoActual ? 'selected' : '';
        return `<option value="${val.replace(/"/g, '&quot;')}" ${selected}>${val}</option>`;
      }).join('') +
      (dptoActual && !nombresDptos.has(dptoActual)
        ? `<option value="${dptoActual.replace(/"/g, '&quot;')}" selected>${dptoActual} (actual)</option>`
        : '');

    return `
      <tr class="hover:bg-slate-50 transition-colors border-b border-slate-100" data-codigo="${m.codigo}">
        <td class="py-2 px-3">
          <input type="text" class="input-materia-codigo text-xs bg-slate-50 border border-slate-300 rounded px-2.5 py-1 focus:ring-1 focus:ring-amber-500 font-mono font-bold text-slate-900 w-36" value="${m.codigo}" data-original="${m.codigo}" title="Modifica el código de la materia (Enter para guardar)">
        </td>
        <td class="py-2 px-3">
          <input type="text" class="input-materia-abreviatura text-xs bg-slate-50 border border-slate-300 rounded px-2.5 py-1 focus:ring-1 focus:ring-amber-500 font-semibold text-slate-900 w-full" value="${abrevVal.replace(/"/g, '&quot;')}" data-codigo="${m.codigo}" title="Abreviatura">
        </td>
        <td class="py-2 px-3">
          <input type="text" class="input-materia-nombre-completo text-xs bg-slate-50 border border-slate-300 rounded px-2.5 py-1 focus:ring-1 focus:ring-amber-500 text-slate-700 w-full" value="${(m.nombre_completo || '').replace(/"/g, '&quot;')}" data-codigo="${m.codigo}" title="Nombre largo">
        </td>
        <td class="py-2.5 px-3 font-mono text-[11px] text-slate-700 font-semibold truncate max-w-[240px]" title="${claveExterna}">
          ${claveExterna}
        </td>
        <td class="py-2 px-3">
          <select class="select-materia-departamento text-xs bg-slate-50 border border-slate-300 rounded px-2 py-1 focus:ring-1 focus:ring-amber-500 text-slate-700 w-full" data-codigo="${m.codigo}">
            ${optionsDptos}
          </select>
        </td>
        <td class="py-2.5 px-3">
          <span class="px-2 py-0.5 bg-slate-100 text-slate-700 rounded font-medium text-[11px] inline-block" title="${cursoTexto}">
            ${cursoTexto}
          </span>
        </td>
        <td class="py-2 px-2 text-center" id="syncStatusMateria-${m.codigo}">
          <i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs" title="Sincronizado"></i>
        </td>
      </tr>
    `;
  }).join('');

  // Eventos de edición inline
  filtrados.forEach(m => {
    const row = tbody.querySelector(`tr[data-codigo="${m.codigo}"]`);
    if (!row) return;

    // Renombrar código
    const inputCodigo = row.querySelector('.input-materia-codigo');
    inputCodigo?.addEventListener('change', async (e) => {
      const nuevoCodigo = e.target.value.trim();
      const original = inputCodigo.dataset.original;
      if (!nuevoCodigo || nuevoCodigo === original) return;
      await guardarCambioMateria(original, { nuevo_codigo: nuevoCodigo });
    });

    // Abreviatura
    const inputAbrev = row.querySelector('.input-materia-abreviatura');
    inputAbrev?.addEventListener('change', async (e) => {
      await guardarCambioMateria(m.codigo, { abreviatura: e.target.value });
    });

    // Nombre largo
    const inputNC = row.querySelector('.input-materia-nombre-completo');
    inputNC?.addEventListener('change', async (e) => {
      await guardarCambioMateria(m.codigo, { nombre_completo: e.target.value });
    });

    // Departamento
    const selectDpto = row.querySelector('.select-materia-departamento');
    selectDpto?.addEventListener('change', async (e) => {
      await guardarCambioMateria(m.codigo, { departamento: e.target.value });
    });
  });
}

async function guardarCambioMateria(codigoOriginal, payload) {
  const syncIcon = document.getElementById(`syncStatusMateria-${codigoOriginal}`);
  if (syncIcon) {
    syncIcon.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-amber-500 text-xs"></i>`;
  }

  try {
    const res = await fetch(`/api/preparacion/materias/${encodeURIComponent(codigoOriginal)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al guardar cambios de materia');
    }

    const data = await res.json();
    const codigoFinal = data.codigo || payload.nuevo_codigo || codigoOriginal;

    // Si se renombró el código
    if (payload.nuevo_codigo && payload.nuevo_codigo !== codigoOriginal) {
      await cargarMateriasTrabajo();
      await cargarComparativaMaterias();
      return;
    }

    const item = state.materiasTrabajo.find(m => m.codigo === codigoOriginal);
    if (item) {
      Object.assign(item, payload);
    }

    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-check text-emerald-500 text-xs" title="Guardado con éxito"></i>`;
      setTimeout(() => {
        syncIcon.innerHTML = `<i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs"></i>`;
      }, 2000);
    }

    // Actualizar también la comparativa en memoria si existe
    const itemComp = state.comparativaMaterias.find(m => m.codigo === codigoOriginal);
    if (itemComp) {
      Object.assign(itemComp, payload);
    }
  } catch (err) {
    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-rose-500 text-xs" title="Error"></i>`;
    }
    alert(`Error al actualizar materia: ${err.message}`);
    await cargarMateriasTrabajo();
  }
}


// ============================================================================
// MÓDULO: COMPARATIVA Y EDICIÓN DE DOCENTES (ITACA vs .XGHC)
// ============================================================================

function actualizarIconosSortComparativaDocentes() {
  const { col, asc } = state.sortComparativaDocentes;
  const cols = ['codigo', 'nombre_completo', 'abreviatura', 'departamento', 'origen', 'misma_clave', 'clave_itaca', 'clave_xghc'];
  cols.forEach(c => {
    const icon = document.getElementById(`sort-icon-doc-${c}`);
    if (!icon) return;
    if (c === col) {
      icon.className = asc ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs' : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
}

function ordenarComparativaDocentes(col) {
  if (state.sortComparativaDocentes.col === col) {
    state.sortComparativaDocentes.asc = !state.sortComparativaDocentes.asc;
  } else {
    state.sortComparativaDocentes.col = col;
    state.sortComparativaDocentes.asc = true;
  }
  actualizarIconosSortComparativaDocentes();
  renderComparativaDocentes();
}

function actualizarIconosSortDocentesTrabajo() {
  const { col, asc } = state.sortDocentesTrabajo;
  const cols = ['codigo', 'abreviatura', 'nombre_completo', 'clave_xghc', 'departamento', 'tutorias'];
  cols.forEach(c => {
    const icon = document.getElementById(`sort-icon-doctrab-${c}`);
    if (!icon) return;
    if (c === col) {
      icon.className = asc ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs' : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
}

function ordenarDocentesTrabajo(col) {
  if (state.sortDocentesTrabajo.col === col) {
    state.sortDocentesTrabajo.asc = !state.sortDocentesTrabajo.asc;
  } else {
    state.sortDocentesTrabajo.col = col;
    state.sortDocentesTrabajo.asc = true;
  }
  actualizarIconosSortDocentesTrabajo();
  renderDocentesTrabajo();
}

function actualizarContadorDocentesSeleccionados() {
  const selCount = state.comparativaDocentes.filter(d => d.seleccionado).length;
  const badgeSel = document.getElementById('badgeDocentesSeleccionadosCount');
  if (badgeSel) badgeSel.textContent = selCount;

  const q = state.filtroDocentesTexto;
  const origen = state.filtroDocentesOrigen;
  const visibles = state.comparativaDocentes.filter(d => {
    const matchesTexto = !q ||
      (d.codigo || '').toLowerCase().includes(q) ||
      (d.nombre || '').toLowerCase().includes(q) ||
      (d.nombre_completo || '').toLowerCase().includes(q) ||
      (d.departamento || '').toLowerCase().includes(q) ||
      (d.documento || '').toLowerCase().includes(q) ||
      (d.clave_itaca || '').toLowerCase().includes(q) ||
      (d.clave_xghc || '').toLowerCase().includes(q);

    let matchesOrigen = true;
    if (origen === 'ambos') matchesOrigen = d.origen === 'ambos';
    else if (origen === 'itaca') matchesOrigen = d.origen === 'solo_itaca' || d.origen === 'itaca';
    else if (origen === 'xghc') matchesOrigen = d.origen === 'solo_xghc' || d.origen === 'xghc';

    return matchesTexto && matchesOrigen;
  });

  const checkAll = document.getElementById('checkTodosDocentes');
  if (checkAll) {
    const todosVisiblesSeleccionados = visibles.length > 0 && visibles.every(d => d.seleccionado);
    checkAll.checked = todosVisiblesSeleccionados;
  }
}

async function cargarComparativaDocentes() {
  try {
    const res = await fetch('/api/preparacion/comparativa-docentes');
    if (!res.ok) throw new Error('Error al obtener comparativa de docentes');
    const data = await res.json();

    const docentes = data.docentes || [];
    const mapaSeleccion = new Map((state.comparativaDocentes || []).map(d => [d.codigo, d.seleccionado]));
    state.comparativaDocentes = docentes.map(d => ({
      ...d,
      seleccionado: mapaSeleccion.has(d.codigo) ? mapaSeleccion.get(d.codigo) : true
    }));

    // Métricas
    const conteo = data.conteo || {};
    const elAmbos = document.getElementById('badgeDocentesEnAmbos');
    if (elAmbos) elAmbos.textContent = conteo.en_ambos ?? conteo.ambos ?? 0;

    const elItaca = document.getElementById('badgeDocentesSoloItaca');
    if (elItaca) elItaca.textContent = conteo.solo_itaca ?? 0;

    const elXghc = document.getElementById('badgeDocentesSoloXghc');
    if (elXghc) elXghc.textContent = conteo.solo_xghc ?? 0;

    const badgeNav = document.getElementById('badgeConteoDocentes');
    if (badgeNav) badgeNav.textContent = conteo.en_ambos ?? conteo.ambos ?? state.comparativaDocentes.length;

    actualizarContadorDocentesSeleccionados();
    renderComparativaDocentes();
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyComparativaDocentes');
    if (tbody) {
      tbody.innerHTML = `
        <tr><td colspan="9" class="text-center py-6 text-rose-500 font-medium">Error al cargar comparativa de docentes: ${err.message}</td></tr>
      `;
    }
  }
}

function renderComparativaDocentes() {
  const tbody = document.getElementById('tbodyComparativaDocentes');
  if (!tbody) return;

  const q = state.filtroDocentesTexto;
  const origen = state.filtroDocentesOrigen;

  let filtrados = state.comparativaDocentes.filter(d => {
    const matchesTexto = !q ||
      (d.codigo || '').toLowerCase().includes(q) ||
      (d.nombre || '').toLowerCase().includes(q) ||
      (d.nombre_completo || '').toLowerCase().includes(q) ||
      (d.departamento || '').toLowerCase().includes(q) ||
      (d.documento || '').toLowerCase().includes(q) ||
      (d.clave_itaca || '').toLowerCase().includes(q) ||
      (d.clave_xghc || '').toLowerCase().includes(q);

    let matchesOrigen = true;
    if (origen === 'ambos') {
      matchesOrigen = d.origen === 'ambos';
    } else if (origen === 'itaca') {
      matchesOrigen = d.origen === 'solo_itaca' || d.origen === 'itaca';
    } else if (origen === 'xghc') {
      matchesOrigen = d.origen === 'solo_xghc' || d.origen === 'xghc';
    }

    return matchesTexto && matchesOrigen;
  });

  const { col, asc } = state.sortComparativaDocentes;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    if (col === 'misma_clave') {
      valA = a.misma_clave === true ? '2' : a.misma_clave === false ? '1' : '0';
      valB = b.misma_clave === true ? '2' : b.misma_clave === false ? '1' : '0';
    } else if (col === 'grupos_asociados') {
      valA = (a.grupos_asociados || []).join(', ');
      valB = (b.grupos_asociados || []).join(', ');
    }
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center py-8 text-slate-400">No hay docentes que coincidan con los filtros aplicados.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(d => {
    let badgeOrigen = '';
    let tdMismaClave = '';
    let tdClaveItaca = '';
    let tdClaveXghc = '';

    if (d.origen === 'ambos') {
      const coincide = (d.misma_clave === true) || (
        d.misma_clave === undefined &&
        Boolean(d.clave_itaca && d.clave_xghc && d.clave_itaca !== '—' && d.clave_xghc !== '—' && d.clave_itaca.trim() === d.clave_xghc.trim())
      );

      if (coincide) {
        badgeOrigen = `<span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-check mr-1 text-[10px]"></i> Si</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-3"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${d.clave_itaca}">${d.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-3"><span class="font-mono text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${d.clave_xghc}">${d.clave_xghc}</span></td>`;
      } else {
        badgeOrigen = `<span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-triangle-exclamation mr-1 text-[10px]"></i> En ambos</span>`;
        tdMismaClave = `<td class="py-2.5 px-3 text-center"><span class="bg-red-100 text-red-800 border border-red-300 font-bold px-2.5 py-0.5 rounded-full text-[11px] inline-flex items-center"><i class="fa-solid fa-xmark mr-1 text-[10px]"></i> No</span></td>`;
        tdClaveItaca = `<td class="py-2.5 px-3"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${d.clave_itaca}">${d.clave_itaca}</span></td>`;
        tdClaveXghc = `<td class="py-2.5 px-3"><span class="font-mono text-[11px] font-bold text-red-700 bg-red-50 border border-red-200 px-2 py-0.5 rounded inline-block truncate max-w-[240px]" title="${d.clave_xghc}">${d.clave_xghc}</span></td>`;
      }
    } else if (d.origen === 'solo_itaca' || d.origen === 'itaca') {
      badgeOrigen = `<span class="bg-sky-100 text-sky-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-cloud-arrow-down mr-1 text-[10px]"></i> ITACA</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-3 font-mono text-[11px] text-slate-600 truncate max-w-[240px]" title="${d.clave_itaca}">${d.clave_itaca}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-3 font-mono text-[11px] text-slate-400">${d.clave_xghc || '—'}</td>`;
    } else {
      badgeOrigen = `<span class="bg-amber-100 text-amber-800 font-semibold px-2 py-0.5 rounded text-[11px] inline-flex items-center"><i class="fa-solid fa-file-lines mr-1 text-[10px]"></i> .xghc</span>`;
      tdMismaClave = `<td class="py-2.5 px-3 text-center"></td>`;
      tdClaveItaca = `<td class="py-2.5 px-3 font-mono text-[11px] text-slate-400">${d.clave_itaca || '—'}</td>`;
      tdClaveXghc = `<td class="py-2.5 px-3 font-mono text-[11px] text-slate-600 truncate max-w-[240px]" title="${d.clave_xghc}">${d.clave_xghc}</td>`;
    }

    const dptoEtiqueta = d.departamento ? `<span class="px-2 py-0.5 bg-slate-100 text-slate-700 rounded font-medium text-[11px]">${d.departamento}</span>` : '—';
    const nombreMostrar = d.nombre_completo || d.nombre || d.codigo;

    return `
      <tr class="hover:bg-slate-50 transition-colors ${d.seleccionado ? 'bg-amber-50/30' : ''}">
        <td class="py-2.5 px-3 text-center cursor-pointer">
          <input type="checkbox" class="check-docente rounded text-amber-600 focus:ring-amber-500 cursor-pointer" data-codigo="${d.codigo}" ${d.seleccionado ? 'checked' : ''} title="Shift+Clic para seleccionar rango">
        </td>
        <td class="py-2.5 px-3 font-mono font-semibold text-slate-900">${d.codigo}</td>
        <td class="py-2.5 px-3 font-medium text-slate-800">
          <div>${nombreMostrar}</div>
          ${d.nombre_itaca && d.nombre_itaca !== '—' && d.nombre_itaca !== nombreMostrar ? `<div class="text-[10px] text-slate-400">ITACA: ${d.nombre_itaca}</div>` : ''}
        </td>
        <td class="py-2.5 px-3 text-slate-600 font-mono">${d.abreviatura || '—'}</td>
        <td class="py-2.5 px-3">${dptoEtiqueta}</td>
        <td class="py-2.5 px-3 text-center">${badgeOrigen}</td>
        ${tdMismaClave}
        ${tdClaveItaca}
        ${tdClaveXghc}
      </tr>
    `;
  }).join('');

  // Vincular eventos click en checkboxes y filas para selección estándar y por rangos con Shift + Clic
  tbody.querySelectorAll('tr').forEach((row, index) => {
    const chk = row.querySelector('.check-docente');

    row.addEventListener('click', (e) => {
      if (['INPUT', 'SELECT', 'BUTTON', 'A'].includes(e.target.tagName)) return;
      manejarSeleccionFilaConRango({
        e,
        index,
        listaFiltrada: filtrados,
        entidadKey: 'docentes',
        identificadorProp: 'codigo',
        onSeleccionActualizada: () => {
          actualizarContadorDocentesSeleccionados();
          renderComparativaDocentes();
        }
      });
    });

    chk?.addEventListener('click', (e) => {
      e.stopPropagation();
      manejarSeleccionFilaConRango({
        e,
        index,
        listaFiltrada: filtrados,
        entidadKey: 'docentes',
        identificadorProp: 'codigo',
        forzarEstado: chk.checked,
        onSeleccionActualizada: () => {
          actualizarContadorDocentesSeleccionados();
          renderComparativaDocentes();
        }
      });
    });
  });
}

async function ejecutarActualizarDocentes() {
  const seleccionados = state.comparativaDocentes.filter(d => d.seleccionado).map(d => d.codigo);
  if (seleccionados.length === 0) {
    alert('No has seleccionado ningún docente para actualizar.');
    return;
  }

  const btn = document.getElementById('btnActualizarDocentes');
  const textoOriginal = btn ? btn.innerHTML : '';
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin mr-1"></i> Actualizando docentes...`;
  }

  try {
    const res = await fetch('/api/preparacion/actualizar-docentes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ codigos: seleccionados })
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al actualizar docentes');
    }

    const data = await res.json();

    const lineas = ['Resumen de la actualización de docentes:'];
    if (data.total_anadidos > 0) {
      lineas.push(`• ${data.total_anadidos} docentes nuevos de ITACA añadidos a los datos internos: ${data.anadidos.join(', ')}`);
    }
    if (data.total_actualizados > 0) {
      lineas.push(`• ${data.total_actualizados} docentes actualizados con su clave externa oficial de ITACA: ${data.actualizados.join(', ')}`);
    }
    if (data.total_no_borrados_xghc > 0) {
      lineas.push(`• ${data.total_no_borrados_xghc} docentes exclusivos de .xghc NO se han eliminado: ${data.no_borrados_xghc.join(', ')}`);
    }
    alert(lineas.join('\n\n'));

    await cargarComparativaDocentes();
    await cargarDocentesTrabajo();
    await cargarRecursos();
  } catch (err) {
    alert(`Error: ${err.message}`);
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = textoOriginal;
    }
  }
}

async function cargarDocentesTrabajo() {
  try {
    const res = await fetch('/api/preparacion/docentes');
    if (!res.ok) throw new Error('Error al obtener docentes de trabajo');
    const data = await res.json();

    state.docentesTrabajo = Array.isArray(data) ? data : (data.docentes || []);

    const badgeTotal = document.getElementById('badgeDocentesTrabajoTotal');
    if (badgeTotal) badgeTotal.textContent = state.docentesTrabajo.length;

    const badgeNav = document.getElementById('badgeConteoDocentesTrabajo');
    if (badgeNav) badgeNav.textContent = state.docentesTrabajo.length;

    renderDocentesTrabajo();
    if (state.docentesTrabajo.length > 0) {
      const existeActivo = state.docenteActivoCodigo && state.docentesTrabajo.some(d => d.codigo === state.docenteActivoCodigo);
      const codSeleccionar = existeActivo ? state.docenteActivoCodigo : state.docentesTrabajo[0].codigo;
      await seleccionarDocenteParaVisor(codSeleccionar);
    }
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyDocentesTrabajo');
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="7" class="text-center py-6 text-rose-500 font-medium">Error al cargar docentes de trabajo: ${err.message}</td></tr>`;
    }
  }
}

function renderDocentesTrabajo() {
  const tbody = document.getElementById('tbodyDocentesTrabajo');
  if (!tbody) return;

  const q = state.filtroDocentesTrabajoTexto;
  let filtrados = state.docentesTrabajo.filter(d => {
    return !q ||
      (d.codigo || '').toLowerCase().includes(q) ||
      (d.nombre || '').toLowerCase().includes(q) ||
      (d.nombre_completo || '').toLowerCase().includes(q) ||
      (d.abreviatura || '').toLowerCase().includes(q) ||
      (d.departamento || '').toLowerCase().includes(q) ||
      (d.documento || '').toLowerCase().includes(q) ||
      (d.clave_xghc || '').toLowerCase().includes(q) ||
      (d.clave_itaca || '').toLowerCase().includes(q);
  });

  const { col, asc } = state.sortDocentesTrabajo;
  filtrados.sort((a, b) => {
    let valA = a[col] ?? '';
    let valB = b[col] ?? '';
    return compararValores(valA, valB, asc);
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" class="text-center py-8 text-slate-400">No se encontraron docentes en la base de datos interna.</td></tr>`;
    return;
  }

  const listaDepartamentos = (state.departamentosTrabajo && state.departamentosTrabajo.length > 0)
    ? state.departamentosTrabajo
    : (state.recursos.departamentos || []);

  tbody.innerHTML = filtrados.map(d => {
    const claveExterna = d.clave_xghc || d.clave_itaca || '—';
    const dptoActual = d.departamento || '';
    const nombresDptos = new Set(listaDepartamentos.map(dep => dep.nombre || dep.codigo));
    const optionsDptos = `<option value="">— Sin Departamento —</option>` +
      listaDepartamentos.map(dep => {
        const val = dep.nombre || dep.codigo;
        const selected = val === dptoActual ? 'selected' : '';
        return `<option value="${val.replace(/"/g, '&quot;')}" ${selected}>${val}</option>`;
      }).join('') +
      (dptoActual && !nombresDptos.has(dptoActual)
        ? `<option value="${dptoActual.replace(/"/g, '&quot;')}" selected>${dptoActual} (actual)</option>`
        : '');

    const isActivo = d.codigo === state.docenteActivoCodigo;
    return `
      <tr class="hover:bg-slate-50 transition-colors cursor-pointer ${isActivo ? 'active-row' : ''}" data-codigo="${d.codigo}">
        <td class="py-2 px-2.5">
          <input type="text" class="input-docente-codigo font-mono font-bold text-slate-800 bg-transparent hover:bg-white focus:bg-white border border-transparent hover:border-slate-300 focus:border-amber-400 rounded px-1.5 py-1 text-xs w-28 focus:outline-none focus:ring-1 focus:ring-amber-400 transition-colors" value="${d.codigo}" title="Modificar código/identificador del docente">
        </td>
        <td class="py-2 px-2">
          <input type="text" class="input-docente-abreviatura font-mono text-slate-700 bg-transparent hover:bg-white focus:bg-white border border-transparent hover:border-slate-300 focus:border-amber-400 rounded px-1.5 py-1 text-xs w-20 focus:outline-none focus:ring-1 focus:ring-amber-400 transition-colors" value="${d.abreviatura || ''}" placeholder="Abrev.">
        </td>
        <td class="py-2 px-2.5">
          <input type="text" class="input-docente-nombre font-medium text-slate-900 bg-transparent hover:bg-white focus:bg-white border border-transparent hover:border-slate-300 focus:border-amber-400 rounded px-1.5 py-1 text-xs w-full focus:outline-none focus:ring-1 focus:ring-amber-400 transition-colors" value="${(d.nombre_completo || d.nombre || '').replace(/"/g, '&quot;')}" placeholder="Nombre largo">
        </td>
        <td class="py-2 px-2.5 font-mono text-[11px] text-slate-700 font-semibold truncate max-w-[180px]" title="${claveExterna}">
          ${claveExterna}
        </td>
        <td class="py-2 px-2">
          <select class="select-docente-departamento text-slate-700 bg-transparent hover:bg-white focus:bg-white border border-transparent hover:border-slate-300 focus:border-amber-400 rounded px-1.5 py-1 text-xs w-full focus:outline-none focus:ring-1 focus:ring-amber-400 transition-colors">
            ${optionsDptos}
          </select>
        </td>
        <td class="py-2 px-2.5 font-mono text-[11px] text-teal-700 font-semibold">${d.tutorias || '—'}</td>
        <td class="py-2 px-2 text-center" id="syncStatusDocente-${d.codigo}">
          <i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs"></i>
        </td>
      </tr>
    `;
  }).join('');

  // Event Listeners para selección de fila y edición inline
  tbody.querySelectorAll('tr').forEach(row => {
    const codOriginal = row.getAttribute('data-codigo');
    const d = state.docentesTrabajo.find(item => item.codigo === codOriginal);
    if (!d) return;

    row.addEventListener('click', (e) => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') return;
      seleccionarDocenteParaVisor(d.codigo);
    });

    // Código
    const inputCod = row.querySelector('.input-docente-codigo');
    inputCod?.addEventListener('change', async (e) => {
      const nuevoCod = (e.target.value || '').trim();
      if (!nuevoCod || nuevoCod === codOriginal) return;
      await guardarCambioDocente(codOriginal, { nuevo_codigo: nuevoCod });
    });

    // Nombre Completo
    const inputNom = row.querySelector('.input-docente-nombre');
    inputNom?.addEventListener('change', async (e) => {
      await guardarCambioDocente(d.codigo, { nombre_completo: e.target.value, nombre: e.target.value });
    });

    // Abreviatura
    const inputAbrev = row.querySelector('.input-docente-abreviatura');
    inputAbrev?.addEventListener('change', async (e) => {
      await guardarCambioDocente(d.codigo, { abreviatura: e.target.value });
    });

    // Departamento
    const selectDpto = row.querySelector('.select-docente-departamento');
    selectDpto?.addEventListener('change', async (e) => {
      await guardarCambioDocente(d.codigo, { departamento: e.target.value });
    });
  });
}

async function guardarCambioDocente(codigoOriginal, payload) {
  const syncIcon = document.getElementById(`syncStatusDocente-${codigoOriginal}`);
  if (syncIcon) {
    syncIcon.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-amber-500 text-xs"></i>`;
  }

  try {
    const res = await fetch(`/api/preparacion/docentes/${encodeURIComponent(codigoOriginal)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al guardar cambios del docente');
    }

    const data = await res.json();
    const codigoFinal = data.codigo || payload.nuevo_codigo || codigoOriginal;

    // Si se renombró el código
    if (payload.nuevo_codigo && payload.nuevo_codigo !== codigoOriginal) {
      await cargarDocentesTrabajo();
      await cargarComparativaDocentes();
      await cargarGruposTrabajo();
      await cargarRecursos();
      return;
    }

    const item = state.docentesTrabajo.find(d => d.codigo === codigoOriginal);
    if (item) {
      Object.assign(item, payload);
    }

    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-check text-emerald-500 text-xs" title="Guardado con éxito"></i>`;
      setTimeout(() => {
        syncIcon.innerHTML = `<i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs"></i>`;
      }, 2000);
    }

    // Actualizar también la comparativa en memoria si existe
    const itemComp = state.comparativaDocentes.find(d => d.codigo === codigoOriginal);
    if (itemComp) {
      Object.assign(itemComp, payload);
    }
  } catch (err) {
    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-rose-500 text-xs" title="Error"></i>`;
    }
    alert(`Error al actualizar docente: ${err.message}`);
    await cargarDocentesTrabajo();
  }
}

async function seleccionarDocenteParaVisor(codigo) {
  state.docenteActivoCodigo = codigo;

  document.querySelectorAll('#tbodyDocentesTrabajo tr').forEach(tr => {
    tr.classList.toggle('active-row', tr.getAttribute('data-codigo') === codigo);
  });

  try {
    const res = await fetch(`/api/preparacion/docentes/plantilla/${encodeURIComponent(codigo)}`);
    if (!res.ok) throw new Error('Error al cargar plantilla del profesor');
    state.plantillaDocenteActiva = await res.json();
    renderPlantillaDocentePeñalara();
  } catch (err) {
    console.error(err);
  }
}

function renderPlantillaDocentePeñalara() {
  const p = state.plantillaDocenteActiva;
  if (!p) return;

  const elTitulo = document.getElementById('panelDocenteTitulo');
  if (elTitulo) elTitulo.textContent = `${p.docente_codigo}${p.abreviatura ? ` (${p.abreviatura})` : ''}`;
  const elSub = document.getElementById('panelDocenteSubtitulo');
  if (elSub) {
    const partes = [p.docente_nombre, p.departamento ? `Dpto: ${p.departamento}` : '', p.tutorias ? `Tutoría: ${p.tutorias}` : ''].filter(Boolean);
    elSub.textContent = partes.join(' • ') || '—';
  }

  const container = document.getElementById('penalaraGridDocenteContainer');
  if (!container) return;

  container.innerHTML = construirHtmlRejillaPenalara(p);

  container.querySelector('#headerAllCells')?.addEventListener('click', async () => {
    await cambiarBloqueDocente('todo');
  });

  container.querySelectorAll('.penalara-header[data-col-dia]').forEach(el => {
    el.addEventListener('click', async () => {
      const dia = parseInt(el.getAttribute('data-col-dia'), 10);
      await cambiarBloqueDocente('columna', dia);
    });
  });

  container.querySelectorAll('.penalara-cell-idx[data-row-num]').forEach(el => {
    el.addEventListener('click', async () => {
      const sesNum = parseInt(el.getAttribute('data-row-num'), 10);
      await cambiarBloqueDocente('fila', sesNum);
    });
  });

  container.querySelectorAll('.penalara-cell').forEach(cell => {
    cell.addEventListener('click', async () => {
      const dia = parseInt(cell.getAttribute('data-dia'), 10);
      const tramoIdx = parseInt(cell.getAttribute('data-tramo'), 10);
      await alternarCeldaPlantillaDocente(dia, tramoIdx, cell);
    });
  });
}

async function cambiarBloqueDocente(tipo, valor = null) {
  if (!state.docenteActivoCodigo) return;
  try {
    const res = await fetch(`/api/preparacion/docentes/plantilla/${encodeURIComponent(state.docenteActivoCodigo)}/bloque`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tipo, valor })
    });
    if (!res.ok) throw new Error('Error al cambiar en lote');
    await seleccionarDocenteParaVisor(state.docenteActivoCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function alternarCeldaPlantillaDocente(dia, tramoIdx, cellElem) {
  if (!state.docenteActivoCodigo) return;
  try {
    const res = await fetch(`/api/preparacion/docentes/plantilla/${encodeURIComponent(state.docenteActivoCodigo)}/alternar`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dia, tramo_idx: tramoIdx })
    });
    if (!res.ok) throw new Error('Error al actualizar disponibilidad');
    const data = await res.json();

    const nuevoEstado = data.nuevo_estado;
    cellElem.setAttribute('data-estado', nuevoEstado);
    cellElem.innerHTML = ICONOS_PEÑALARA[nuevoEstado] || ICONOS_PEÑALARA.disponible;

    if (state.plantillaDocenteActiva) {
      const fila = state.plantillaDocenteActiva.filas.find(f => f.tramo_idx === tramoIdx);
      if (fila) fila.dias[String(dia)] = nuevoEstado;
    }
  } catch (err) {
    console.error(err);
  }
}

async function aplicarPatronDocente(patron) {
  if (!state.docenteActivoCodigo) {
    alert('Selecciona un profesor primero.');
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/docentes/plantilla/${encodeURIComponent(state.docenteActivoCodigo)}/patron`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ patron })
    });
    if (!res.ok) throw new Error('Error al aplicar patrón');
    await seleccionarDocenteParaVisor(state.docenteActivoCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}


// ----------------------------------------------------------------------------
// Carga de Datos de ITACA (.xml)
// ----------------------------------------------------------------------------
function setupCargarItaca() {
  const modalItaca = document.getElementById('modalCargarItaca');
  const btnMenuCargarItaca = document.getElementById('btnMenuCargarItaca');
  const btnCargarItacaTab = document.getElementById('btnCargarItacaTab');
  const btnCerrarModal = document.getElementById('btnCerrarModalCargarItaca');
  const btnCancelar = document.getElementById('btnCancelarCargarItaca');
  const dropZone = document.getElementById('dropZoneItaca');
  const inputItaca = document.getElementById('inputArchivoItacaDirecto');
  const textoSeleccionado = document.getElementById('textoArchivoItacaSeleccionado');
  const btnEjecutar = document.getElementById('btnEjecutarCargaItaca');

  const resetModal = () => {
    if (inputItaca) inputItaca.value = '';
    if (textoSeleccionado) {
      textoSeleccionado.innerHTML = 'Haz clic aquí o arrastra tu archivo .xml de ITACA';
    }
    if (btnEjecutar) {
      btnEjecutar.disabled = true;
      btnEjecutar.classList.add('opacity-40', 'cursor-not-allowed');
      btnEjecutar.classList.remove('hover:bg-amber-700', 'shadow-md');
    }
  };

  const abrirModal = () => {
    resetModal();
    modalItaca?.classList.remove('hidden');
  };

  btnMenuCargarItaca?.addEventListener('click', abrirModal);
  btnCargarItacaTab?.addEventListener('click', abrirModal);

  btnCerrarModal?.addEventListener('click', () => modalItaca?.classList.add('hidden'));
  btnCancelar?.addEventListener('click', () => modalItaca?.classList.add('hidden'));

  dropZone?.addEventListener('click', () => inputItaca?.click());

  dropZone?.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('border-amber-500', 'bg-amber-50/50');
  });

  dropZone?.addEventListener('dragleave', () => {
    dropZone.classList.remove('border-amber-500', 'bg-amber-50/50');
  });

  dropZone?.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('border-amber-500', 'bg-amber-50/50');
    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      if (inputItaca) {
        inputItaca.files = e.dataTransfer.files;
        actualizarInfoArchivo();
      }
    }
  });

  inputItaca?.addEventListener('change', () => {
    actualizarInfoArchivo();
  });

  function actualizarInfoArchivo() {
    if (inputItaca && inputItaca.files && inputItaca.files[0]) {
      const f = inputItaca.files[0];
      const kb = (f.size / 1024).toFixed(1);
      if (textoSeleccionado) {
        textoSeleccionado.innerHTML = `<span class="text-emerald-700 font-bold"><i class="fa-solid fa-file-code mr-1.5"></i>${f.name}</span> <span class="text-slate-400 text-[10px]">(${kb} KB)</span>`;
      }
      if (btnEjecutar) {
        btnEjecutar.disabled = false;
        btnEjecutar.classList.remove('opacity-40', 'cursor-not-allowed');
        btnEjecutar.classList.add('hover:bg-amber-700', 'shadow-md');
      }
    } else {
      resetModal();
    }
  }

  btnEjecutar?.addEventListener('click', async () => {
    if (!inputItaca || !inputItaca.files || !inputItaca.files[0]) return;
    const file = inputItaca.files[0];
    const formData = new FormData();
    formData.append('file', file);
    formData.append('tipo', 'itaca');

    try {
      btnEjecutar.disabled = true;
      btnEjecutar.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i><span>Importando datos de ITACA...</span>`;

      const res = await fetch('/api/preparacion/subir-fichero', {
        method: 'POST',
        body: formData
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Error al cargar el fichero de ITACA');
      }

      const data = await res.json();
      modalItaca?.classList.add('hidden');

      // Recargar datos y comparativa
      await cargarRecursos();
      await cargarComparativa();
      await cargarGruposTrabajo();
      await cargarComparativaCursos();
      await cargarCursosTrabajo();
      await cargarComparativaSesiones();
      await cargarSesionesTrabajo();
      await cargarComparativaOcupaciones();
      await cargarOcupacionesTrabajo();
      await cargarComparativaAulas();
      await cargarAulasTrabajo();
      await cargarComparativaMaterias();
      await cargarMateriasTrabajo();
      await cargarComparativaDocentes();
      await cargarDepartamentosTrabajo();
     await cargarDocentesTrabajo();
      await cargarGuardiasTrabajo();
      await cargarReunionesTrabajo();

      // Asegurar que la vista activa es la de importación para revisar la comparativa
      cambiarPestana('tab-importacion-grupos');

      alert(`Datos de ITACA importados correctamente (${file.name}):\n• ${data.grupos || 0} grupos actualizados\n• ${data.docentes || 0} docentes disponibles\n• ${data.aulas || 0} aulas disponibles.`);
    } catch (err) {
      alert(`Error al importar ITACA: ${err.message}`);
    } finally {
      if (btnEjecutar) {
        btnEjecutar.disabled = false;
        btnEjecutar.innerHTML = `<i class="fa-solid fa-upload"></i><span>Importar Datos de ITACA</span>`;
      }
    }
  });
}


// ----------------------------------------------------------------------------
// Menú de Gestión del Fichero .xghc (Nuevo, Cargar, Exportar)
// ----------------------------------------------------------------------------
function setupMenuGestionXghc() {
  // 1. Exportar fichero .xghc
  const exportar = () => {
    window.location.href = '/api/preparacion/exportar-xghc';
  };

  document.getElementById('btnMenuExportar')?.addEventListener('click', exportar);
  document.getElementById('btnExportarDesdeModalNuevo')?.addEventListener('click', exportar);
  document.getElementById('btnExportarDesdeModalCargar')?.addEventListener('click', exportar);

  // 2. Nuevo: Cuadro de seguridad con palabra "Borrar"
  const modalNuevo = document.getElementById('modalNuevo');
  const btnNuevo = document.getElementById('btnMenuNuevo');
  const btnCancelarNuevo = document.getElementById('btnCancelarNuevo');
  const inputConfirmarBorrar = document.getElementById('inputConfirmarBorrar');
  const btnConfirmarBorrar = document.getElementById('btnConfirmarBorrar');

  btnNuevo?.addEventListener('click', () => {
    if (modalNuevo) {
      if (inputConfirmarBorrar) inputConfirmarBorrar.value = '';
      if (btnConfirmarBorrar) {
        btnConfirmarBorrar.disabled = true;
        btnConfirmarBorrar.classList.add('opacity-40', 'cursor-not-allowed');
        btnConfirmarBorrar.classList.remove('hover:bg-rose-700', 'shadow-md');
      }
      modalNuevo.classList.remove('hidden');
      setTimeout(() => inputConfirmarBorrar?.focus(), 50);
    }
  });

  btnCancelarNuevo?.addEventListener('click', () => {
    modalNuevo?.classList.add('hidden');
  });

  inputConfirmarBorrar?.addEventListener('input', (e) => {
    const esValido = e.target.value.trim() === 'Borrar';
    if (btnConfirmarBorrar) {
      btnConfirmarBorrar.disabled = !esValido;
      if (esValido) {
        btnConfirmarBorrar.classList.remove('opacity-40', 'cursor-not-allowed');
        btnConfirmarBorrar.classList.add('hover:bg-rose-700', 'shadow-md');
      } else {
        btnConfirmarBorrar.classList.add('opacity-40', 'cursor-not-allowed');
        btnConfirmarBorrar.classList.remove('hover:bg-rose-700', 'shadow-md');
      }
    }
  });

  inputConfirmarBorrar?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && btnConfirmarBorrar && !btnConfirmarBorrar.disabled) {
      btnConfirmarBorrar.click();
    }
  });

  btnConfirmarBorrar?.addEventListener('click', async () => {
    if (btnConfirmarBorrar.disabled) return;
    try {
      btnConfirmarBorrar.disabled = true;
      btnConfirmarBorrar.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i><span>Borrando...</span>`;

      const res = await fetch('/api/preparacion/nuevo', { method: 'POST' });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Error al reiniciar tablas');
      }

      modalNuevo?.classList.add('hidden');
      state.grupoActivoCodigo = null;
      state.plantillaActiva = null;

      // Limpiar panel lateral
      const titleElem = document.getElementById('panelGrupoTitulo');
      if (titleElem) titleElem.textContent = 'Selecciona un grupo';
      const subTitleElem = document.getElementById('panelGrupoSubtitulo');
      if (subTitleElem) subTitleElem.textContent = 'Haz clic en una fila para ver y editar su disponibilidad semanal';
      const gridElem = document.getElementById('penalaraGridContainer');
      if (gridElem) gridElem.innerHTML = '';

      await cargarRecursos();
      await cargarComparativa();
      await cargarGruposTrabajo();
      await cargarComparativaCursos();
      await cargarCursosTrabajo();
      await cargarComparativaSesiones();
      await cargarSesionesTrabajo();
      await cargarComparativaOcupaciones();
      await cargarOcupacionesTrabajo();
      await cargarComparativaAulas();
      await cargarAulasTrabajo();
      await cargarComparativaMaterias();
      await cargarMateriasTrabajo();
      await cargarComparativaDocentes();
      await cargarDepartamentosTrabajo();
     await cargarDocentesTrabajo();
      await cargarGuardiasTrabajo();
      await cargarReunionesTrabajo();
      await cargarConjuntosAulasTrabajo();
      await cargarComplementariasTrabajo();
      await cargarSesionesLectivasResumen();

      alert('Base de datos reiniciada. Se han vaciado todas las tablas de preparación.');
    } catch (err) {
      alert(`Error al reiniciar: ${err.message}`);
    } finally {
      if (btnConfirmarBorrar) {
        btnConfirmarBorrar.disabled = false;
        btnConfirmarBorrar.innerHTML = `<i class="fa-solid fa-trash-can"></i><span>Borrar y Crear Nuevo</span>`;
      }
    }
  });

  // 3. Cargar: Modal de carga de fichero .xghc
  const modalCargar = document.getElementById('modalCargar');
  const btnCargar = document.getElementById('btnMenuCargar');
  const btnCerrarModalCargar = document.getElementById('btnCerrarModalCargar');
  const btnCancelarCargar = document.getElementById('btnCancelarCargar');
  const dropZoneXghc = document.getElementById('dropZoneXghc');
  const inputCargarXghc = document.getElementById('inputCargarFicheroXghc');
  const textoArchivoSeleccionado = document.getElementById('textoArchivoSeleccionado');
  const btnEjecutarCargaXghc = document.getElementById('btnEjecutarCargaXghc');

  const resetModalCargar = () => {
    if (inputCargarXghc) inputCargarXghc.value = '';
    if (textoArchivoSeleccionado) {
      textoArchivoSeleccionado.innerHTML = 'Haz clic aquí o arrastra tu archivo .xghc';
    }
    if (btnEjecutarCargaXghc) {
      btnEjecutarCargaXghc.disabled = true;
      btnEjecutarCargaXghc.classList.add('opacity-40', 'cursor-not-allowed');
      btnEjecutarCargaXghc.classList.remove('hover:bg-amber-700', 'shadow-md');
    }
  };

  btnCargar?.addEventListener('click', () => {
    resetModalCargar();
    modalCargar?.classList.remove('hidden');
  });

  btnCerrarModalCargar?.addEventListener('click', () => modalCargar?.classList.add('hidden'));
  btnCancelarCargar?.addEventListener('click', () => modalCargar?.classList.add('hidden'));

  dropZoneXghc?.addEventListener('click', () => inputCargarXghc?.click());

  dropZoneXghc?.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZoneXghc.classList.add('border-amber-500', 'bg-amber-50/50');
  });

  dropZoneXghc?.addEventListener('dragleave', () => {
    dropZoneXghc.classList.remove('border-amber-500', 'bg-amber-50/50');
  });

  dropZoneXghc?.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZoneXghc.classList.remove('border-amber-500', 'bg-amber-50/50');
    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      if (inputCargarXghc) {
        inputCargarXghc.files = e.dataTransfer.files;
        actualizarInfoArchivoCargar();
      }
    }
  });

  inputCargarXghc?.addEventListener('change', () => {
    actualizarInfoArchivoCargar();
  });

  function actualizarInfoArchivoCargar() {
    if (inputCargarXghc && inputCargarXghc.files && inputCargarXghc.files[0]) {
      const f = inputCargarXghc.files[0];
      const kb = (f.size / 1024).toFixed(1);
      if (textoArchivoSeleccionado) {
        textoArchivoSeleccionado.innerHTML = `<span class="text-emerald-700 font-bold"><i class="fa-solid fa-file-lines mr-1.5"></i>${f.name}</span> <span class="text-slate-400 text-[10px]">(${kb} KB)</span>`;
      }
      if (btnEjecutarCargaXghc) {
        btnEjecutarCargaXghc.disabled = false;
        btnEjecutarCargaXghc.classList.remove('opacity-40', 'cursor-not-allowed');
        btnEjecutarCargaXghc.classList.add('hover:bg-amber-700', 'shadow-md');
      }
    } else {
      resetModalCargar();
    }
  }

  btnEjecutarCargaXghc?.addEventListener('click', async () => {
    if (!inputCargarXghc || !inputCargarXghc.files || !inputCargarXghc.files[0]) return;
    const file = inputCargarXghc.files[0];
    const formData = new FormData();
    formData.append('file', file);

    try {
      btnEjecutarCargaXghc.disabled = true;
      btnEjecutarCargaXghc.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i><span>Cargando e importando...</span>`;

      const res = await fetch('/api/preparacion/cargar-xghc', {
        method: 'POST',
        body: formData
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Error al cargar el fichero .xghc');
      }

      const data = await res.json();
      modalCargar?.classList.add('hidden');

      await cargarRecursos();
      await cargarComparativa();
      await cargarGruposTrabajo();
      await cargarComparativaCursos();
      await cargarCursosTrabajo();
      await cargarComparativaSesiones();
      await cargarSesionesTrabajo();
      await cargarComparativaOcupaciones();
      await cargarOcupacionesTrabajo();
      await cargarComparativaAulas();
      await cargarAulasTrabajo();
      await cargarComparativaMaterias();
      await cargarMateriasTrabajo();
      await cargarComparativaDocentes();
      await cargarDepartamentosTrabajo();
     await cargarDocentesTrabajo();
      await cargarGuardiasTrabajo();
      await cargarReunionesTrabajo();
      await cargarConjuntosAulasTrabajo();
      await cargarComplementariasTrabajo();
      await cargarSesionesLectivasResumen();

      // Cambiar automáticamente a la pestaña de edición de grupos para ver el resultado
      cambiarPestana('tab-edicion-grupos');

      const totalGrupos = data.grupos_cargados ?? data.grupos ?? 0;
      const totalAulas = data.aulas_cargadas ?? data.aulas ?? 0;
      const totalDocentes = data.docentes_cargados ?? data.profesores ?? data.docentes ?? 0;
      const totalMaterias = data.materias_cargadas ?? data.materias ?? 0;

      alert(`Fichero cargado con éxito:\n• ${totalGrupos} grupos importados\n• ${totalAulas} aulas disponibles\n• ${totalDocentes} docentes disponibles\n• ${totalMaterias} materias disponibles.`);
    } catch (err) {
      alert(`Error al cargar .xghc: ${err.message}`);
    } finally {
      if (btnEjecutarCargaXghc) {
        btnEjecutarCargaXghc.disabled = false;
        btnEjecutarCargaXghc.innerHTML = `<i class="fa-solid fa-upload"></i><span>Cargar en Base de Datos</span>`;
      }
    }
  });
}


// ============================================================================
// MÓDULO DE DEPARTAMENTOS (EDICIÓN INTERNA)
// ============================================================================

function actualizarIconosSortDepartamentosTrabajo() {
  const { col, asc } = state.sortDepartamentosTrabajo;
  const cols = ['nombre', 'nombre_completo', 'num_profesores'];
  cols.forEach(c => {
    const icon = document.getElementById(`sort-icon-depttrab-${c}`);
    if (!icon) return;
    if (c === col) {
      icon.className = asc ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs' : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
}

function ordenarDepartamentosTrabajo(col) {
  if (state.sortDepartamentosTrabajo.col === col) {
    state.sortDepartamentosTrabajo.asc = !state.sortDepartamentosTrabajo.asc;
  } else {
    state.sortDepartamentosTrabajo.col = col;
    state.sortDepartamentosTrabajo.asc = true;
  }
  actualizarIconosSortDepartamentosTrabajo();
  renderDepartamentosTrabajo();
}

async function cargarDepartamentosTrabajo() {
  try {
    const res = await fetch('/api/preparacion/departamentos');
    if (!res.ok) throw new Error('Error al obtener departamentos de trabajo');
    const data = await res.json();
    state.departamentosTrabajo = Array.isArray(data) ? data : (data.departamentos || []);
    if (state.recursos) {
      state.recursos.departamentos = state.departamentosTrabajo;
    }

    const badgeTotal = document.getElementById('badgeDepartamentosTrabajoTotal');
    if (badgeTotal) badgeTotal.textContent = state.departamentosTrabajo.length;

    const badgeNav = document.getElementById('badgeConteoDepartamentosTrabajo');
    if (badgeNav) badgeNav.textContent = state.departamentosTrabajo.length;

    if (state.departamentoActivoCodigo && !state.departamentosTrabajo.some(d => d.codigo === state.departamentoActivoCodigo)) {
      state.departamentoActivoCodigo = null;
    }
    if (!state.departamentoActivoCodigo && state.departamentosTrabajo.length > 0) {
      state.departamentoActivoCodigo = state.departamentosTrabajo[0].codigo;
    }

    renderDepartamentosTrabajo();
    renderDetalleDepartamento();
    renderDocentesTrabajo();
    renderMateriasTrabajo();
  } catch (err) {
    console.error(err);
    const tbody = document.getElementById('tbodyDepartamentosTrabajo');
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="5" class="text-center py-6 text-rose-500 font-medium">Error al cargar departamentos de trabajo: ${err.message}</td></tr>`;
    }
  }
}

function renderDepartamentosTrabajo() {
  const tbody = document.getElementById('tbodyDepartamentosTrabajo');
  if (!tbody) return;

  const q = state.filtroDepartamentosTrabajoTexto;
  let filtrados = state.departamentosTrabajo.filter(d => {
    return !q ||
      (d.codigo || '').toLowerCase().includes(q) ||
      (d.nombre || '').toLowerCase().includes(q) ||
      (d.nombre_completo || '').toLowerCase().includes(q);
  });

  const { col, asc } = state.sortDepartamentosTrabajo;
  filtrados.sort((a, b) => compararValores(a[col] ?? '', b[col] ?? '', asc));

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" class="text-center py-8 text-slate-400">No se encontraron departamentos en la base de datos interna.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(d => {
    const safeCod = (d.codigo || '').replace(/"/g, '&quot;');
    const safeNom = (d.nombre || d.codigo || '').replace(/"/g, '&quot;');
    const safeNomComp = (d.nombre_completo || d.nombre || d.codigo || '').replace(/"/g, '&quot;');
    const activo = d.codigo === state.departamentoActivoCodigo;
    const numProfes = Number(d.num_profesores) || 0;

    return `
      <tr class="cursor-pointer transition-colors ${activo ? 'bg-teal-50/90 ring-1 ring-inset ring-teal-300' : 'hover:bg-slate-50'}" data-codigo="${safeCod}">
        <td class="py-2 px-3">
          <input type="text" class="input-dept-nombre font-medium text-slate-900 bg-transparent hover:bg-white focus:bg-white border border-transparent hover:border-slate-300 focus:border-amber-400 rounded px-2 py-1 text-xs w-full focus:outline-none focus:ring-1 focus:ring-amber-400 transition-colors" value="${safeNom}" title="Modificar nombre del departamento">
        </td>
        <td class="py-2 px-3">
          <input type="text" class="input-dept-nombre-completo text-slate-700 bg-transparent hover:bg-white focus:bg-white border border-transparent hover:border-slate-300 focus:border-amber-400 rounded px-2 py-1 text-xs w-full focus:outline-none focus:ring-1 focus:ring-amber-400 transition-colors" value="${safeNomComp}" placeholder="Nombre completo">
        </td>
        <td class="py-2 px-2 text-center font-bold text-teal-700">${numProfes}</td>
        <td class="py-2 px-2 text-center">
          <button type="button" class="btn-eliminar-dept text-rose-500 hover:text-rose-700 hover:bg-rose-50 p-1.5 rounded transition-colors" title="Eliminar departamento">
            <i class="fa-solid fa-trash-can text-xs"></i>
          </button>
        </td>
        <td class="py-2 px-2 text-center" id="syncStatusDept-${safeCod}">
          <i class="fa-solid fa-cloud-arrow-up text-slate-300 text-xs"></i>
        </td>
      </tr>
    `;
  }).join('');

  tbody.querySelectorAll('tr').forEach(row => {
    const codOriginal = row.getAttribute('data-codigo');
    const d = state.departamentosTrabajo.find(item => item.codigo === codOriginal);
    if (!d) return;

    row.addEventListener('click', (e) => {
      if (e.target.closest('input') || e.target.closest('button')) return;
      seleccionarDepartamento(codOriginal);
    });

    const inputNom = row.querySelector('.input-dept-nombre');
    inputNom?.addEventListener('change', async (e) => {
      const nuevoNom = (e.target.value || '').trim();
      if (!nuevoNom || nuevoNom === codOriginal) {
        e.target.value = codOriginal;
        return;
      }
      if (state.departamentoActivoCodigo === codOriginal) {
        state.departamentoActivoCodigo = nuevoNom;
      }
      await guardarCambioDepartamento(codOriginal, { nuevo_codigo: nuevoNom, nombre: nuevoNom });
    });

    const inputNomComp = row.querySelector('.input-dept-nombre-completo');
    inputNomComp?.addEventListener('change', async (e) => {
      await guardarCambioDepartamento(d.codigo, { nombre_completo: e.target.value });
    });

    const btnDel = row.querySelector('.btn-eliminar-dept');
    btnDel?.addEventListener('click', async (e) => {
      e.stopPropagation();
      await eliminarDepartamento(d.codigo);
    });
  });
}

function seleccionarDepartamento(codigo) {
  state.departamentoActivoCodigo = codigo;
  state.filtroProfesoresDepartamentoTexto = '';
  const f = document.getElementById('filtroProfesoresDepartamento');
  if (f) f.value = '';
  renderDepartamentosTrabajo();
  renderDetalleDepartamento();
}

function ordenarProfesoresDepartamento(col) {
  if (state.sortProfesoresDepartamento.col === col) {
    state.sortProfesoresDepartamento.asc = !state.sortProfesoresDepartamento.asc;
  } else {
    state.sortProfesoresDepartamento.col = col;
    state.sortProfesoresDepartamento.asc = true;
  }
  ['abreviatura', 'nombre_completo'].forEach(c => {
    const icon = document.getElementById(`sort-icon-dptoprof-${c}`);
    if (!icon) return;
    if (c === state.sortProfesoresDepartamento.col) {
      icon.className = state.sortProfesoresDepartamento.asc
        ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs'
        : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
  renderDetalleDepartamento();
}

function renderDetalleDepartamento() {
  const emptyEl = document.getElementById('departamentoDetalleVacio');
  const contentEl = document.getElementById('departamentoDetalleContenido');
  if (!emptyEl || !contentEl) return;

  const dpto = state.departamentosTrabajo.find(d => d.codigo === state.departamentoActivoCodigo);
  if (!dpto) {
    emptyEl.classList.remove('hidden');
    contentEl.classList.add('hidden');
    return;
  }

  emptyEl.classList.add('hidden');
  contentEl.classList.remove('hidden');

  document.getElementById('departamentoDetalleTitulo').textContent = dpto.nombre || dpto.codigo;
  document.getElementById('departamentoDetalleSubtitulo').textContent = dpto.nombre_completo && dpto.nombre_completo !== dpto.nombre
    ? dpto.nombre_completo
    : `Código: ${dpto.codigo}`;
  const profes = dpto.profesores || [];
  document.getElementById('departamentoDetallePillProfes').textContent = `${profes.length} profesores`;

  // Rellenar selector de profesores que aún no pertenecen a este departamento
  const selEl = document.getElementById('selectNuevoProfesorDepartamento');
  if (selEl) {
    const yaEnDpto = new Set(profes.map(p => p.codigo));
    const disponibles = (state.docentesTrabajo || [])
      .filter(doc => !yaEnDpto.has(doc.codigo))
      .sort((a, b) => (a.abreviatura || a.codigo || '').toLowerCase().localeCompare((b.abreviatura || b.codigo || '').toLowerCase(), 'es'));

    selEl.innerHTML = `<option value="">Selecciona un profesor (${disponibles.length} disponibles)...</option>` +
      disponibles.map(doc => {
        const ab = doc.abreviatura || doc.codigo;
        const nc = doc.nombre_completo && doc.nombre_completo !== ab ? ` — ${doc.nombre_completo}` : '';
        const depActual = doc.departamento ? ` [${doc.departamento}]` : '';
        return `<option value="${escapeHtml(doc.codigo)}">${escapeHtml(ab)}${escapeHtml(nc)}${escapeHtml(depActual)}</option>`;
      }).join('');
  }

  // Renderizar tabla de profesores del departamento
  const tbody = document.getElementById('tbodyProfesoresDepartamento');
  if (!tbody) return;

  const q = state.filtroProfesoresDepartamentoTexto;
  const filtrados = profes.filter(p => {
    if (!q) return true;
    return (p.abreviatura || '').toLowerCase().includes(q)
      || (p.nombre_completo || '').toLowerCase().includes(q)
      || (p.codigo || '').toLowerCase().includes(q);
  });

  const { col: dptoCol, asc: dptoAsc } = state.sortProfesoresDepartamento || { col: 'abreviatura', asc: true };
  filtrados.sort((a, b) => {
    const valA = (a[dptoCol] || a.codigo || '').toString().toLowerCase();
    const valB = (b[dptoCol] || b.codigo || '').toString().toLowerCase();
    return dptoAsc ? valA.localeCompare(valB, 'es') : valB.localeCompare(valA, 'es');
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="3" class="py-8 text-center text-slate-400">No hay profesores asignados a este departamento.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(p => `
    <tr class="hover:bg-slate-50">
      <td class="py-2 px-3 font-mono font-bold text-slate-800">${escapeHtml(p.abreviatura || p.codigo)}</td>
      <td class="py-2 px-3 font-medium text-slate-700">${escapeHtml(p.nombre_completo || p.codigo)}</td>
      <td class="py-2 px-2 text-center">
        <button
          type="button"
          onclick="quitarProfesorDepartamentoUI('${escapeHtml(dpto.codigo)}', '${escapeHtml(p.codigo)}', '${escapeHtml(p.abreviatura || p.codigo)}')"
          class="p-1.5 text-rose-500 hover:text-rose-700 hover:bg-rose-50 rounded-md transition-colors"
          title="Quitar profesor de este departamento"
        >
          <i class="fa-solid fa-trash-can text-xs"></i>
        </button>
      </td>
    </tr>
  `).join('');
}

async function agregarProfesorDepartamentoUI() {
  const codigoDpto = state.departamentoActivoCodigo;
  if (!codigoDpto) return;
  const selEl = document.getElementById('selectNuevoProfesorDepartamento');
  const profesor = (selEl?.value || '').trim();
  if (!profesor) {
    alert('Selecciona un profesor para añadirlo al departamento.');
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/departamentos/${encodeURIComponent(codigoDpto)}/profesores`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ profesor })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al añadir profesor al departamento');
    await cargarDocentesTrabajo();
    await cargarDepartamentosTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function quitarProfesorDepartamentoUI(codigoDpto, profesor, etiqueta) {
  if (!confirm(`¿Quitar a "${etiqueta}" del departamento "${codigoDpto}"?`)) return;
  try {
    const res = await fetch(`/api/preparacion/departamentos/${encodeURIComponent(codigoDpto)}/profesores/${encodeURIComponent(profesor)}`, {
      method: 'DELETE'
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al quitar profesor del departamento');
    await cargarDocentesTrabajo();
    await cargarDepartamentosTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function crearNuevoDepartamento() {
  const input = document.getElementById('inputNuevoDepartamentoNombre');
  const nombre = (input?.value || '').trim();
  if (!nombre) {
    alert('Escribe un nombre para el nuevo departamento.');
    input?.focus();
    return;
  }

  try {
    const res = await fetch('/api/preparacion/departamentos', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nombre, nombre_completo: nombre })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al crear el departamento');
    }
    if (input) input.value = '';
    await cargarDepartamentosTrabajo();
 } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function guardarCambioDepartamento(codigoOriginal, payload) {
  const syncIcon = document.getElementById(`syncStatusDept-${codigoOriginal}`);
  if (syncIcon) {
    syncIcon.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-amber-500 text-xs"></i>`;
  }

  try {
    const res = await fetch(`/api/preparacion/departamentos/${encodeURIComponent(codigoOriginal)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al actualizar el departamento');
    }

    await cargarDepartamentosTrabajo();
   if (payload.nuevo_codigo && payload.nuevo_codigo !== codigoOriginal) {
      await cargarDocentesTrabajo();
      await cargarMateriasTrabajo();
    }
  } catch (err) {
    if (syncIcon) {
      syncIcon.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-rose-500 text-xs" title="Error"></i>`;
    }
    alert(`Error al actualizar departamento: ${err.message}`);
    await cargarDepartamentosTrabajo();
 }
}

async function eliminarDepartamento(codigo) {
  if (!confirm(`¿Seguro que deseas eliminar el departamento "${codigo}"?`)) {
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/departamentos/${encodeURIComponent(codigo)}`, {
      method: 'DELETE'
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al eliminar el departamento');
    }
    await cargarDepartamentosTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}


// ============================================================================
// MÓDULO DE SERVICIOS DE GUARDIAS (EDICIÓN INTERNA)
// ============================================================================

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function actualizarIconosSortGuardiasTrabajo() {
  const { col, asc } = state.sortGuardiasTrabajo;
  const cols = ['nombre', 'num_profesores', 'guardias_asignadas', 'huecos_cubrir', 'diferencia'];
  cols.forEach(c => {
    const icon = document.getElementById(`sort-icon-guardtrab-${c}`);
    if (!icon) return;
    if (c === col) {
      icon.className = asc
        ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs'
        : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
}

function ordenarGuardiasTrabajo(col) {
  if (state.sortGuardiasTrabajo.col === col) {
    state.sortGuardiasTrabajo.asc = !state.sortGuardiasTrabajo.asc;
  } else {
    state.sortGuardiasTrabajo.col = col;
    state.sortGuardiasTrabajo.asc = true;
  }
  actualizarIconosSortGuardiasTrabajo();
  renderGuardiasTrabajo();
}

async function cargarGuardiasTrabajo() {
  try {
    const res = await fetch('/api/preparacion/guardias');
    const data = await res.json();
    state.guardiasTrabajo = Array.isArray(data) ? data : [];

    const total = state.guardiasTrabajo.length;
    const badgeTotal = document.getElementById('badgeGuardiasTrabajoTotal');
    if (badgeTotal) badgeTotal.textContent = total;
    const badgeNav = document.getElementById('badgeConteoGuardiasTrabajo');
    if (badgeNav) badgeNav.textContent = total;

    if (state.guardiaActivaCodigo && !state.guardiasTrabajo.some(g => g.codigo === state.guardiaActivaCodigo)) {
      state.guardiaActivaCodigo = null;
    }
    if (!state.guardiaActivaCodigo && state.guardiasTrabajo.length > 0) {
      state.guardiaActivaCodigo = state.guardiasTrabajo[0].codigo;
    }

    renderGuardiasTrabajo();
    renderDetalleGuardia();
    if (state.guardiaActivaCodigo) {
      await cargarPlantillaGuardiaParaVisor(state.guardiaActivaCodigo);
    }
  } catch (err) {
    console.error('Error al cargar servicios de guardias:', err);
    const tbody = document.getElementById('tbodyGuardiasTrabajo');
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="5" class="py-8 text-center text-rose-500">Error al cargar los servicios de guardias.</td></tr>`;
    }
  }
}

function renderGuardiasTrabajo() {
  const tbody = document.getElementById('tbodyGuardiasTrabajo');
  if (!tbody) return;

  const q = state.filtroGuardiasTrabajoTexto;
  const filtradas = state.guardiasTrabajo.filter(g => {
    if (!q) return true;
    return (g.nombre || '').toLowerCase().includes(q) || (g.codigo || '').toLowerCase().includes(q);
  });

  const { col, asc } = state.sortGuardiasTrabajo;
  filtradas.sort((a, b) => {
    let valA = a[col];
    let valB = b[col];
    if (typeof valA === 'number' || typeof valB === 'number') {
      const diff = (Number(valA) || 0) - (Number(valB) || 0);
      return asc ? diff : -diff;
    }
    valA = (valA || '').toString().toLowerCase();
    valB = (valB || '').toString().toLowerCase();
    return asc ? valA.localeCompare(valB, 'es') : valB.localeCompare(valA, 'es');
  });

  if (filtradas.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" class="py-8 text-center text-slate-400">No hay servicios de guardias que coincidan con el filtro.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtradas.map(g => {
    const activo = g.codigo === state.guardiaActivaCodigo;
    const diff = Number(g.diferencia) || 0;
    let badgeBalance = '';
    if (diff === 0) {
      badgeBalance = `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800">Cuadra</span>`;
    } else if (diff < 0) {
      badgeBalance = `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-100 text-rose-800">Faltan ${Math.abs(diff)}</span>`;
    } else {
      badgeBalance = `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold bg-sky-100 text-sky-800">Sobran +${diff}</span>`;
    }

    const etiquetas = [];
    if (g.en_recreos) etiquetas.push(`<span class="text-[10px] px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 font-semibold">Recreos</span>`);
    if (g.lectiva) etiquetas.push(`<span class="text-[10px] px-1.5 py-0.5 rounded bg-indigo-100 text-indigo-800 font-semibold">Lectiva</span>`);

    return `
      <tr onclick="seleccionarGuardia('${escapeHtml(g.codigo)}')" class="cursor-pointer transition-colors ${activo ? 'bg-teal-50/90 ring-1 ring-inset ring-teal-300' : 'hover:bg-slate-50'}">
        <td class="py-2.5 px-3">
          <div class="flex items-center flex-wrap gap-1.5">
            <span class="font-bold text-slate-800">${escapeHtml(g.nombre)}</span>
            ${etiquetas.join('')}
          </div>
        </td>
        <td class="py-2.5 px-2 text-center font-semibold text-slate-700">${g.num_profesores}</td>
        <td class="py-2.5 px-2 text-center font-bold text-teal-700">${g.guardias_asignadas}</td>
        <td class="py-2.5 px-2 text-center font-bold text-slate-800">${g.huecos_cubrir}</td>
        <td class="py-2.5 px-2 text-center">${badgeBalance}</td>
      </tr>
    `;
  }).join('');
}

function ordenarIntegrantesGuardia(col) {
  if (state.sortIntegrantesGuardia.col === col) {
    state.sortIntegrantesGuardia.asc = !state.sortIntegrantesGuardia.asc;
  } else {
    state.sortIntegrantesGuardia.col = col;
    state.sortIntegrantesGuardia.asc = true;
  }
  const cols = ['abreviatura', 'nombre_completo', 'numeroDeGuardias'];
  cols.forEach(c => {
    const icon = document.getElementById(`sort-icon-guardint-${c}`);
    if (!icon) return;
    if (c === state.sortIntegrantesGuardia.col) {
      icon.className = state.sortIntegrantesGuardia.asc
        ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs'
        : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
  renderDetalleGuardia();
}

function seleccionarGuardia(codigo) {
  state.guardiaActivaCodigo = codigo;
  state.filtroIntegrantesGuardiaTexto = '';
  const filtroEl = document.getElementById('filtroIntegrantesGuardia');
  if (filtroEl) filtroEl.value = '';
  renderGuardiasTrabajo();
  renderDetalleGuardia();
  cargarPlantillaGuardiaParaVisor(codigo);
}

function actualizarHuecosGuardiaEnUI(codigo, nuevosHuecos) {
  if (typeof nuevosHuecos !== 'number') return;
  const guardia = state.guardiasTrabajo.find(g => g.codigo === codigo);
  if (guardia) {
    guardia.huecos_cubrir = nuevosHuecos;
    guardia.diferencia = (Number(guardia.guardias_asignadas) || 0) - nuevosHuecos;
    renderGuardiasTrabajo();
    const pillHuecos = document.getElementById('guardiaDetallePillHuecos');
    if (pillHuecos) pillHuecos.textContent = `${nuevosHuecos} huecos`;
  }
}

async function cargarPlantillaGuardiaParaVisor(codigo) {
  if (!codigo) return;
  try {
    const res = await fetch(`/api/preparacion/guardias/plantilla/${encodeURIComponent(codigo)}`);
    if (!res.ok) throw new Error(`HTTP ${res.status} al cargar plantilla de la guardia`);
    state.plantillaGuardiaActiva = await res.json();
    renderPlantillaGuardiaPeñalara();
  } catch (err) {
    console.error(err);
    const container = document.getElementById('penalaraGridGuardiaContainer');
    if (container) {
      container.innerHTML = `<div class="col-span-full p-3 text-[11px] text-rose-600 text-center bg-rose-50">${err.message}</div>`;
    }
  }
}

function renderPlantillaGuardiaPeñalara() {
  const p = state.plantillaGuardiaActiva;
  if (!p) return;

  const elTitulo = document.getElementById('panelGuardiaTitulo');
  if (elTitulo) elTitulo.textContent = p.guardia_nombre || p.guardia_codigo;
  const elSub = document.getElementById('panelGuardiaSubtitulo');
  if (elSub) {
    elSub.textContent = p.en_recreos ? 'Guardia de recreos (solo patios)' : 'Guardia en sesiones lectivas';
  }

  const container = document.getElementById('penalaraGridGuardiaContainer');
  if (!container) return;

  container.innerHTML = construirHtmlRejillaPenalara(p, ICONOS_GUARDIA, !p.en_recreos);

  container.querySelector('#headerAllCells')?.addEventListener('click', async () => {
    await cambiarBloqueGuardia('todo');
  });

  container.querySelectorAll('.penalara-header[data-col-dia]').forEach(el => {
    el.addEventListener('click', async () => {
      const dia = parseInt(el.getAttribute('data-col-dia'), 10);
      await cambiarBloqueGuardia('columna', dia);
    });
  });

  container.querySelectorAll('.penalara-cell-idx[data-row-num]').forEach(el => {
    el.addEventListener('click', async () => {
      const sesNum = parseInt(el.getAttribute('data-row-num'), 10);
      await cambiarBloqueGuardia('fila', sesNum);
    });
  });

  container.querySelectorAll('.penalara-cell').forEach(cell => {
    cell.addEventListener('click', async () => {
      const dia = parseInt(cell.getAttribute('data-dia'), 10);
      const tramoIdx = parseInt(cell.getAttribute('data-tramo'), 10);
      await alternarCeldaPlantillaGuardia(dia, tramoIdx, cell);
    });
  });
}

async function cambiarBloqueGuardia(tipo, valor = null) {
  if (!state.guardiaActivaCodigo) return;
  try {
    const res = await fetch(`/api/preparacion/guardias/plantilla/${encodeURIComponent(state.guardiaActivaCodigo)}/bloque`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tipo, valor })
    });
    if (!res.ok) throw new Error('Error al cambiar en lote');
    const data = await res.json();
    actualizarHuecosGuardiaEnUI(state.guardiaActivaCodigo, data.huecos_cubrir);
    await cargarPlantillaGuardiaParaVisor(state.guardiaActivaCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function alternarCeldaPlantillaGuardia(dia, tramoIdx, cellElem) {
  if (!state.guardiaActivaCodigo) return;
  try {
    const res = await fetch(`/api/preparacion/guardias/plantilla/${encodeURIComponent(state.guardiaActivaCodigo)}/alternar`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dia, tramo_idx: tramoIdx })
    });
    if (!res.ok) throw new Error('Error al actualizar disponibilidad');
    const data = await res.json();
    const nuevoEstado = data.nuevo_estado;

    cellElem.setAttribute('data-estado', nuevoEstado);
    cellElem.innerHTML = ICONOS_GUARDIA[nuevoEstado] || ICONOS_GUARDIA.disponible;

    if (state.plantillaGuardiaActiva) {
      const fila = state.plantillaGuardiaActiva.filas.find(f => f.tramo_idx === tramoIdx);
      if (fila) fila.dias[String(dia)] = nuevoEstado;
    }
    actualizarHuecosGuardiaEnUI(state.guardiaActivaCodigo, data.huecos_cubrir);
  } catch (err) {
    console.error(err);
  }
}

async function aplicarPatronGuardia(patron) {
  if (!state.guardiaActivaCodigo) {
    alert('Selecciona una guardia primero.');
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/guardias/plantilla/${encodeURIComponent(state.guardiaActivaCodigo)}/patron`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ patron })
    });
    if (!res.ok) throw new Error('Error al aplicar patrón');
    const data = await res.json();
    actualizarHuecosGuardiaEnUI(state.guardiaActivaCodigo, data.huecos_cubrir);
    await cargarPlantillaGuardiaParaVisor(state.guardiaActivaCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

function renderDetalleGuardia() {
  const emptyEl = document.getElementById('guardiaDetalleVacio');
  const contentEl = document.getElementById('guardiaDetalleContenido');
  if (!emptyEl || !contentEl) return;

  const guardia = state.guardiasTrabajo.find(g => g.codigo === state.guardiaActivaCodigo);
  if (!guardia) {
    emptyEl.classList.remove('hidden');
    contentEl.classList.add('hidden');
    return;
  }

  emptyEl.classList.add('hidden');
  contentEl.classList.remove('hidden');

  document.getElementById('guardiaDetalleTitulo').textContent = guardia.nombre;
  const descPartes = [
    guardia.en_recreos ? 'En tramos de recreo' : 'En tramos lectivos',
    guardia.lectiva ? 'Computa como lectiva' : 'Complementaria / no lectiva'
  ];
  document.getElementById('guardiaDetalleSubtitulo').textContent = descPartes.join(' · ');

  document.getElementById('guardiaDetallePillProfes').textContent = `${guardia.num_profesores} profesores`;
  document.getElementById('guardiaDetallePillAsignadas').textContent = `${guardia.guardias_asignadas} asignadas`;
  document.getElementById('guardiaDetallePillHuecos').textContent = `${guardia.huecos_cubrir} huecos`;

  // Rellenar desplegable de profesores disponibles (no asignados aún a esta guardia)
  const selectEl = document.getElementById('selectNuevoIntegranteGuardia');
  if (selectEl) {
    const yaAsignados = new Set((guardia.integrantes || []).map(i => i.profesor));
    const disponibles = (state.docentesTrabajo || [])
      .filter(d => !yaAsignados.has(d.codigo))
      .sort((a, b) => {
        const abA = (a.abreviatura || a.codigo || '').toLowerCase();
        const abB = (b.abreviatura || b.codigo || '').toLowerCase();
        return abA.localeCompare(abB, 'es');
      });

    selectEl.innerHTML = `<option value="">Selecciona un profesor (${disponibles.length} disponibles)...</option>` +
      disponibles.map(d => {
        const ab = d.abreviatura || d.codigo;
        const nc = d.nombre_completo && d.nombre_completo !== ab ? ` — ${d.nombre_completo}` : '';
        return `<option value="${escapeHtml(d.codigo)}">${escapeHtml(ab)}${escapeHtml(nc)}</option>`;
      }).join('');
  }

  // Renderizar tabla de integrantes
  const tbody = document.getElementById('tbodyIntegrantesGuardia');
  if (!tbody) return;

  const q = state.filtroIntegrantesGuardiaTexto;
  const integrantes = (guardia.integrantes || []).filter(i => {
    if (!q) return true;
    return (i.abreviatura || '').toLowerCase().includes(q)
      || (i.nombre_completo || '').toLowerCase().includes(q)
      || (i.profesor || '').toLowerCase().includes(q);
  });

  const { col: intCol, asc: intAsc } = state.sortIntegrantesGuardia || { col: 'abreviatura', asc: true };
  integrantes.sort((a, b) => {
    if (intCol === 'numeroDeGuardias') {
      const diff = (Number(a.numeroDeGuardias) || 1) - (Number(b.numeroDeGuardias) || 1);
      return intAsc ? diff : -diff;
    }
    const valA = (a[intCol] || a.profesor || '').toString().toLowerCase();
    const valB = (b[intCol] || b.profesor || '').toString().toLowerCase();
    return intAsc ? valA.localeCompare(valB, 'es') : valB.localeCompare(valA, 'es');
  });

  if (integrantes.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" class="py-8 text-center text-slate-400">No hay profesores asignados a este servicio de guardia.</td></tr>`;
    return;
  }

  tbody.innerHTML = integrantes.map(i => {
    const safeProf = escapeHtml(i.profesor);
    const safeGuardia = escapeHtml(guardia.codigo);
    const syncId = `sync-guard-${btoa(unescape(encodeURIComponent(guardia.codigo + '::' + i.profesor))).replace(/[^a-zA-Z0-9]/g, '')}`;
    return `
      <tr class="hover:bg-slate-50">
        <td class="py-2 px-3 font-mono font-bold text-slate-800">${escapeHtml(i.abreviatura || i.profesor)}</td>
        <td class="py-2 px-3">
          <div class="font-medium text-slate-800">${escapeHtml(i.nombre_completo || i.profesor)}</div>
          ${i.departamento ? `<div class="text-[10px] text-slate-400">${escapeHtml(i.departamento)}</div>` : ''}
        </td>
        <td class="py-2 px-2 text-center">
          <input
            type="number"
            min="1"
            max="30"
            value="${Number(i.numeroDeGuardias) || 1}"
            onchange="actualizarSesionesIntegranteGuardia('${safeGuardia}', '${safeProf}', this.value, '${syncId}')"
            class="w-16 px-2 py-1 text-xs text-center font-bold bg-white border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-teal-500"
          >
        </td>
        <td class="py-2 px-2 text-center">
          <button
            type="button"
            onclick="eliminarIntegranteGuardiaUI('${safeGuardia}', '${safeProf}', '${escapeHtml(i.abreviatura || i.profesor)}')"
            class="p-1.5 text-rose-500 hover:text-rose-700 hover:bg-rose-50 rounded-md transition-colors"
            title="Quitar profesor de esta guardia"
          >
            <i class="fa-solid fa-trash-can text-xs"></i>
          </button>
        </td>
        <td id="${syncId}" class="py-2 px-2 text-center">
          <i class="fa-solid fa-check text-emerald-500 text-xs" title="Guardado"></i>
        </td>
      </tr>
    `;
  }).join('');
}

async function agregarIntegranteGuardiaUI() {
  const codigoGuardia = state.guardiaActivaCodigo;
  if (!codigoGuardia) return;

  const selectEl = document.getElementById('selectNuevoIntegranteGuardia');
  const sesionesEl = document.getElementById('inputNuevoIntegranteSesiones');
  const profesor = (selectEl?.value || '').trim();
  const numeroDeGuardias = parseInt(sesionesEl?.value || '1', 10);

  if (!profesor) {
    alert('Selecciona un profesor para añadirlo a la guardia.');
    return;
  }
  if (isNaN(numeroDeGuardias) || numeroDeGuardias < 1) {
    alert('El número de sesiones de guardia debe ser al menos 1.');
    return;
  }

  try {
    const res = await fetch(`/api/preparacion/guardias/${encodeURIComponent(codigoGuardia)}/integrantes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ profesor, numeroDeGuardias })
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || 'Error al añadir profesor a la guardia');
    }
    if (sesionesEl) sesionesEl.value = '1';
    await cargarGuardiasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}


// ============================================================================
// MÓDULO DE REUNIONES (EDICIÓN INTERNA)
// ============================================================================

function actualizarIconosSortReunionesTrabajo() {
  const { col, asc } = state.sortReunionesTrabajo;
  const cols = ['nombre', 'ocupacion_nombre', 'numero_reuniones', 'num_profesores'];
  cols.forEach(c => {
    const icon = document.getElementById(`sort-icon-reuntrab-${c}`);
    if (!icon) return;
    if (c === col) {
      icon.className = asc
        ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs'
        : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
}

function ordenarReunionesTrabajo(col) {
  if (state.sortReunionesTrabajo.col === col) {
    state.sortReunionesTrabajo.asc = !state.sortReunionesTrabajo.asc;
  } else {
    state.sortReunionesTrabajo.col = col;
    state.sortReunionesTrabajo.asc = true;
  }
  actualizarIconosSortReunionesTrabajo();
  renderReunionesTrabajo();
}

async function cargarReunionesTrabajo() {
  try {
    const res = await fetch('/api/preparacion/reuniones');
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.reunionesTrabajo = Array.isArray(data) ? data : [];

    const total = state.reunionesTrabajo.length;
    const badgeTotal = document.getElementById('badgeReunionesTrabajoTotal');
    if (badgeTotal) badgeTotal.textContent = total;
    const badgeNav = document.getElementById('badgeConteoReunionesTrabajo');
    if (badgeNav) badgeNav.textContent = total;

    if (state.reunionActivaCodigo && !state.reunionesTrabajo.some(r => r.codigo === state.reunionActivaCodigo)) {
      state.reunionActivaCodigo = null;
    }
    if (!state.reunionActivaCodigo && state.reunionesTrabajo.length > 0) {
      state.reunionActivaCodigo = state.reunionesTrabajo[0].codigo;
    }

    renderReunionesTrabajo();
    renderDetalleReunion();
    if (state.reunionActivaCodigo) {
      await cargarPlantillaReunionParaVisor(state.reunionActivaCodigo);
    }
  } catch (err) {
    console.error('Error al cargar reuniones:', err);
    const tbody = document.getElementById('tbodyReunionesTrabajo');
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="5" class="py-8 text-center text-rose-500">Error al cargar las reuniones.</td></tr>`;
    }
  }
}

function renderReunionesTrabajo() {
  const tbody = document.getElementById('tbodyReunionesTrabajo');
  if (!tbody) return;

  const q = state.filtroReunionesTrabajoTexto;
  const filtradas = state.reunionesTrabajo.filter(r => {
    if (!q) return true;
    return (r.nombre || '').toLowerCase().includes(q)
      || (r.ocupacion_nombre || '').toLowerCase().includes(q)
      || (r.tipo_tarea || '').toLowerCase().includes(q);
  });

  const { col, asc } = state.sortReunionesTrabajo;
  filtradas.sort((a, b) => {
    let valA = a[col];
    let valB = b[col];
    if (typeof valA === 'number' || typeof valB === 'number') {
      const diff = (Number(valA) || 0) - (Number(valB) || 0);
      return asc ? diff : -diff;
    }
    valA = (valA || '').toString().toLowerCase();
    valB = (valB || '').toString().toLowerCase();
    return asc ? valA.localeCompare(valB, 'es') : valB.localeCompare(valA, 'es');
  });

  if (filtradas.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" class="py-8 text-center text-slate-400">No hay reuniones que coincidan con el filtro.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtradas.map(r => {
    const activo = r.codigo === state.reunionActivaCodigo;
    const etiquetas = [];
    if (r.lectiva) etiquetas.push(`<span class="text-[10px] px-1.5 py-0.5 rounded bg-indigo-100 text-indigo-800 font-semibold">Lectiva</span>`);
    if (r.doble_duracion) etiquetas.push(`<span class="text-[10px] px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 font-semibold">Doble</span>`);

    return `
      <tr onclick="seleccionarReunion('${escapeHtml(r.codigo)}')" class="cursor-pointer transition-colors ${activo ? 'bg-teal-50/90 ring-1 ring-inset ring-teal-300' : 'hover:bg-slate-50'}">
        <td class="py-2.5 px-3">
          <div class="flex items-center flex-wrap gap-1.5">
            <span class="font-bold text-slate-800">${escapeHtml(r.nombre)}</span>
            ${etiquetas.join('')}
          </div>
        </td>
        <td class="py-2.5 px-2 text-slate-600">${escapeHtml(r.ocupacion_nombre || r.tipo_tarea || '—')}</td>
        <td class="py-2.5 px-2 text-center font-semibold text-teal-700">${Number(r.numero_reuniones) || 1}</td>
        <td class="py-2.5 px-2 text-center font-bold text-slate-800">${r.num_profesores}</td>
        <td class="py-2.5 px-2 text-center" onclick="event.stopPropagation()">
          <button
            type="button"
            onclick="eliminarReunionUI('${escapeHtml(r.codigo)}')"
            class="p-1 text-rose-500 hover:text-rose-700 hover:bg-rose-50 rounded transition-colors"
            title="Eliminar reunión"
          >
            <i class="fa-solid fa-trash-can text-xs"></i>
          </button>
        </td>
      </tr>
    `;
  }).join('');
}

function ordenarIntegrantesReunion(col) {
  if (state.sortIntegrantesReunion.col === col) {
    state.sortIntegrantesReunion.asc = !state.sortIntegrantesReunion.asc;
  } else {
    state.sortIntegrantesReunion.col = col;
    state.sortIntegrantesReunion.asc = true;
  }
  const cols = ['abreviatura', 'nombre_completo'];
  cols.forEach(c => {
    const icon = document.getElementById(`sort-icon-reunint-${c}`);
    if (!icon) return;
    if (c === state.sortIntegrantesReunion.col) {
      icon.className = state.sortIntegrantesReunion.asc
        ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs'
        : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
  renderDetalleReunion();
}

function seleccionarReunion(codigo) {
  state.reunionActivaCodigo = codigo;
  state.filtroIntegrantesReunionTexto = '';
  const filtroEl = document.getElementById('filtroIntegrantesReunion');
  if (filtroEl) filtroEl.value = '';
  renderReunionesTrabajo();
  renderDetalleReunion();
  cargarPlantillaReunionParaVisor(codigo);
}

async function cargarPlantillaReunionParaVisor(codigo) {
  if (!codigo) return;
  try {
    const res = await fetch(`/api/preparacion/reuniones/plantilla/${encodeURIComponent(codigo)}`);
    if (!res.ok) throw new Error(`HTTP ${res.status} al cargar plantilla`);
    state.plantillaReunionActiva = await res.json();
    renderPlantillaReunionPeñalara();
  } catch (err) {
    console.error(err);
    const container = document.getElementById('penalaraGridReunionContainer');
    if (container) {
      container.innerHTML = `<div class="col-span-full p-3 text-[11px] text-rose-600 text-center bg-rose-50">${err.message}</div>`;
    }
  }
}

function renderPlantillaReunionPeñalara() {
  const p = state.plantillaReunionActiva;
  if (!p) return;

  const elTitulo = document.getElementById('panelReunionTitulo');
  if (elTitulo) elTitulo.textContent = p.reunion_nombre || p.reunion_codigo;
  const elSub = document.getElementById('panelReunionSubtitulo');
  if (elSub) elSub.textContent = `${p.ocupacion_nombre} • ${p.num_profesores} profes (${p.numero_reuniones} ses.)`;

  const container = document.getElementById('penalaraGridReunionContainer');
  if (!container) return;

  container.innerHTML = construirHtmlRejillaPenalara(p, ICONOS_REUNION, true);

  container.querySelector('#headerAllCells')?.addEventListener('click', async () => {
    await cambiarBloqueReunion('todo');
  });

  container.querySelectorAll('.penalara-header[data-col-dia]').forEach(el => {
    el.addEventListener('click', async () => {
      const dia = parseInt(el.getAttribute('data-col-dia'), 10);
      await cambiarBloqueReunion('columna', dia);
    });
  });

  container.querySelectorAll('.penalara-cell-idx[data-row-num]').forEach(el => {
    el.addEventListener('click', async () => {
      const sesNum = parseInt(el.getAttribute('data-row-num'), 10);
      await cambiarBloqueReunion('fila', sesNum);
    });
  });

  container.querySelectorAll('.penalara-cell').forEach(cell => {
    cell.addEventListener('click', async () => {
      const dia = parseInt(cell.getAttribute('data-dia'), 10);
      const tramoIdx = parseInt(cell.getAttribute('data-tramo'), 10);
      await alternarCeldaPlantillaReunion(dia, tramoIdx, cell);
    });
  });
}

async function cambiarBloqueReunion(tipo, valor = null) {
  if (!state.reunionActivaCodigo) return;
  try {
    const res = await fetch(`/api/preparacion/reuniones/plantilla/${encodeURIComponent(state.reunionActivaCodigo)}/bloque`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tipo, valor })
    });
    if (!res.ok) throw new Error('Error al cambiar en lote');
    await cargarPlantillaReunionParaVisor(state.reunionActivaCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function alternarCeldaPlantillaReunion(dia, tramoIdx, cellElem) {
  if (!state.reunionActivaCodigo) return;
  try {
    const res = await fetch(`/api/preparacion/reuniones/plantilla/${encodeURIComponent(state.reunionActivaCodigo)}/alternar`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dia, tramo_idx: tramoIdx })
    });
    if (!res.ok) throw new Error('Error al actualizar disponibilidad');
    const data = await res.json();
    const nuevoEstado = data.nuevo_estado;

    cellElem.setAttribute('data-estado', nuevoEstado);
    cellElem.innerHTML = ICONOS_REUNION[nuevoEstado] || ICONOS_REUNION.disponible;

    if (state.plantillaReunionActiva) {
      const fila = state.plantillaReunionActiva.filas.find(f => f.tramo_idx === tramoIdx);
      if (fila) fila.dias[String(dia)] = nuevoEstado;
    }
  } catch (err) {
    console.error(err);
  }
}

async function aplicarPatronReunion(patron) {
  if (!state.reunionActivaCodigo) {
    alert('Selecciona una reunión primero.');
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/reuniones/plantilla/${encodeURIComponent(state.reunionActivaCodigo)}/patron`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ patron })
    });
    if (!res.ok) throw new Error('Error al aplicar patrón');
    await cargarPlantillaReunionParaVisor(state.reunionActivaCodigo);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

function renderDetalleReunion() {
  const emptyEl = document.getElementById('reunionDetalleVacio');
  const contentEl = document.getElementById('reunionDetalleContenido');
  if (!emptyEl || !contentEl) return;

  const reunion = state.reunionesTrabajo.find(r => r.codigo === state.reunionActivaCodigo);
  if (!reunion) {
    emptyEl.classList.remove('hidden');
    contentEl.classList.add('hidden');
    return;
  }

  emptyEl.classList.add('hidden');
  contentEl.classList.remove('hidden');

  document.getElementById('reunionDetalleTitulo').textContent = reunion.nombre;
  const subParts = [];
  if (reunion.tramos_fijados > 0) subParts.push(`${reunion.tramos_fijados} tramo(s) fijado(s)`);
  if (reunion.tramos_prohibidos > 0) subParts.push(`${reunion.tramos_prohibidos} prohibido(s)`);
  if (subParts.length === 0) subParts.push('Sin restricciones horarias en plantilla');
  document.getElementById('reunionDetalleSubtitulo').textContent = subParts.join(' · ');

  document.getElementById('reunionDetallePillProfes').textContent = `${reunion.num_profesores} profesores`;
  document.getElementById('reunionDetallePillSesiones').textContent = `${reunion.numero_reuniones} sesión/sem`;

  const numSesEl = document.getElementById('inputReunionNumSesiones');
  if (numSesEl) numSesEl.value = reunion.numero_reuniones || 1;
  const lectEl = document.getElementById('chkReunionLectiva');
  if (lectEl) lectEl.checked = !!reunion.lectiva;
  const dobleEl = document.getElementById('chkReunionDobleDuracion');
  if (dobleEl) dobleEl.checked = !!reunion.doble_duracion;

  // Rellenar selector de ocupaciones
  const selTipoEl = document.getElementById('selectReunionTipoTarea');
  if (selTipoEl) {
    const ocupaciones = state.ocupacionesTrabajo || [];
    const actualTipo = reunion.tipo_tarea || '';
    const opciones = [`<option value="">(Sin ocupación)</option>`];
    const vistos = new Set(['']);
    ocupaciones.forEach(o => {
      const val = o.codigo || '';
      if (!val || vistos.has(val)) return;
      vistos.add(val);
      const label = o.nombre_completo || o.nombre || val;
      opciones.push(`<option value="${escapeHtml(val)}">${escapeHtml(label)} (${escapeHtml(val)})</option>`);
    });
    if (actualTipo && !vistos.has(actualTipo)) {
      opciones.push(`<option value="${escapeHtml(actualTipo)}">${escapeHtml(reunion.ocupacion_nombre || actualTipo)}</option>`);
    }
    selTipoEl.innerHTML = opciones.join('');
    selTipoEl.value = actualTipo;
  }

  // Rellenar selector de profesores disponibles
  const selProfEl = document.getElementById('selectNuevoIntegranteReunion');
  if (selProfEl) {
    const yaAsignados = new Set((reunion.integrantes || []).map(i => i.profesor));
    const disponibles = (state.docentesTrabajo || [])
      .filter(d => !yaAsignados.has(d.codigo))
      .sort((a, b) => (a.abreviatura || a.codigo || '').toLowerCase().localeCompare((b.abreviatura || b.codigo || '').toLowerCase(), 'es'));

    selProfEl.innerHTML = `<option value="">Selecciona un profesor (${disponibles.length} disponibles)...</option>` +
      disponibles.map(d => {
        const ab = d.abreviatura || d.codigo;
        const nc = d.nombre_completo && d.nombre_completo !== ab ? ` — ${d.nombre_completo}` : '';
        return `<option value="${escapeHtml(d.codigo)}">${escapeHtml(ab)}${escapeHtml(nc)}</option>`;
      }).join('');
  }

  // Renderizar asistentes
  const tbody = document.getElementById('tbodyIntegrantesReunion');
  if (!tbody) return;

  const q = state.filtroIntegrantesReunionTexto;
  const integrantes = (reunion.integrantes || []).filter(i => {
    if (!q) return true;
    return (i.abreviatura || '').toLowerCase().includes(q)
      || (i.nombre_completo || '').toLowerCase().includes(q)
      || (i.profesor || '').toLowerCase().includes(q);
  });

  const { col: intCol, asc: intAsc } = state.sortIntegrantesReunion || { col: 'abreviatura', asc: true };
  integrantes.sort((a, b) => {
    const valA = (a[intCol] || a.profesor || '').toString().toLowerCase();
    const valB = (b[intCol] || b.profesor || '').toString().toLowerCase();
    return intAsc ? valA.localeCompare(valB, 'es') : valB.localeCompare(valA, 'es');
  });

  if (integrantes.length === 0) {
    tbody.innerHTML = `<tr><td colspan="3" class="py-8 text-center text-slate-400">No hay profesores convocados a esta reunión.</td></tr>`;
    return;
  }

  tbody.innerHTML = integrantes.map(i => `
    <tr class="hover:bg-slate-50">
      <td class="py-2 px-3 font-mono font-bold text-slate-800">${escapeHtml(i.abreviatura || i.profesor)}</td>
      <td class="py-2 px-3">
        <div class="font-medium text-slate-800">${escapeHtml(i.nombre_completo || i.profesor)}</div>
        ${i.departamento ? `<div class="text-[10px] text-slate-400">${escapeHtml(i.departamento)}</div>` : ''}
      </td>
      <td class="py-2 px-2 text-center">
        <button
          type="button"
          onclick="eliminarIntegranteReunionUI('${escapeHtml(reunion.codigo)}', '${escapeHtml(i.profesor)}', '${escapeHtml(i.abreviatura || i.profesor)}')"
          class="p-1.5 text-rose-500 hover:text-rose-700 hover:bg-rose-50 rounded-md transition-colors"
          title="Quitar profesor de esta reunión"
        >
          <i class="fa-solid fa-trash-can text-xs"></i>
        </button>
      </td>
    </tr>
  `).join('');
}

async function crearNuevaReunionUI() {
  const inputEl = document.getElementById('inputNuevaReunionNombre');
  const nombre = (inputEl?.value || '').trim();
  if (!nombre) {
    alert('Escribe un nombre para la nueva reunión.');
    return;
  }
  try {
    const res = await fetch('/api/preparacion/reuniones', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nombre })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al crear la reunión');
    if (inputEl) inputEl.value = '';
    state.reunionActivaCodigo = data.reunion?.codigo || nombre;
    await cargarReunionesTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function guardarPropiedadesReunionUI() {
  const codigo = state.reunionActivaCodigo;
  if (!codigo) return;
  const numero_reuniones = parseInt(document.getElementById('inputReunionNumSesiones')?.value || '1', 10);
  const tipo_tarea = document.getElementById('selectReunionTipoTarea')?.value || '';
  const lectiva = !!document.getElementById('chkReunionLectiva')?.checked;
  const doble_duracion = !!document.getElementById('chkReunionDobleDuracion')?.checked;

  try {
    const res = await fetch(`/api/preparacion/reuniones/${encodeURIComponent(codigo)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        numero_reuniones: isNaN(numero_reuniones) || numero_reuniones < 1 ? 1 : numero_reuniones,
        tipo_tarea,
        lectiva,
        doble_duracion
      })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al actualizar la reunión');
    await cargarReunionesTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function eliminarReunionUI(codigo) {
  if (!confirm(`¿Seguro que deseas eliminar la reunión "${codigo}"?`)) return;
  try {
    const res = await fetch(`/api/preparacion/reuniones/${encodeURIComponent(codigo)}`, {
      method: 'DELETE'
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al eliminar la reunión');
    if (state.reunionActivaCodigo === codigo) state.reunionActivaCodigo = null;
    await cargarReunionesTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function agregarIntegranteReunionUI() {
  const codigo = state.reunionActivaCodigo;
  if (!codigo) return;
  const selEl = document.getElementById('selectNuevoIntegranteReunion');
  const profesor = (selEl?.value || '').trim();
  if (!profesor) {
    alert('Selecciona un profesor para añadirlo a la reunión.');
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/reuniones/${encodeURIComponent(codigo)}/integrantes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ profesor })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al añadir profesor');
    await cargarReunionesTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function eliminarIntegranteReunionUI(codigo, profesor, etiqueta) {
  if (!confirm(`¿Quitar a "${etiqueta}" de la reunión "${codigo}"?`)) return;
  try {
    const res = await fetch(`/api/preparacion/reuniones/${encodeURIComponent(codigo)}/integrantes/${encodeURIComponent(profesor)}`, {
      method: 'DELETE'
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al quitar profesor');
    await cargarReunionesTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function actualizarSesionesIntegranteGuardia(codigoGuardia, profesor, valor, syncId) {
  const numeroDeGuardias = parseInt(valor, 10);
  const syncEl = document.getElementById(syncId);
  if (isNaN(numeroDeGuardias) || numeroDeGuardias < 1) {
    alert('El número de sesiones de guardia debe ser al menos 1.');
    await cargarGuardiasTrabajo();
    return;
  }
  if (syncEl) {
    syncEl.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-amber-500 text-xs"></i>`;
  }
  try {
    const res = await fetch(`/api/preparacion/guardias/${encodeURIComponent(codigoGuardia)}/integrantes/${encodeURIComponent(profesor)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ numeroDeGuardias })
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || 'Error al actualizar sesiones');
    }
    await cargarGuardiasTrabajo();
  } catch (err) {
    if (syncEl) {
      syncEl.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-rose-500 text-xs" title="Error"></i>`;
    }
    alert(`Error: ${err.message}`);
    await cargarGuardiasTrabajo();
  }
}

async function eliminarIntegranteGuardiaUI(codigoGuardia, profesor, etiqueta) {
  if (!confirm(`¿Quitar a "${etiqueta}" del servicio de guardia "${codigoGuardia}"?`)) {
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/guardias/${encodeURIComponent(codigoGuardia)}/integrantes/${encodeURIComponent(profesor)}`, {
      method: 'DELETE'
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || 'Error al quitar profesor de la guardia');
    }
    await cargarGuardiasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}


// ============================================================================
// MÓDULO DE CONJUNTOS DE AULAS (EDICIÓN INTERNA)
// ============================================================================

async function cargarConjuntosAulasTrabajo() {
  try {
    const res = await fetch('/api/preparacion/conjuntos-aulas');
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.conjuntosAulasTrabajo = Array.isArray(data) ? data : [];

    const total = state.conjuntosAulasTrabajo.length;
    const badgeTotal = document.getElementById('badgeConjuntosAulasTrabajoTotal');
    if (badgeTotal) badgeTotal.textContent = total;
    const badgeNav = document.getElementById('badgeConteoConjuntosAulasTrabajo');
    if (badgeNav) badgeNav.textContent = total;

    if (state.conjuntoAulasActivoCodigo && !state.conjuntosAulasTrabajo.some(c => c.codigo === state.conjuntoAulasActivoCodigo)) {
      state.conjuntoAulasActivoCodigo = null;
    }
    if (!state.conjuntoAulasActivoCodigo && state.conjuntosAulasTrabajo.length > 0) {
      const otro = state.conjuntosAulasTrabajo.find(c => !c.es_general);
      state.conjuntoAulasActivoCodigo = otro ? otro.codigo : state.conjuntosAulasTrabajo[0].codigo;
    }

    renderConjuntosAulasTrabajo();
    renderDetalleConjuntoAulas();
    renderAulasTrabajo();
  } catch (err) {
    console.error('Error al cargar conjuntos de aulas:', err);
    const tbody = document.getElementById('tbodyConjuntosAulasTrabajo');
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="3" class="py-8 text-center text-rose-500">Error al cargar los conjuntos de aulas.</td></tr>`;
    }
  }
}

function ordenarConjuntosAulasTrabajo(col) {
  if (state.sortConjuntosAulasTrabajo.col === col) {
    state.sortConjuntosAulasTrabajo.asc = !state.sortConjuntosAulasTrabajo.asc;
  } else {
    state.sortConjuntosAulasTrabajo.col = col;
    state.sortConjuntosAulasTrabajo.asc = true;
  }
  ['nombre', 'num_aulas'].forEach(c => {
    const icon = document.getElementById(`sort-icon-conj-${c}`);
    if (!icon) return;
    if (c === state.sortConjuntosAulasTrabajo.col) {
      icon.className = state.sortConjuntosAulasTrabajo.asc
        ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs'
        : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
  renderConjuntosAulasTrabajo();
}
window.ordenarConjuntosAulasTrabajo = ordenarConjuntosAulasTrabajo;

function ordenarAulasEnConjunto(col) {
  if (state.sortAulasEnConjunto.col === col) {
    state.sortAulasEnConjunto.asc = !state.sortAulasEnConjunto.asc;
  } else {
    state.sortAulasEnConjunto.col = col;
    state.sortAulasEnConjunto.asc = true;
  }
  ['codigo', 'nombre', 'capacidad'].forEach(c => {
    const icon = document.getElementById(`sort-icon-conjaula-${c}`);
    if (!icon) return;
    if (c === state.sortAulasEnConjunto.col) {
      icon.className = state.sortAulasEnConjunto.asc
        ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs'
        : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
  renderDetalleConjuntoAulas();
}
window.ordenarAulasEnConjunto = ordenarAulasEnConjunto;

function renderConjuntosAulasTrabajo() {
  const tbody = document.getElementById('tbodyConjuntosAulasTrabajo');
  if (!tbody) return;

  const q = state.filtroConjuntosAulasTrabajoTexto;
  const filtrados = state.conjuntosAulasTrabajo.filter(c => {
    if (!q) return true;
    return (c.nombre || '').toLowerCase().includes(q) || (c.codigo || '').toLowerCase().includes(q);
  });

  const { col: conjCol, asc: conjAsc } = state.sortConjuntosAulasTrabajo || { col: 'nombre', asc: true };
  filtrados.sort((a, b) => {
    if (conjCol === 'num_aulas') {
      const diff = (Number(a.num_aulas) || 0) - (Number(b.num_aulas) || 0);
      return conjAsc ? diff : -diff;
    }
    const valA = (a.nombre || a.codigo || '').toString().toLowerCase();
    const valB = (b.nombre || b.codigo || '').toString().toLowerCase();
    return conjAsc ? valA.localeCompare(valB, 'es') : valB.localeCompare(valA, 'es');
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="3" class="py-8 text-center text-slate-400">No hay conjuntos que coincidan con el filtro.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(c => {
    const activo = c.codigo === state.conjuntoAulasActivoCodigo;
    const tagBadge = c.es_general
      ? `<span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-200 text-slate-700 font-semibold">General</span>`
      : `<span class="text-[10px] px-1.5 py-0.5 rounded bg-teal-100 text-teal-800 font-semibold">Personalizado</span>`;
    const btnElim = c.es_general
      ? `<span class="text-slate-300" title="Conjunto del sistema">—</span>`
      : `<button type="button" onclick="eliminarConjuntoAulasUI('${escapeHtml(c.codigo)}')" class="p-1 text-rose-500 hover:text-rose-700 hover:bg-rose-50 rounded transition-colors" title="Eliminar conjunto"><i class="fa-solid fa-trash-can text-xs"></i></button>`;

    return `
      <tr onclick="seleccionarConjuntoAulas('${escapeHtml(c.codigo)}')" class="cursor-pointer transition-colors ${activo ? 'bg-teal-50/90 ring-1 ring-inset ring-teal-300' : 'hover:bg-slate-50'}">
        <td class="py-2.5 px-3">
          <div class="flex items-center flex-wrap gap-1.5">
            <span class="font-bold text-slate-800">${escapeHtml(c.nombre)}</span>
            ${tagBadge}
          </div>
        </td>
        <td class="py-2.5 px-2 text-center font-bold text-teal-700">${c.num_aulas}</td>
        <td class="py-2.5 px-2 text-center" onclick="event.stopPropagation()">${btnElim}</td>
      </tr>
    `;
  }).join('');
}

function seleccionarConjuntoAulas(codigo) {
  state.conjuntoAulasActivoCodigo = codigo;
  state.filtroAulasEnConjuntoTexto = '';
  const filtroEl = document.getElementById('filtroAulasEnConjunto');
  if (filtroEl) filtroEl.value = '';
  renderConjuntosAulasTrabajo();
  renderDetalleConjuntoAulas();
}

function renderDetalleConjuntoAulas() {
  const emptyEl = document.getElementById('conjuntoAulasDetalleVacio');
  const contentEl = document.getElementById('conjuntoAulasDetalleContenido');
  if (!emptyEl || !contentEl) return;

  const conjunto = state.conjuntosAulasTrabajo.find(c => c.codigo === state.conjuntoAulasActivoCodigo);
  if (!conjunto) {
    emptyEl.classList.remove('hidden');
    contentEl.classList.add('hidden');
    return;
  }

  emptyEl.classList.add('hidden');
  contentEl.classList.remove('hidden');

  const inputNom = document.getElementById('inputConjuntoAulasNombreEditar');
  if (inputNom) {
    inputNom.value = conjunto.nombre;
    inputNom.disabled = !!conjunto.es_general;
  }

  const badgeTipo = document.getElementById('conjuntoAulasBadgeTipo');
  if (badgeTipo) {
    if (conjunto.es_general) {
      badgeTipo.className = 'text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-200 text-slate-700';
      badgeTipo.textContent = 'General (Sistema)';
    } else {
      badgeTipo.className = 'text-[10px] font-bold px-2 py-0.5 rounded-full bg-teal-100 text-teal-800';
      badgeTipo.textContent = 'Conjunto Personalizado';
    }
  }

  document.getElementById('conjuntoAulasPillTotal').textContent = `${conjunto.num_aulas} aulas`;

  // Rellenar selector de aulas disponibles
  const selEl = document.getElementById('selectNuevaAulaConjunto');
  if (selEl) {
    const yaIncluidas = new Set(conjunto.aulas || []);
    const disponibles = (state.aulasTrabajo || [])
      .filter(a => !yaIncluidas.has(a.codigo))
      .sort((a, b) => (a.codigo || '').toLowerCase().localeCompare((b.codigo || '').toLowerCase(), 'es'));

    selEl.innerHTML = `<option value="">Selecciona un aula (${disponibles.length} disponibles)...</option>` +
      disponibles.map(a => {
        const nom = a.nombre && a.nombre !== a.codigo ? ` — ${a.nombre}` : '';
        return `<option value="${escapeHtml(a.codigo)}">${escapeHtml(a.codigo)}${escapeHtml(nom)}</option>`;
      }).join('');
  }

  // Renderizar aulas incluidas
  const tbody = document.getElementById('tbodyAulasEnConjunto');
  if (!tbody) return;

  const q = state.filtroAulasEnConjuntoTexto;
  const aulas = (conjunto.aulas_detalle || []).filter(a => {
    if (!q) return true;
    return (a.codigo || '').toLowerCase().includes(q)
      || (a.nombre || '').toLowerCase().includes(q)
      || (a.abreviatura || '').toLowerCase().includes(q);
  });

  const { col: caCol, asc: caAsc } = state.sortAulasEnConjunto || { col: 'codigo', asc: true };
  aulas.sort((a, b) => {
    if (caCol === 'capacidad') {
      const diff = (Number(a.capacidad) || 0) - (Number(b.capacidad) || 0);
      if (diff !== 0) return caAsc ? diff : -diff;
    }
    const valA = (a[caCol] || a.codigo || '').toString().toLowerCase();
    const valB = (b[caCol] || b.codigo || '').toString().toLowerCase();
    return caAsc ? valA.localeCompare(valB, 'es') : valB.localeCompare(valA, 'es');
  });

  if (aulas.length === 0) {
    tbody.innerHTML = `<tr><td colspan="4" class="py-8 text-center text-slate-400">No hay aulas en este conjunto.</td></tr>`;
    return;
  }

  tbody.innerHTML = aulas.map(a => `
    <tr class="hover:bg-slate-50">
      <td class="py-2 px-3 font-mono font-bold text-slate-800">${escapeHtml(a.codigo)}</td>
      <td class="py-2 px-3 font-medium text-slate-700">${escapeHtml(a.nombre || a.codigo)}</td>
      <td class="py-2 px-2 text-center text-slate-600">${a.capacidad || '—'}</td>
      <td class="py-2 px-2 text-center">
        <button
          type="button"
          onclick="eliminarAulaConjuntoUI('${escapeHtml(conjunto.codigo)}', '${escapeHtml(a.codigo)}')"
          class="p-1.5 text-rose-500 hover:text-rose-700 hover:bg-rose-50 rounded-md transition-colors"
          title="Quitar aula del conjunto"
        >
          <i class="fa-solid fa-trash-can text-xs"></i>
        </button>
      </td>
    </tr>
  `).join('');
}

async function crearNuevoConjuntoAulasUI() {
  const inputEl = document.getElementById('inputNuevoConjuntoAulasNombre');
  const nombre = (inputEl?.value || '').trim();
  if (!nombre) {
    alert('Escribe un nombre para el nuevo conjunto de aulas.');
    return;
  }
  try {
    const res = await fetch('/api/preparacion/conjuntos-aulas', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nombre })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al crear el conjunto de aulas');
    if (inputEl) inputEl.value = '';
    state.conjuntoAulasActivoCodigo = data.conjunto?.codigo || nombre;
    await cargarConjuntosAulasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function renombrarConjuntoAulasUI(nuevoNombre) {
  const codigo = state.conjuntoAulasActivoCodigo;
  if (!codigo) return;
  const nom = (nuevoNombre || '').trim();
  if (!nom || nom === codigo) return;
  try {
    const res = await fetch(`/api/preparacion/conjuntos-aulas/${encodeURIComponent(codigo)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nombre: nom })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al renombrar el conjunto');
    state.conjuntoAulasActivoCodigo = data.conjunto?.codigo || nom;
    await cargarConjuntosAulasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
    await cargarConjuntosAulasTrabajo();
  }
}

async function eliminarConjuntoAulasUI(codigo) {
  if (!confirm(`¿Seguro que deseas eliminar el conjunto de aulas "${codigo}"?`)) return;
  try {
    const res = await fetch(`/api/preparacion/conjuntos-aulas/${encodeURIComponent(codigo)}`, {
      method: 'DELETE'
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al eliminar el conjunto');
    if (state.conjuntoAulasActivoCodigo === codigo) state.conjuntoAulasActivoCodigo = null;
    await cargarConjuntosAulasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function agregarAulaConjuntoUI() {
  const codigo = state.conjuntoAulasActivoCodigo;
  if (!codigo) return;
  const selEl = document.getElementById('selectNuevaAulaConjunto');
  const aula = (selEl?.value || '').trim();
  if (!aula) {
    alert('Selecciona un aula para añadirla al conjunto.');
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/conjuntos-aulas/${encodeURIComponent(codigo)}/aulas`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ aula })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al añadir aula');
    await cargarConjuntosAulasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function eliminarAulaConjuntoUI(codigo, aula) {
  if (!confirm(`¿Quitar el aula "${aula}" del conjunto "${codigo}"?`)) return;
  try {
    const res = await fetch(`/api/preparacion/conjuntos-aulas/${encodeURIComponent(codigo)}/aulas/${encodeURIComponent(aula)}`, {
      method: 'DELETE'
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al quitar aula');
    await cargarConjuntosAulasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}


// ============================================================================
// MÓDULO DE ACTIVIDADES COMPLEMENTARIAS (OCUPACIONES x PROFESORES)
// ============================================================================

async function cargarComplementariasTrabajo() {
  try {
    const res = await fetch('/api/preparacion/complementarias');
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.complementariasData = {
      total: data.total || 0,
      items: Array.isArray(data.items) ? data.items : [],
      por_ocupacion: Array.isArray(data.por_ocupacion) ? data.por_ocupacion : [],
      por_profesor: Array.isArray(data.por_profesor) ? data.por_profesor : [],
    };

    const badgeTotal = document.getElementById('badgeComplementariasTrabajoTotal');
    if (badgeTotal) badgeTotal.textContent = state.complementariasData.total;
    const badgeNav = document.getElementById('badgeConteoComplementariasTrabajo');
    if (badgeNav) badgeNav.textContent = state.complementariasData.total;

    const lista = state.complementariasModo === 'por_profesor'
      ? state.complementariasData.por_profesor
      : state.complementariasData.por_ocupacion;

    if (state.complementariaMaestroActivo && !lista.some(x => x.codigo === state.complementariaMaestroActivo)) {
      state.complementariaMaestroActivo = null;
    }
    if (!state.complementariaMaestroActivo && lista.length > 0) {
      state.complementariaMaestroActivo = lista[0].codigo;
    }

    renderComplementariasMaestro();
    renderComplementariasDetalle();
  } catch (err) {
    console.error('Error al cargar complementarias:', err);
    const tbody = document.getElementById('tbodyComplementariasMaestro');
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="3" class="py-8 text-center text-rose-500">Error al cargar las actividades complementarias.</td></tr>`;
    }
  }
}

function cambiarModoComplementarias(modo) {
  if (state.complementariasModo === modo) return;
  state.complementariasModo = modo;
  state.complementariaMaestroActivo = null;
  state.filtroComplementariasMaestroTexto = '';
  state.filtroComplementariasDetalleTexto = '';

  const fm = document.getElementById('filtroTextoComplementariasMaestro');
  if (fm) fm.value = '';
  const fd = document.getElementById('filtroComplementariasDetalle');
  if (fd) fd.value = '';

  const btnOc = document.getElementById('btnCompModoOcupacion');
  const btnPr = document.getElementById('btnCompModoProfesor');
  if (btnOc && btnPr) {
    if (modo === 'por_ocupacion') {
      btnOc.className = 'px-2.5 py-1 text-xs font-bold rounded-md bg-white text-teal-800 shadow-xs transition-all';
      btnPr.className = 'px-2.5 py-1 text-xs font-semibold rounded-md text-slate-600 hover:text-slate-900 transition-all';
    } else {
      btnPr.className = 'px-2.5 py-1 text-xs font-bold rounded-md bg-white text-teal-800 shadow-xs transition-all';
      btnOc.className = 'px-2.5 py-1 text-xs font-semibold rounded-md text-slate-600 hover:text-slate-900 transition-all';
    }
  }

  const lista = modo === 'por_profesor'
    ? state.complementariasData.por_profesor
    : state.complementariasData.por_ocupacion;
  if (lista.length > 0) {
    state.complementariaMaestroActivo = lista[0].codigo;
  }

  renderComplementariasMaestro();
  renderComplementariasDetalle();
}

function ordenarComplementariasMaestro(col) {
  if (state.sortComplementariasMaestro.col === col) {
    state.sortComplementariasMaestro.asc = !state.sortComplementariasMaestro.asc;
  } else {
    state.sortComplementariasMaestro.col = col;
    state.sortComplementariasMaestro.asc = true;
  }
  ['nombre', 'conteo', 'total_sesiones'].forEach(c => {
    const icon = document.getElementById(`sort-icon-compmaestro-${c}`);
    if (!icon) return;
    if (c === state.sortComplementariasMaestro.col) {
      icon.className = state.sortComplementariasMaestro.asc
        ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs'
        : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
  renderComplementariasMaestro();
}
window.ordenarComplementariasMaestro = ordenarComplementariasMaestro;

function ordenarComplementariasDetalle(col) {
  if (state.sortComplementariasDetalle.col === col) {
    state.sortComplementariasDetalle.asc = !state.sortComplementariasDetalle.asc;
  } else {
    state.sortComplementariasDetalle.col = col;
    state.sortComplementariasDetalle.asc = true;
  }
  ['col1', 'num_sesiones', 'max_diario', 'min_diario', 'discontinuos', 'lectiva'].forEach(c => {
    const icon = document.getElementById(`sort-icon-compdet-${c}`);
    if (!icon) return;
    if (c === state.sortComplementariasDetalle.col) {
      icon.className = state.sortComplementariasDetalle.asc
        ? 'fa-solid fa-arrow-up-short-wide text-amber-600 text-xs'
        : 'fa-solid fa-arrow-down-wide-short text-amber-600 text-xs';
    } else {
      icon.className = 'fa-solid fa-sort text-slate-400 text-[10px]';
    }
  });
  renderComplementariasDetalle();
}
window.ordenarComplementariasDetalle = ordenarComplementariasDetalle;

function renderComplementariasMaestro() {
  const tbody = document.getElementById('tbodyComplementariasMaestro');
  if (!tbody) return;

  const esProf = state.complementariasModo === 'por_profesor';
  const thNom = document.getElementById('labelCompMaestroNombre') || document.getElementById('thCompMaestroNombre');
  const thCnt = document.getElementById('labelCompMaestroConteo') || document.getElementById('thCompMaestroConteo');
  if (thNom) thNom.textContent = esProf ? 'Profesor' : 'Ocupación';
  if (thCnt) thCnt.textContent = esProf ? 'Asig.' : 'Profes';

  const lista = esProf
    ? state.complementariasData.por_profesor
    : state.complementariasData.por_ocupacion;

  const q = state.filtroComplementariasMaestroTexto;
  const filtrados = lista.filter(el => {
    if (!q) return true;
    if (esProf) {
      return (el.abreviatura || '').toLowerCase().includes(q)
        || (el.nombre_completo || '').toLowerCase().includes(q)
        || (el.departamento || '').toLowerCase().includes(q)
        || (el.codigo || '').toLowerCase().includes(q);
    }
    return (el.nombre || '').toLowerCase().includes(q) || (el.codigo || '').toLowerCase().includes(q);
  });

  const { col: cmCol, asc: cmAsc } = state.sortComplementariasMaestro || { col: 'nombre', asc: true };
  filtrados.sort((a, b) => {
    if (cmCol === 'conteo') {
      const cA = Number(esProf ? a.num_asignaciones : a.num_profesores) || 0;
      const cB = Number(esProf ? b.num_asignaciones : b.num_profesores) || 0;
      return cmAsc ? cA - cB : cB - cA;
    }
    if (cmCol === 'total_sesiones') {
      const sA = Number(a.total_sesiones) || 0;
      const sB = Number(b.total_sesiones) || 0;
      return cmAsc ? sA - sB : sB - sA;
    }
    const valA = ((esProf ? (a.abreviatura || a.nombre_completo || a.codigo) : (a.nombre || a.codigo)) || '').toString().toLowerCase();
    const valB = ((esProf ? (b.abreviatura || b.nombre_completo || b.codigo) : (b.nombre || b.codigo)) || '').toString().toLowerCase();
    return cmAsc ? valA.localeCompare(valB, 'es') : valB.localeCompare(valA, 'es');
  });

  if (filtrados.length === 0) {
    tbody.innerHTML = `<tr><td colspan="3" class="py-8 text-center text-slate-400">Sin resultados para el filtro.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.map(el => {
    const activo = el.codigo === state.complementariaMaestroActivo;
    const conteo = esProf ? el.num_asignaciones : el.num_profesores;
    const titulo = esProf
      ? `<div class="font-bold text-slate-800">${escapeHtml(el.abreviatura)} <span class="font-normal text-slate-500">— ${escapeHtml(el.nombre_completo)}</span></div>${el.departamento ? `<div class="text-[10px] text-slate-400">${escapeHtml(el.departamento)}</div>` : ''}`
      : `<div class="font-bold text-slate-800">${escapeHtml(el.nombre)}</div><div class="text-[10px] font-mono text-slate-400">${escapeHtml(el.codigo)}</div>`;

    return `
      <tr onclick="seleccionarMaestroComplementarias('${escapeHtml(el.codigo)}')" class="cursor-pointer transition-colors ${activo ? 'bg-teal-50/90 ring-1 ring-inset ring-teal-300' : 'hover:bg-slate-50'}">
        <td class="py-2 px-3">${titulo}</td>
        <td class="py-2 px-2 text-center font-semibold text-slate-700">${conteo}</td>
        <td class="py-2 px-2 text-center font-bold text-teal-700">${el.total_sesiones}</td>
      </tr>
    `;
  }).join('');
}

function seleccionarMaestroComplementarias(codigo) {
  state.complementariaMaestroActivo = codigo;
  state.filtroComplementariasDetalleTexto = '';
  const fd = document.getElementById('filtroComplementariasDetalle');
  if (fd) fd.value = '';
  renderComplementariasMaestro();
  renderComplementariasDetalle();
}

function renderComplementariasDetalle() {
  const emptyEl = document.getElementById('complementariaDetalleVacio');
  const contentEl = document.getElementById('complementariaDetalleContenido');
  if (!emptyEl || !contentEl) return;

  const esProf = state.complementariasModo === 'por_profesor';
  const lista = esProf
    ? state.complementariasData.por_profesor
    : state.complementariasData.por_ocupacion;
  const sel = lista.find(x => x.codigo === state.complementariaMaestroActivo);

  if (!sel) {
    emptyEl.classList.remove('hidden');
    contentEl.classList.add('hidden');
    return;
  }

  emptyEl.classList.add('hidden');
  contentEl.classList.remove('hidden');

  if (esProf) {
    document.getElementById('complementariaDetalleTitulo').textContent = `${sel.abreviatura} — ${sel.nombre_completo}`;
    document.getElementById('complementariaDetalleSubtitulo').textContent = sel.departamento || sel.codigo;
    document.getElementById('complementariaDetallePillItems').textContent = `${sel.num_asignaciones} ocupaciones`;
    document.getElementById('labelCompNuevoSelect').textContent = 'Añadir ocupación';
    const elCol1 = document.getElementById('labelCompDetalleCol1') || document.getElementById('thCompDetalleCol1');
    if (elCol1) elCol1.textContent = 'Ocupación';
  } else {
    document.getElementById('complementariaDetalleTitulo').textContent = sel.nombre;
    document.getElementById('complementariaDetalleSubtitulo').textContent = `Código tarea: ${sel.codigo}`;
    document.getElementById('complementariaDetallePillItems').textContent = `${sel.num_profesores} profesores (${sel.num_asignaciones} bloques)`;
    document.getElementById('labelCompNuevoSelect').textContent = 'Añadir profesor';
    const elCol1 = document.getElementById('labelCompDetalleCol1') || document.getElementById('thCompDetalleCol1');
    if (elCol1) elCol1.textContent = 'Profesor';
  }
  document.getElementById('complementariaDetallePillHoras').textContent = `${sel.total_sesiones} h/sem`;

  // Rellenar selector para añadir
  const selEl = document.getElementById('selectCompNuevoItem');
  if (selEl) {
    if (esProf) {
      const ocupaciones = [...(state.ocupacionesTrabajo || [])]
        .sort((a, b) => (a.nombre_completo || a.nombre || a.codigo || '').toLowerCase()
          .localeCompare((b.nombre_completo || b.nombre || b.codigo || '').toLowerCase(), 'es'));
      selEl.innerHTML = `<option value="">Selecciona una ocupación...</option>` +
        ocupaciones.map(o => {
          const nom = o.nombre_completo || o.nombre || o.codigo;
          return `<option value="${escapeHtml(o.codigo)}">${escapeHtml(nom)} (${escapeHtml(o.codigo)})</option>`;
        }).join('');
    } else {
      const docentes = [...(state.docentesTrabajo || [])]
        .sort((a, b) => (a.abreviatura || a.codigo || '').toLowerCase()
          .localeCompare((b.abreviatura || b.codigo || '').toLowerCase(), 'es'));
      selEl.innerHTML = `<option value="">Selecciona un profesor...</option>` +
        docentes.map(d => {
          const ab = d.abreviatura || d.codigo;
          const nc = d.nombre_completo && d.nombre_completo !== ab ? ` — ${d.nombre_completo}` : '';
          return `<option value="${escapeHtml(d.codigo)}">${escapeHtml(ab)}${escapeHtml(nc)}</option>`;
        }).join('');
    }
  }

  // Renderizar tabla de asignaciones
  const tbody = document.getElementById('tbodyComplementariasDetalle');
  if (!tbody) return;

  const q = state.filtroComplementariasDetalleTexto;
  const items = (sel.items || []).filter(it => {
    if (!q) return true;
    return (it.profesor_abrev || '').toLowerCase().includes(q)
      || (it.profesor_nombre || '').toLowerCase().includes(q)
      || (it.ocupacion_nombre || '').toLowerCase().includes(q)
      || (it.tarea || '').toLowerCase().includes(q);
  });

  const { col: cdCol, asc: cdAsc } = state.sortComplementariasDetalle || { col: 'col1', asc: true };
  items.sort((a, b) => {
    if (['num_sesiones', 'max_diario', 'min_diario'].includes(cdCol)) {
      const diff = (Number(a[cdCol]) || 0) - (Number(b[cdCol]) || 0);
      return cdAsc ? diff : -diff;
    }
    if (['discontinuos', 'lectiva'].includes(cdCol)) {
      const diff = (a[cdCol] ? 1 : 0) - (b[cdCol] ? 1 : 0);
      return cdAsc ? diff : -diff;
    }
    const valA = ((esProf ? (a.ocupacion_nombre || a.tarea) : (a.profesor_abrev || a.profesor_nombre)) || '').toString().toLowerCase();
    const valB = ((esProf ? (b.ocupacion_nombre || b.tarea) : (b.profesor_abrev || b.profesor_nombre)) || '').toString().toLowerCase();
    return cdAsc ? valA.localeCompare(valB, 'es') : valB.localeCompare(valA, 'es');
  });

  if (items.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-8 text-center text-slate-400">No hay asignaciones registradas.</td></tr>`;
    limpiarPanelComplementaria();
    return;
  }

  if (!state.complementariaActivaId || !items.some(it => it.id === state.complementariaActivaId)) {
    state.complementariaActivaId = items[0].id;
  }

  tbody.innerHTML = items.map(it => {
    const col1 = esProf
      ? `<div class="font-semibold text-slate-800">${escapeHtml(it.ocupacion_nombre)}</div><div class="text-[10px] font-mono text-slate-400">${escapeHtml(it.tarea)}</div>`
      : `<div class="font-semibold text-slate-800"><span class="font-mono">${escapeHtml(it.profesor_abrev)}</span> — ${escapeHtml(it.profesor_nombre)}</div>${it.profesor_departamento ? `<div class="text-[10px] text-slate-400">${escapeHtml(it.profesor_departamento)}</div>` : ''}`;
    const isActive = it.id === state.complementariaActivaId;

    return `
      <tr class="hover:bg-slate-50 cursor-pointer transition-colors ${isActive ? 'active-row' : ''}" data-comp-id="${it.id}">
        <td class="py-2 px-3">${col1}</td>
        <td class="py-1.5 px-1 text-center">
          <input type="number" min="1" max="30" step="1" value="${Number(it.num_sesiones) || 1}"
            onchange="actualizarComplementariaCampo(${it.id}, 'num_sesiones', Number(this.value))"
            class="w-14 px-1.5 py-1 text-xs text-center font-bold bg-white border border-slate-300 rounded focus:outline-none focus:ring-2 focus:ring-teal-500">
        </td>
        <td class="py-1.5 px-1 text-center">
          <input type="number" min="1" max="15" value="${Number(it.max_diario) || 1}"
            onchange="actualizarComplementariaCampo(${it.id}, 'max_diario', Number(this.value))"
            class="w-12 px-1 py-1 text-xs text-center bg-white border border-slate-300 rounded focus:outline-none focus:ring-2 focus:ring-teal-500">
        </td>
        <td class="py-1.5 px-1 text-center">
          <input type="number" min="0" max="15" value="${Number(it.min_diario ?? 1)}"
            onchange="actualizarComplementariaCampo(${it.id}, 'min_diario', Number(this.value))"
            class="w-12 px-1 py-1 text-xs text-center bg-white border border-slate-300 rounded focus:outline-none focus:ring-2 focus:ring-teal-500">
        </td>
        <td class="py-1.5 px-1 text-center">
          <input type="checkbox" ${it.discontinuos ? 'checked' : ''}
            onchange="actualizarComplementariaCampo(${it.id}, 'discontinuos', this.checked)"
            class="rounded border-slate-300 text-teal-600 focus:ring-teal-500 cursor-pointer">
        </td>
        <td class="py-1.5 px-1 text-center">
          <input type="checkbox" ${it.lectiva ? 'checked' : ''}
            onchange="actualizarComplementariaCampo(${it.id}, 'lectiva', this.checked)"
            class="rounded border-slate-300 text-teal-600 focus:ring-teal-500 cursor-pointer">
        </td>
        <td class="py-1.5 px-1 text-center">
          <button type="button" onclick="eliminarComplementariaUI(${it.id})"
            class="p-1.5 text-rose-500 hover:text-rose-700 hover:bg-rose-50 rounded transition-colors"
            title="Eliminar asignación">
            <i class="fa-solid fa-trash-can text-xs"></i>
          </button>
        </td>
      </tr>
    `;
  }).join('');

  tbody.querySelectorAll('tr[data-comp-id]').forEach(tr => {
    tr.addEventListener('click', (e) => {
      if (e.target.closest('input, button, select, label')) return;
      const cid = parseInt(tr.getAttribute('data-comp-id'), 10);
      if (!isNaN(cid)) seleccionarComplementariaParaVisor(cid);
    });
  });

  if (state.complementariaActivaId) {
    seleccionarComplementariaParaVisor(state.complementariaActivaId);
  }
}

function limpiarPanelComplementaria() {
  state.complementariaActivaId = null;
  state.plantillaComplementariaActiva = null;
  const elTitulo = document.getElementById('panelComplementariaTitulo');
  if (elTitulo) elTitulo.textContent = 'Selecciona una asignación';
  const elSub = document.getElementById('panelComplementariaSubtitulo');
  if (elSub) elSub.textContent = '—';
  const container = document.getElementById('penalaraGridComplementariaContainer');
  if (container) container.innerHTML = '';
}

async function seleccionarComplementariaParaVisor(compId) {
  state.complementariaActivaId = compId;
  document.querySelectorAll('#tbodyComplementariasDetalle tr[data-comp-id]').forEach(tr => {
    if (parseInt(tr.getAttribute('data-comp-id'), 10) === compId) {
      tr.classList.add('active-row');
    } else {
      tr.classList.remove('active-row');
    }
  });

  try {
    const res = await fetch(`/api/preparacion/complementarias/plantilla/${compId}`);
    if (!res.ok) throw new Error(`HTTP ${res.status} al cargar plantilla`);
    state.plantillaComplementariaActiva = await res.json();
    renderPlantillaComplementariaPeñalara();
  } catch (err) {
    console.error(err);
    const container = document.getElementById('penalaraGridComplementariaContainer');
    if (container) {
      container.innerHTML = `<div class="col-span-full p-3 text-[11px] text-rose-600 text-center bg-rose-50">${err.message}</div>`;
    }
  }
}

function renderPlantillaComplementariaPeñalara() {
  const p = state.plantillaComplementariaActiva;
  if (!p) return;

  const elTitulo = document.getElementById('panelComplementariaTitulo');
  if (elTitulo) elTitulo.textContent = `${p.ocupacion_nombre}`;
  const elSub = document.getElementById('panelComplementariaSubtitulo');
  if (elSub) elSub.textContent = `${p.profesor_abrev} — ${p.profesor_nombre} (${p.num_sesiones} ses.)`;

  const container = document.getElementById('penalaraGridComplementariaContainer');
  if (!container) return;

  container.innerHTML = construirHtmlRejillaPenalara(p, ICONOS_COMPLEMENTARIA, true);

  container.querySelector('#headerAllCells')?.addEventListener('click', async () => {
    await cambiarBloqueComplementaria('todo');
  });

  container.querySelectorAll('.penalara-header[data-col-dia]').forEach(el => {
    el.addEventListener('click', async () => {
      const dia = parseInt(el.getAttribute('data-col-dia'), 10);
      await cambiarBloqueComplementaria('columna', dia);
    });
  });

  container.querySelectorAll('.penalara-cell-idx[data-row-num]').forEach(el => {
    el.addEventListener('click', async () => {
      const sesNum = parseInt(el.getAttribute('data-row-num'), 10);
      await cambiarBloqueComplementaria('fila', sesNum);
    });
  });

  container.querySelectorAll('.penalara-cell').forEach(cell => {
    cell.addEventListener('click', async () => {
      const dia = parseInt(cell.getAttribute('data-dia'), 10);
      const tramoIdx = parseInt(cell.getAttribute('data-tramo'), 10);
      await alternarCeldaPlantillaComplementaria(dia, tramoIdx, cell);
    });
  });
}

async function cambiarBloqueComplementaria(tipo, valor = null) {
  if (!state.complementariaActivaId) return;
  try {
    const res = await fetch(`/api/preparacion/complementarias/plantilla/${state.complementariaActivaId}/bloque`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tipo, valor })
    });
    if (!res.ok) throw new Error('Error al cambiar en lote');
    await seleccionarComplementariaParaVisor(state.complementariaActivaId);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function alternarCeldaPlantillaComplementaria(dia, tramoIdx, cellElem) {
  if (!state.complementariaActivaId) return;
  try {
    const res = await fetch(`/api/preparacion/complementarias/plantilla/${state.complementariaActivaId}/alternar`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dia, tramo_idx: tramoIdx })
    });
    if (!res.ok) throw new Error('Error al actualizar disponibilidad');
    const data = await res.json();
    const nuevoEstado = data.nuevo_estado;

    cellElem.setAttribute('data-estado', nuevoEstado);
    cellElem.innerHTML = ICONOS_COMPLEMENTARIA[nuevoEstado] || ICONOS_COMPLEMENTARIA.disponible;

    if (state.plantillaComplementariaActiva) {
      const fila = state.plantillaComplementariaActiva.filas.find(f => f.tramo_idx === tramoIdx);
      if (fila) fila.dias[String(dia)] = nuevoEstado;
    }
  } catch (err) {
    console.error(err);
  }
}

async function aplicarPatronComplementaria(patron) {
  if (!state.complementariaActivaId) {
    alert('Selecciona una asignación complementaria primero.');
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/complementarias/plantilla/${state.complementariaActivaId}/patron`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ patron })
    });
    if (!res.ok) throw new Error('Error al aplicar patrón');
    await seleccionarComplementariaParaVisor(state.complementariaActivaId);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function agregarComplementariaUI() {
  const codigoMaestro = state.complementariaMaestroActivo;
  if (!codigoMaestro) return;

  const selVal = (document.getElementById('selectCompNuevoItem')?.value || '').trim();
  if (!selVal) {
    alert(state.complementariasModo === 'por_profesor' ? 'Selecciona una ocupación.' : 'Selecciona un profesor.');
    return;
  }

  const tarea = state.complementariasModo === 'por_profesor' ? selVal : codigoMaestro;
  const profesor = state.complementariasModo === 'por_profesor' ? codigoMaestro : selVal;
  const num_sesiones = parseFloat(document.getElementById('inputCompNuevoSesiones')?.value || '1');
  const max_diario = parseInt(document.getElementById('inputCompNuevoMax')?.value || '1', 10);
  const min_diario = parseInt(document.getElementById('inputCompNuevoMin')?.value || '1', 10);
  const discontinuos = !!document.getElementById('chkCompNuevoDiscontinuos')?.checked;
  const lectiva = !!document.getElementById('chkCompNuevoLectiva')?.checked;

  try {
    const res = await fetch('/api/preparacion/complementarias', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tarea, profesor, num_sesiones, max_diario, min_diario, discontinuos, lectiva })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al añadir asignación');
    await cargarComplementariasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function actualizarComplementariaCampo(compId, campo, valor) {
  try {
    const res = await fetch(`/api/preparacion/complementarias/${compId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ [campo]: valor })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al actualizar asignación');
    await cargarComplementariasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
    await cargarComplementariasTrabajo();
  }
}

async function eliminarComplementariaUI(compId) {
  if (!confirm('¿Eliminar esta asignación complementaria?')) return;
  try {
    const res = await fetch(`/api/preparacion/complementarias/${compId}`, {
      method: 'DELETE'
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al eliminar asignación');
    await cargarComplementariasTrabajo();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}


// ============================================================================
// SESIONES LECTIVAS (POR GRUPO DE ALUMNOS O POR PROFESOR)
// ============================================================================

async function cargarSesionesLectivasResumen() {
  try {
    const res = await fetch('/api/preparacion/sesiones-lectivas/resumen');
    if (!res.ok) return;
    const data = await res.json();
    state.sesionesLectivasResumen = data;

    const total = data.total || 0;
    const badgeNav = document.getElementById('badgeConteoSesionesLectivasTrabajo');
    if (badgeNav) badgeNav.textContent = total;
    const badgeTit = document.getElementById('badgeSesionesLectivasTotal');
    if (badgeTit) badgeTit.textContent = total;

    poblarSelectEntidadSesionesLectivas();
    if (state.sesionesLectivasEntidad) {
      await cargarSesionesLectivasPorFiltro();
    } else {
      renderSesionesLectivas();
    }
  } catch (err) {
    console.error('Error al cargar resumen de sesiones lectivas:', err);
  }
}

function poblarSelectEntidadSesionesLectivas() {
  const sel = document.getElementById('selectSesLectEntidad');
  if (!sel) return;

  const modo = state.sesionesLectivasModo || 'por_grupo';
  const lista = modo === 'por_profesor'
    ? (state.sesionesLectivasResumen.por_profesor || [])
    : (state.sesionesLectivasResumen.por_grupo || []);

  if (lista.length === 0) {
    sel.innerHTML = `<option value="">Sin elementos disponibles</option>`;
    state.sesionesLectivasEntidad = null;
    return;
  }

  const existe = lista.some(x => x.codigo === state.sesionesLectivasEntidad);
  if (!existe) {
    state.sesionesLectivasEntidad = lista[0].codigo;
  }

  if (modo === 'por_profesor') {
    sel.innerHTML = lista.map(p => {
      const nc = p.nombre_completo && p.nombre_completo !== p.abreviatura ? ` — ${p.nombre_completo}` : '';
      return `<option value="${escapeHtml(p.codigo)}">${escapeHtml(p.abreviatura)}${escapeHtml(nc)} (${p.horas_clase}h)</option>`;
    }).join('');
  } else {
    sel.innerHTML = lista.map(g => {
      const curso = g.curso_nombre ? ` · ${g.curso_nombre}` : '';
      return `<option value="${escapeHtml(g.codigo)}">${escapeHtml(g.codigo)}${escapeHtml(curso)} (${g.horas_clase}h)</option>`;
    }).join('');
  }
  sel.value = state.sesionesLectivasEntidad;
}

async function cambiarModoSesionesLectivas(modo) {
  state.sesionesLectivasModo = modo;
  state.sesionesLectivasEntidad = null;
  state.sesionLectivaActivaId = null;
  state.filtroSesionesLectivasTexto = '';
  const fInput = document.getElementById('filtroTextoSesionesLectivas');
  if (fInput) fInput.value = '';

  const btnG = document.getElementById('btnSesLectModoGrupo');
  const btnP = document.getElementById('btnSesLectModoProfesor');
  if (btnG && btnP) {
    if (modo === 'por_grupo') {
      btnG.className = 'px-3 py-1 text-xs font-bold rounded-md bg-white text-teal-800 shadow-xs transition-all';
      btnP.className = 'px-3 py-1 text-xs font-semibold rounded-md text-slate-600 hover:text-slate-900 transition-all';
    } else {
      btnP.className = 'px-3 py-1 text-xs font-bold rounded-md bg-white text-teal-800 shadow-xs transition-all';
      btnG.className = 'px-3 py-1 text-xs font-semibold rounded-md text-slate-600 hover:text-slate-900 transition-all';
    }
  }

  poblarSelectEntidadSesionesLectivas();
  await cargarSesionesLectivasPorFiltro();
}
window.cambiarModoSesionesLectivas = cambiarModoSesionesLectivas;

async function navegarEntidadSesionesLectivas(delta) {
  const sel = document.getElementById('selectSesLectEntidad');
  if (!sel || sel.options.length === 0) return;
  const idx = sel.selectedIndex;
  const nextIdx = (idx + delta + sel.options.length) % sel.options.length;
  sel.selectedIndex = nextIdx;
  state.sesionesLectivasEntidad = sel.value;
  state.sesionLectivaActivaId = null;
  await cargarSesionesLectivasPorFiltro();
}
window.navegarEntidadSesionesLectivas = navegarEntidadSesionesLectivas;

async function cargarSesionesLectivasPorFiltro() {
  const ent = state.sesionesLectivasEntidad;
  if (!ent) {
    state.sesionesLectivasLista = [];
    state.sesionesLectivasStats = null;
    renderSesionesLectivas();
    return;
  }

  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas?modo=${encodeURIComponent(state.sesionesLectivasModo)}&codigo=${encodeURIComponent(ent)}`);
    if (!res.ok) throw new Error('Error al cargar sesiones lectivas');
    const data = await res.json();
    state.sesionesLectivasLista = data.sesiones || [];
    state.sesionesLectivasStats = data.resumen || null;
    actualizarBarraEstadisticasSesionesLectivas();
    renderSesionesLectivas();
  } catch (err) {
    console.error(err);
  }
}

function actualizarBarraEstadisticasSesionesLectivas() {
  const st = state.sesionesLectivasStats;
  const elHoras = document.getElementById('sesLectStatHorasClase');
  const elOtrasWrap = document.getElementById('sesLectStatOtrasWrap');
  const elOtras = document.getElementById('sesLectStatOtras');
  const elGuardWrap = document.getElementById('sesLectStatGuardiasWrap');
  const elGuard = document.getElementById('sesLectStatGuardias');

  if (!st) {
    if (elHoras) elHoras.textContent = '0';
    elOtrasWrap?.classList.add('hidden');
    elGuardWrap?.classList.add('hidden');
    return;
  }

  if (elHoras) elHoras.textContent = st.horas_clase ?? 0;
  if (state.sesionesLectivasModo === 'por_profesor') {
    elOtrasWrap?.classList.remove('hidden');
    elGuardWrap?.classList.remove('hidden');
    if (elOtras) elOtras.textContent = st.otras_actividades ?? 0;
    if (elGuard) elGuard.textContent = st.guardias ?? 0;
  } else {
    elOtrasWrap?.classList.add('hidden');
    elGuardWrap?.classList.add('hidden');
  }
}

function _buildOptionsHtml(items, selectedVal, labelFn, emptyLabel = null) {
  let html = emptyLabel !== null ? `<option value="">${escapeHtml(emptyLabel)}</option>` : '';
  let found = !selectedVal && emptyLabel !== null;
  for (const it of items) {
    const val = it.codigo;
    const isSel = val === selectedVal;
    if (isSel) found = true;
    html += `<option value="${escapeHtml(val)}" ${isSel ? 'selected' : ''}>${escapeHtml(labelFn(it))}</option>`;
  }
  if (!found && selectedVal) {
    html = `<option value="${escapeHtml(selectedVal)}" selected>${escapeHtml(selectedVal)}</option>` + html;
  }
  return html;
}

function renderSesionesLectivas() {
  const tbody = document.getElementById('tbodySesionesLectivas');
  if (!tbody) return;

  const q = state.filtroSesionesLectivasTexto;
  const lista = (state.sesionesLectivasLista || []).filter(s => {
    if (!q) return true;
    return (s.materia_abrev || '').toLowerCase().includes(q)
      || (s.materia_nombre || '').toLowerCase().includes(q)
      || (s.materia || '').toLowerCase().includes(q)
      || (s.grupo || '').toLowerCase().includes(q)
      || (s.profesor_abrev || '').toLowerCase().includes(q)
      || (s.profesor_nombre || '').toLowerCase().includes(q)
      || (s.aulas || []).join(',').toLowerCase().includes(q)
      || (s.otros_grupos || []).join(',').toLowerCase().includes(q);
  });

  if (lista.length === 0) {
    tbody.innerHTML = `<tr><td colspan="9" class="py-10 text-center text-slate-400">No hay sesiones lectivas para este filtro.</td></tr>`;
    limpiarPanelSesionLectiva();
    return;
  }

  if (!state.sesionLectivaActivaId || !lista.some(s => s.id === state.sesionLectivaActivaId)) {
    state.sesionLectivaActivaId = lista[0].id;
  }

  const cats = state.sesionesLectivasResumen.catalogos || {};
  const materiasCat = cats.materias || [];
  const gruposCat = cats.grupos || [];
  const docentesCat = cats.docentes || [];
  const aulasCat = cats.aulas || [];
  const conjuntosCat = cats.conjuntos_aulas || [{ codigo: 'general', nombre: 'general' }];

  const esModoGrupo = state.sesionesLectivasModo === 'por_grupo';
  const rowsHtml = [];

  for (const s of lista) {
    const isActive = s.id === state.sesionLectivaActivaId;
    const bi = s.bloque_info;
    const enBloque = bi && bi.total_en_bloque > 1;
    const esSiblingExterno = esModoGrupo && !s.pertenece_al_filtro;

    // Indicador izquierdo estilo Peñalara (llave roja para simultáneas, etc.)
    let relHtml = `<span class="inline-block w-2 h-2 rounded-full bg-emerald-400" title="Sesión lectiva"></span>`;
    let borderLeftCls = '';
    if (enBloque) {
      borderLeftCls = 'border-l-4 border-rose-500';
      if (bi.es_inicio_bloque) {
        relHtml = `<span class="inline-flex items-center justify-center w-5 h-5 rounded bg-rose-100 text-rose-700 font-bold text-[10px]" title="Inicio bloque simultáneo #${escapeHtml(bi.id)} (${bi.total_en_bloque} sesiones)">┌</span>`;
      } else if (bi.es_fin_bloque) {
        relHtml = `<span class="inline-flex items-center justify-center w-5 h-5 rounded bg-rose-100 text-rose-700 font-bold text-[10px]" title="Fin bloque simultáneo #${escapeHtml(bi.id)}">└</span>`;
      } else {
        relHtml = `<span class="inline-flex items-center justify-center w-5 h-5 rounded bg-rose-50 text-rose-600 font-bold text-[10px]" title="En bloque simultáneo #${escapeHtml(bi.id)}">├</span>`;
      }
    }

    const rowBg = isActive
      ? 'active-row'
      : (esSiblingExterno ? 'bg-rose-50/35 text-slate-500' : 'hover:bg-slate-50');

    // Badges contextuales de la sesión (compactos en línea al lado de la materia)
    const badges = [];
    if (enBloque) {
      badges.push(`<span class="shrink-0 whitespace-nowrap px-1.5 py-0.5 rounded bg-rose-100 text-rose-800 border border-rose-200 text-[9px] leading-none font-bold">Simultánea #${escapeHtml(bi.id)}</span>`);
    }
    if (esSiblingExterno) {
      badges.push(`<span class="shrink-0 whitespace-nowrap px-1.5 py-0.5 rounded bg-slate-200 text-slate-700 text-[9px] leading-none font-semibold" title="Otro grupo del bloque simultáneo">Otro grupo del bloque</span>`);
    }
    if (s.es_otro_grupo_sesion) {
      badges.push(`<span class="shrink-0 whitespace-nowrap px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800 text-[9px] leading-none font-semibold">Otro grupo en aula (${escapeHtml(s.grupo)})</span>`);
    }
    if (s.es_otra_materia_sesion) {
      badges.push(`<span class="shrink-0 whitespace-nowrap px-1.5 py-0.5 rounded bg-teal-100 text-teal-800 text-[9px] leading-none font-semibold">Otra materia en aula (${escapeHtml(s.grupo)})</span>`);
    }
    if (s.es_co_docencia_profesor) {
      badges.push(`<span class="shrink-0 whitespace-nowrap px-1.5 py-0.5 rounded bg-indigo-100 text-indigo-800 text-[9px] leading-none font-semibold">Otro prof. con ${escapeHtml(s.profesor_abrev)}</span>`);
    }

    const aulaActual = (s.aulas && s.aulas.length > 0) ? s.aulas[0] : '';
    const conjActual = (s.conjuntos_aulas && s.conjuntos_aulas.length > 0) ? s.conjuntos_aulas[0] : 'general';
    const patronesSes = s.distribucion_patrones || [[1]];
    const aplicaDiasSeguidos = patronesSes.some(p => Array.isArray(p) && p.length >= 2 && p.length <= 3)
      && !(enBloque && !bi.es_inicio_bloque);

    rowsHtml.push(`
      <tr class="${rowBg} ${borderLeftCls} cursor-pointer transition-colors" data-seslect-id="${s.id}">
        <td class="py-0.5 px-1 text-center align-middle">${relHtml}</td>
        <td class="py-0.5 px-1.5 align-middle">
          <div class="flex items-center gap-1 min-w-0">
            <select onchange="actualizarSesionLectivaCampo(${s.id}, { materia: this.value })"
              title="${escapeHtml(s.materia_nombre || s.materia)}"
              class="flex-1 min-w-[140px] px-1.5 py-0.5 text-[11px] font-semibold bg-white border border-slate-200 hover:border-slate-300 rounded focus:outline-none focus:ring-1 focus:ring-teal-500 truncate">
              ${_buildOptionsHtml(materiasCat, s.materia, m => m.abreviatura || m.nombre)}
            </select>
            ${badges.length > 0 ? `<div class="flex items-center gap-1 shrink-0">${badges.join('')}</div>` : ''}
          </div>
        </td>
        <td class="py-0.5 px-1.5 align-middle">
          <select onchange="actualizarSesionLectivaCampo(${s.id}, { grupo: this.value })"
            class="w-full px-1 py-0.5 text-[11px] font-bold bg-white border border-slate-200 hover:border-slate-300 rounded focus:outline-none focus:ring-1 focus:ring-teal-500">
            ${_buildOptionsHtml(gruposCat, s.grupo, g => g.codigo)}
          </select>
        </td>
        <td class="py-0.5 px-1.5 align-middle">
          <select onchange="actualizarSesionLectivaCampo(${s.id}, { profesor: this.value })"
            class="w-full px-1 py-0.5 text-[11px] bg-white border border-slate-200 hover:border-slate-300 rounded focus:outline-none focus:ring-1 focus:ring-teal-500">
            ${_buildOptionsHtml(docentesCat, s.profesor, d => `${d.abreviatura} — ${d.nombre_completo}`, '— Sin prof. —')}
          </select>
        </td>
        <td class="py-0.5 px-1 text-center align-middle">
          <input type="text" value="${escapeHtml(s.tmp_str || '1')}"
            onchange="actualizarSesionLectivaCampo(${s.id}, { tmp: this.value })"
            class="w-14 px-1 py-0.5 text-[11px] text-center font-mono font-bold bg-white border border-slate-200 hover:border-slate-300 rounded focus:outline-none focus:ring-1 focus:ring-teal-500"
            title="Duración: ${s.duracion_semanal}h. Ej: 111, 21, 221 / 2111">
        </td>
        <td class="py-0.5 px-1.5 align-middle">
          <select onchange="actualizarSesionLectivaCampo(${s.id}, { aula: this.value })"
            class="w-full px-1 py-0.5 text-[11px] bg-white border border-slate-200 hover:border-slate-300 rounded focus:outline-none focus:ring-1 focus:ring-teal-500">
            ${_buildOptionsHtml(aulasCat, aulaActual, a => a.codigo, '— Sin aula —')}
          </select>
        </td>
        <td class="py-0.5 px-1.5 align-middle">
          <select onchange="actualizarSesionLectivaCampo(${s.id}, { conjunto_aulas: this.value })"
            class="w-full px-1 py-0.5 text-[11px] bg-white border border-slate-200 hover:border-slate-300 rounded focus:outline-none focus:ring-1 focus:ring-teal-500">
            ${_buildOptionsHtml(conjuntosCat, conjActual, c => c.nombre)}
          </select>
        </td>
        <td class="py-0.5 px-1.5 align-middle">
          ${aplicaDiasSeguidos ? `
            <select onchange="actualizarSesionLectivaCampo(${s.id}, { en_dias_seguidos: this.value })"
              class="w-full px-1 py-0.5 text-[11px] bg-white border border-slate-200 hover:border-slate-300 rounded focus:outline-none focus:ring-1 focus:ring-teal-500">
              <option value="prohibido" ${s.en_dias_seguidos === 'prohibido' ? 'selected' : ''}>Obligado alternos</option>
              <option value="indiferente" ${s.en_dias_seguidos === 'indiferente' ? 'selected' : ''}>Permitido</option>
              <option value="preferentemente" ${s.en_dias_seguidos === 'preferentemente' ? 'selected' : ''}>Preferentemente</option>
            </select>
          ` : `<span class="block text-center text-[10px] text-slate-300 select-none" title="No aplica (1 sesión semanal, 4-5 días por semana o sesión secundaria del bloque simultáneo)">—</span>`}
        </td>
        <td class="py-0.5 px-1.5 text-right align-middle">
          <div class="inline-flex items-center space-x-1">
            <!-- Menú + Relación (las 5 situaciones de grupo) -->
            <div class="relative seslect-rel-dropdown">
              <button type="button" onclick="toggleMenuRelacionSesLect(event, ${s.id})"
                class="px-2 py-1 text-[10px] font-bold bg-teal-50 hover:bg-teal-100 text-teal-800 border border-teal-200 rounded transition-colors"
                title="Añadir relación (simultánea, otro grupo, otro profesor, otra aula, otra materia)">
                <i class="fa-solid fa-diagram-project mr-0.5"></i>+
              </button>
              <div id="menuRelSesLect-${s.id}" class="seslect-rel-menu hidden fixed w-56 bg-white border border-slate-200 rounded-xl shadow-xl z-50 py-1 text-left text-xs">
                <button type="button" onclick="abrirModalRelacionSesLect(${s.id}, 'simultanea')" class="w-full px-3 py-1.5 hover:bg-rose-50 text-slate-700 flex items-center space-x-2">
                  <i class="fa-solid fa-code-branch text-rose-600 w-3.5"></i>
                  <span>Simultánea en otra aula</span>
                </button>
                <button type="button" onclick="abrirModalRelacionSesLect(${s.id}, 'otro_grupo')" class="w-full px-3 py-1.5 hover:bg-emerald-50 text-slate-700 flex items-center space-x-2">
                  <i class="fa-solid fa-users text-emerald-600 w-3.5"></i>
                  <span>Otro grupo en el aula</span>
                </button>
                <button type="button" onclick="abrirModalRelacionSesLect(${s.id}, 'otro_profesor')" class="w-full px-3 py-1.5 hover:bg-indigo-50 text-slate-700 flex items-center space-x-2">
                  <i class="fa-solid fa-user-plus text-indigo-600 w-3.5"></i>
                  <span>Otro profesor en el aula</span>
                </button>
                <button type="button" onclick="abrirModalRelacionSesLect(${s.id}, 'otra_aula')" class="w-full px-3 py-1.5 hover:bg-amber-50 text-slate-700 flex items-center space-x-2">
                  <i class="fa-solid fa-door-open text-amber-600 w-3.5"></i>
                  <span>Otra aula al profesor</span>
                </button>
                <button type="button" onclick="abrirModalRelacionSesLect(${s.id}, 'otra_materia')" class="w-full px-3 py-1.5 hover:bg-teal-50 text-slate-700 flex items-center space-x-2">
                  <i class="fa-solid fa-book-medical text-teal-600 w-3.5"></i>
                  <span>Otra materia en el aula</span>
                </button>
              </div>
            </div>
            ${enBloque ? `
              <button type="button" onclick="desvincularSimultaneaUI(${s.id})" class="p-1 text-rose-600 hover:bg-rose-50 rounded" title="Desvincular del bloque simultáneo">
                <i class="fa-solid fa-link-slash text-[11px]"></i>
              </button>
            ` : ''}
            <button type="button" onclick="eliminarSesionLectivaUI(${s.id})" class="p-1 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded" title="Eliminar sesión">
              <i class="fa-solid fa-trash-can text-[11px]"></i>
            </button>
          </div>
        </td>
      </tr>
    `);

    // Sub-filas conectadas estilo Peñalara para las relaciones en el aula:
    // Situación 2: Otro grupo en el aula
    for (const og of (s.otros_grupos || [])) {
      rowsHtml.push(`
        <tr class="bg-emerald-50/40 ${borderLeftCls} text-[11px] text-slate-600">
          <td class="py-0.5 px-1 text-center text-emerald-600 font-bold">↳</td>
          <td class="py-0.5 px-1.5 pl-4 italic text-slate-500 whitespace-nowrap">${escapeHtml(s.materia_abrev || s.materia_nombre)} <span class="text-[9px] not-italic px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800 font-bold ml-1 leading-none">Otro grupo en el aula</span></td>
          <td class="py-0.5 px-1.5 font-bold text-emerald-800">${escapeHtml(og)}</td>
          <td class="py-0.5 px-1.5 text-slate-500">${escapeHtml(s.profesor_abrev)}</td>
          <td class="py-0.5 px-1 text-center font-mono text-slate-500">${escapeHtml(s.tmp_str)}</td>
          <td class="py-0.5 px-1.5 text-slate-500">${escapeHtml(aulaActual || '—')}</td>
          <td class="py-0.5 px-1.5 text-slate-400">${escapeHtml(conjActual)}</td>
          <td class="py-0.5 px-1.5"></td>
          <td class="py-0.5 px-1.5 text-right">
            <button type="button" onclick="quitarOtroGrupoUI(${s.id}, '${escapeHtml(og)}')" class="px-1.5 py-0.5 text-[10px] text-rose-600 hover:bg-rose-50 rounded font-semibold" title="Quitar grupo del aula">
              <i class="fa-solid fa-xmark"></i> Quitar
            </button>
          </td>
        </tr>
      `);
    }

    // Situación 3: Otro profesor en el aula
    for (const op of (s.otros_profesores_detalles || [])) {
      rowsHtml.push(`
        <tr class="bg-indigo-50/40 ${borderLeftCls} text-[11px] text-slate-600">
          <td class="py-0.5 px-1 text-center text-indigo-600 font-bold">↳</td>
          <td class="py-0.5 px-1.5 pl-4 italic text-slate-500 whitespace-nowrap">${escapeHtml(s.materia_abrev || s.materia_nombre)} <span class="text-[9px] not-italic px-1.5 py-0.5 rounded bg-indigo-100 text-indigo-800 font-bold ml-1 leading-none">Otro profesor en el aula</span></td>
          <td class="py-0.5 px-1.5 text-slate-500">${escapeHtml(s.grupo)}</td>
          <td class="py-0.5 px-1.5">
            <select onchange="cambiarOtroProfesorUI(${s.id}, '${escapeHtml(op.codigo)}', this.value)"
              class="w-full px-1 py-0.5 text-[11px] font-semibold text-indigo-800 bg-white border border-indigo-200 hover:border-indigo-300 rounded focus:outline-none focus:ring-1 focus:ring-indigo-500">
              ${_buildOptionsHtml(docentesCat, op.codigo, d => `${d.abreviatura} — ${d.nombre_completo}`)}
            </select>
          </td>
          <td class="py-0.5 px-1 text-center font-mono text-slate-500">${escapeHtml(s.tmp_str)}</td>
          <td class="py-0.5 px-1.5 text-slate-500">${escapeHtml(aulaActual || '—')}</td>
          <td class="py-0.5 px-1.5 text-slate-400">${escapeHtml(conjActual)}</td>
          <td class="py-0.5 px-1.5"></td>
          <td class="py-0.5 px-1.5 text-right">
            <button type="button" onclick="quitarOtroProfesorUI(${s.id}, '${escapeHtml(op.codigo)}')" class="px-1.5 py-0.5 text-[10px] text-rose-600 hover:bg-rose-50 rounded font-semibold" title="Quitar co-docente">
              <i class="fa-solid fa-xmark"></i> Quitar
            </button>
          </td>
        </tr>
      `);
    }

    // Situación 4: Otra aula al profesor
    for (const oa of (s.otras_aulas || [])) {
      const aCod = typeof oa === 'string' ? oa : (oa.aula || '');
      rowsHtml.push(`
        <tr class="bg-amber-50/40 ${borderLeftCls} text-[11px] text-slate-600">
          <td class="py-0.5 px-1 text-center text-amber-600 font-bold">↳</td>
          <td class="py-0.5 px-1.5 pl-4 italic text-slate-500 whitespace-nowrap">${escapeHtml(s.materia_abrev || s.materia_nombre)} <span class="text-[9px] not-italic px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 font-bold ml-1 leading-none">Otra aula al profesor</span></td>
          <td class="py-0.5 px-1.5 text-slate-500">${escapeHtml(s.grupo)}</td>
          <td class="py-0.5 px-1.5 text-slate-500">${escapeHtml(s.profesor_abrev)}</td>
          <td class="py-0.5 px-1 text-center font-mono text-slate-500">${escapeHtml(s.tmp_str)}</td>
          <td class="py-0.5 px-1.5 font-bold text-amber-800">${escapeHtml(aCod)}</td>
          <td class="py-0.5 px-1.5"></td>
          <td class="py-0.5 px-1.5"></td>
          <td class="py-0.5 px-1.5 text-right">
            <button type="button" onclick="quitarOtraAulaUI(${s.id}, '${escapeHtml(aCod)}')" class="px-1.5 py-0.5 text-[10px] text-rose-600 hover:bg-rose-50 rounded font-semibold" title="Quitar aula adicional">
              <i class="fa-solid fa-xmark"></i> Quitar
            </button>
          </td>
        </tr>
      `);
    }

    // Situación 5: Otra materia en el aula
    for (const omg of (s.otras_materias_grupos_detalles || [])) {
      rowsHtml.push(`
        <tr class="bg-teal-50/40 ${borderLeftCls} text-[11px] text-slate-600">
          <td class="py-0.5 px-1 text-center text-teal-600 font-bold">↳</td>
          <td class="py-0.5 px-1.5 pl-4 font-semibold text-teal-800 whitespace-nowrap">${escapeHtml(omg.materia_abrev || omg.materia_nombre)} <span class="text-[9px] not-italic px-1.5 py-0.5 rounded bg-teal-100 text-teal-800 font-bold ml-1 leading-none">Otra materia en el aula</span></td>
          <td class="py-0.5 px-1.5 font-bold text-teal-800">${escapeHtml(omg.grupo)}</td>
          <td class="py-0.5 px-1.5 text-slate-500">${escapeHtml(s.profesor_abrev)}</td>
          <td class="py-0.5 px-1 text-center font-mono text-slate-500">${escapeHtml(s.tmp_str)}</td>
          <td class="py-0.5 px-1.5 text-slate-500">${escapeHtml(aulaActual || '—')}</td>
          <td class="py-0.5 px-1.5 text-slate-400">${escapeHtml(conjActual)}</td>
          <td class="py-0.5 px-1.5"></td>
          <td class="py-0.5 px-1.5 text-right">
            <button type="button" onclick="quitarOtraMateriaUI(${s.id}, '${escapeHtml(omg.materia)}', '${escapeHtml(omg.grupo)}')" class="px-1.5 py-0.5 text-[10px] text-rose-600 hover:bg-rose-50 rounded font-semibold" title="Quitar otra materia en el aula">
              <i class="fa-solid fa-xmark"></i> Quitar
            </button>
          </td>
        </tr>
      `);
    }
  }

  tbody.innerHTML = rowsHtml.join('');

  tbody.querySelectorAll('tr[data-seslect-id]').forEach(tr => {
    tr.addEventListener('click', (e) => {
      if (e.target.closest('input, select, button, .seslect-rel-dropdown')) return;
      const sid = parseInt(tr.getAttribute('data-seslect-id'), 10);
      if (!isNaN(sid)) seleccionarSesionLectivaParaVisor(sid);
    });
  });

  if (state.sesionLectivaActivaId) {
    seleccionarSesionLectivaParaVisor(state.sesionLectivaActivaId);
  }
}

function toggleMenuRelacionSesLect(event, sesionId) {
  event.stopPropagation();
  const btn = event.currentTarget;
  const menu = document.getElementById(`menuRelSesLect-${sesionId}`);
  const wasHidden = menu ? menu.classList.contains('hidden') : true;
  document.querySelectorAll('.seslect-rel-menu').forEach(m => m.classList.add('hidden'));
  if (menu && wasHidden && btn) {
    const rect = btn.getBoundingClientRect();
    menu.classList.remove('hidden');
    const menuH = menu.offsetHeight || 190;
    const menuW = menu.offsetWidth || 224;
    const topPos = (rect.bottom + menuH > window.innerHeight - 12)
      ? Math.max(8, rect.top - menuH - 4)
      : rect.bottom + 4;
    const leftPos = Math.max(8, Math.min(window.innerWidth - menuW - 8, rect.right - menuW));
    menu.style.top = `${topPos}px`;
    menu.style.left = `${leftPos}px`;
  }
}
window.toggleMenuRelacionSesLect = toggleMenuRelacionSesLect;

function limpiarPanelSesionLectiva() {
  state.sesionLectivaActivaId = null;
  state.plantillaSesionLectivaActiva = null;
  const elT = document.getElementById('panelSesLectTitulo');
  if (elT) elT.textContent = 'Selecciona una sesión';
  const elS = document.getElementById('panelSesLectSubtitulo');
  if (elS) elS.textContent = '—';
  const grid = document.getElementById('penalaraGridSesLectContainer');
  if (grid) grid.innerHTML = '';
  document.getElementById('panelSesLectMeta')?.classList.add('hidden');
}

async function seleccionarSesionLectivaParaVisor(sesionId) {
  state.sesionLectivaActivaId = sesionId;
  document.querySelectorAll('#tbodySesionesLectivas tr[data-seslect-id]').forEach(tr => {
    if (parseInt(tr.getAttribute('data-seslect-id'), 10) === sesionId) {
      tr.classList.add('active-row');
    } else {
      tr.classList.remove('active-row');
    }
  });

  // Rellenar metadata adicional de la sesión activa
  const sesObj = (state.sesionesLectivasLista || []).find(s => s.id === sesionId);
  const metaBox = document.getElementById('panelSesLectMeta');
  if (sesObj && metaBox) {
    metaBox.classList.remove('hidden');
    const inGM = document.getElementById('inputSesLectGrupoMateria');
    if (inGM) inGM.value = sesObj.grupo_materia || '';

    const cats = state.sesionesLectivasResumen.catalogos || {};
    const selD = document.getElementById('selectSesLectDepto');
    if (selD) selD.innerHTML = _buildOptionsHtml(cats.departamentos || [], sesObj.departamento || '', d => d.nombre, '— Sin dpto. —');
    const selT = document.getElementById('selectSesLectTarea');
    if (selT) selT.innerHTML = _buildOptionsHtml(cats.tareas || [{ codigo: 'LEC', nombre: 'LECTIVAS AUTORIZADAS' }], sesObj.tarea || 'LEC', t => `${t.codigo} — ${t.nombre}`);
  }

  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/plantilla/${sesionId}`);
    if (!res.ok) throw new Error(`HTTP ${res.status} al cargar plantilla`);
    state.plantillaSesionLectivaActiva = await res.json();
    renderPlantillaSesionLectivaPeñalara();
  } catch (err) {
    console.error(err);
  }
}

function renderPlantillaSesionLectivaPeñalara() {
  const p = state.plantillaSesionLectivaActiva;
  if (!p) return;

  const elT = document.getElementById('panelSesLectTitulo');
  if (elT) elT.textContent = p.materia_abrev || p.materia_nombre || p.materia;
  const elS = document.getElementById('panelSesLectSubtitulo');
  if (elS) elS.textContent = `${p.grupo} · ${p.profesor_abrev} · Tmp ${p.tmp_str}`;

  const container = document.getElementById('penalaraGridSesLectContainer');
  if (!container) return;

  container.innerHTML = construirHtmlRejillaPenalara(p, ICONOS_PEÑALARA, true);

  container.querySelector('#headerAllCells')?.addEventListener('click', () => cambiarBloqueSesionLectiva('todo'));
  container.querySelectorAll('.penalara-header[data-col-dia]').forEach(el => {
    el.addEventListener('click', () => cambiarBloqueSesionLectiva('columna', parseInt(el.getAttribute('data-col-dia'), 10)));
  });
  container.querySelectorAll('.penalara-cell-idx[data-row-num]').forEach(el => {
    el.addEventListener('click', () => cambiarBloqueSesionLectiva('fila', parseInt(el.getAttribute('data-row-num'), 10)));
  });
  container.querySelectorAll('.penalara-cell').forEach(cell => {
    cell.addEventListener('click', () => {
      const dia = parseInt(cell.getAttribute('data-dia'), 10);
      const tramoIdx = parseInt(cell.getAttribute('data-tramo'), 10);
      alternarCeldaPlantillaSesionLectiva(dia, tramoIdx, cell);
    });
  });
}

async function alternarCeldaPlantillaSesionLectiva(dia, tramoIdx, cellElem) {
  if (!state.sesionLectivaActivaId) return;
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/plantilla/${state.sesionLectivaActivaId}/alternar`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dia, tramo_idx: tramoIdx })
    });
    if (!res.ok) throw new Error('Error al actualizar plantilla');
    const data = await res.json();
    const nuevoEstado = data.nuevo_estado;
    cellElem.setAttribute('data-estado', nuevoEstado);
    cellElem.innerHTML = ICONOS_PEÑALARA[nuevoEstado] || ICONOS_PEÑALARA.disponible;
  } catch (err) {
    console.error(err);
  }
}

async function cambiarBloqueSesionLectiva(tipo, valor = null) {
  if (!state.sesionLectivaActivaId) return;
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/plantilla/${state.sesionLectivaActivaId}/bloque`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tipo, valor })
    });
    if (!res.ok) throw new Error('Error al cambiar bloque');
    await seleccionarSesionLectivaParaVisor(state.sesionLectivaActivaId);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function aplicarPatronSesionLectiva(patron) {
  if (!state.sesionLectivaActivaId) {
    alert('Selecciona una sesión lectiva primero.');
    return;
  }
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/plantilla/${state.sesionLectivaActivaId}/patron`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ patron })
    });
    if (!res.ok) throw new Error('Error al aplicar patrón');
    await seleccionarSesionLectivaParaVisor(state.sesionLectivaActivaId);
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function actualizarSesionLectivaCampo(sesionId, payload, recargar = true) {
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/${sesionId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al actualizar sesión');
    if (recargar) {
      await cargarSesionesLectivasResumen();
    }
  } catch (err) {
    alert(`Error: ${err.message}`);
    await cargarSesionesLectivasResumen();
  }
}
window.actualizarSesionLectivaCampo = actualizarSesionLectivaCampo;

async function eliminarSesionLectivaUI(sesionId) {
  if (!confirm('¿Eliminar esta sesión lectiva?')) return;
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/${sesionId}`, { method: 'DELETE' });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al eliminar sesión');
    if (state.sesionLectivaActivaId === sesionId) state.sesionLectivaActivaId = null;
    await cargarSesionesLectivasResumen();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}
window.eliminarSesionLectivaUI = eliminarSesionLectivaUI;

// --- Modal Nueva Sesión Lectiva ---
function abrirModalNuevaSesionLectiva() {
  const cats = state.sesionesLectivasResumen.catalogos || {};
  const ent = state.sesionesLectivasEntidad || '';
  const esProf = state.sesionesLectivasModo === 'por_profesor';

  const selM = document.getElementById('newSesMateria');
  const selG = document.getElementById('newSesGrupo');
  const selP = document.getElementById('newSesProfesor');
  const selA = document.getElementById('newSesAula');
  const selC = document.getElementById('newSesConjunto');

  if (selM) selM.innerHTML = _buildOptionsHtml(cats.materias || [], '', m => m.abreviatura || m.nombre);
  if (selG) selG.innerHTML = _buildOptionsHtml(cats.grupos || [], esProf ? '' : ent, g => g.codigo);
  if (selP) selP.innerHTML = _buildOptionsHtml(cats.docentes || [], esProf ? ent : '', d => `${d.abreviatura} — ${d.nombre_completo}`, '— Sin profesor —');
  if (selA) selA.innerHTML = _buildOptionsHtml(cats.aulas || [], '', a => a.codigo, '— Sin aula —');
  if (selC) selC.innerHTML = _buildOptionsHtml(cats.conjuntos_aulas || [{ codigo: 'general', nombre: 'general' }], 'general', c => c.nombre);

  document.getElementById('modalNuevaSesionLectiva')?.classList.remove('hidden');
}
window.abrirModalNuevaSesionLectiva = abrirModalNuevaSesionLectiva;

function cerrarModalNuevaSesionLectiva() {
  document.getElementById('modalNuevaSesionLectiva')?.classList.add('hidden');
}
window.cerrarModalNuevaSesionLectiva = cerrarModalNuevaSesionLectiva;

async function confirmarNuevaSesionLectivaUI() {
  const payload = {
    materia: document.getElementById('newSesMateria')?.value || '',
    grupo: document.getElementById('newSesGrupo')?.value || '',
    profesor: document.getElementById('newSesProfesor')?.value || '',
    tmp: document.getElementById('newSesTmp')?.value || '1',
    aula: document.getElementById('newSesAula')?.value || '',
    conjuntos_aulas: [document.getElementById('newSesConjunto')?.value || 'general'],
    en_dias_seguidos: document.getElementById('newSesDiasSeguidos')?.value || 'prohibido',
  };
  try {
    const res = await fetch('/api/preparacion/sesiones-lectivas', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al crear sesión');
    cerrarModalNuevaSesionLectiva();
    if (data.sesion?.id) state.sesionLectivaActivaId = data.sesion.id;
    await cargarSesionesLectivasResumen();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}
window.confirmarNuevaSesionLectivaUI = confirmarNuevaSesionLectivaUI;

// --- Modal de las 5 situaciones de relación ---
function abrirModalRelacionSesLect(sesionId, tipo) {
  document.querySelectorAll('.seslect-rel-menu').forEach(m => m.classList.add('hidden'));
  const ses = (state.sesionesLectivasLista || []).find(s => s.id === sesionId);
  if (!ses) return;

  state.relacionModalCtx = { sesionId, tipo };
  const cats = state.sesionesLectivasResumen.catalogos || {};
  const badge = document.getElementById('modalRelBadge');
  const titulo = document.getElementById('modalRelTitulo');
  const sub = document.getElementById('modalRelSubtitulo');
  const cuerpo = document.getElementById('modalRelCuerpo');
  if (!cuerpo) return;

  if (sub) sub.textContent = `${ses.materia_abrev || ses.materia_nombre} · ${ses.grupo} · ${ses.profesor_abrev} (Tmp ${ses.tmp_str})`;

  if (tipo === 'simultanea') {
    if (badge) badge.textContent = 'Situación 1 · Simultánea';
    if (titulo) titulo.textContent = 'Simultánea en otra aula';
    const otrasSes = (state.sesionesLectivasLista || []).filter(x => x.id !== sesionId);
    cuerpo.innerHTML = `
      <div class="flex space-x-2 border-b border-slate-100 pb-2">
        <label class="inline-flex items-center space-x-1.5 cursor-pointer font-semibold">
          <input type="radio" name="simModo" value="nueva" checked onchange="toggleSimModoModal('nueva')">
          <span>Crear nueva sesión simultánea</span>
        </label>
        <label class="inline-flex items-center space-x-1.5 cursor-pointer font-semibold">
          <input type="radio" name="simModo" value="existente" onchange="toggleSimModoModal('existente')">
          <span>Vincular con sesión existente</span>
        </label>
      </div>
      <div id="simBoxNueva" class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
        <div class="sm:col-span-2">
          <label class="block font-semibold text-slate-700 mb-1">Materia</label>
          <select id="relSimMateria" class="w-full px-2 py-1.5 bg-white border border-slate-300 rounded-lg">${_buildOptionsHtml(cats.materias || [], ses.materia, m => m.abreviatura || m.nombre)}</select>
        </div>
        <div>
          <label class="block font-semibold text-slate-700 mb-1">Grupo</label>
          <select id="relSimGrupo" class="w-full px-2 py-1.5 bg-white border border-slate-300 rounded-lg">${_buildOptionsHtml(cats.grupos || [], ses.grupo, g => g.codigo)}</select>
        </div>
        <div>
          <label class="block font-semibold text-slate-700 mb-1">Profesor</label>
          <select id="relSimProf" class="w-full px-2 py-1.5 bg-white border border-slate-300 rounded-lg">${_buildOptionsHtml(cats.docentes || [], '', d => `${d.abreviatura} — ${d.nombre_completo}`, '— Sin profesor —')}</select>
        </div>
        <div>
          <label class="block font-semibold text-slate-700 mb-1">Aula</label>
          <select id="relSimAula" class="w-full px-2 py-1.5 bg-white border border-slate-300 rounded-lg">${_buildOptionsHtml(cats.aulas || [], '', a => a.codigo, '— Sin aula —')}</select>
        </div>
        <div>
          <label class="block font-semibold text-slate-700 mb-1">Tmp</label>
          <input type="text" id="relSimTmp" value="${escapeHtml(ses.tmp_str || '1')}" class="w-full px-2 py-1.5 bg-white border border-slate-300 rounded-lg font-mono">
        </div>
      </div>
      <div id="simBoxExistente" class="hidden">
        <label class="block font-semibold text-slate-700 mb-1">Selecciona la sesión de la lista para vincularla como simultánea</label>
        <select id="relSimExistenteId" class="w-full px-2 py-1.5 bg-white border border-slate-300 rounded-lg">
          ${otrasSes.map(x => `<option value="${x.id}">${escapeHtml(x.materia_abrev || x.materia_nombre)} · ${escapeHtml(x.grupo)} · ${escapeHtml(x.profesor_abrev)} (${escapeHtml(x.tmp_str)})</option>`).join('')}
        </select>
      </div>
    `;
  } else if (tipo === 'otro_grupo') {
    if (badge) badge.textContent = 'Situación 2 · Misma aula';
    if (titulo) titulo.textContent = 'Otro grupo en el aula';
    cuerpo.innerHTML = `
      <div>
        <label class="block font-semibold text-slate-700 mb-1">Grupo adicional que asiste a la misma sesión y aula</label>
        <select id="relValorSelect" class="w-full px-2.5 py-2 bg-white border border-slate-300 rounded-lg">
          ${_buildOptionsHtml(cats.grupos || [], '', g => g.codigo)}
        </select>
      </div>
    `;
  } else if (tipo === 'otro_profesor') {
    if (badge) badge.textContent = 'Situación 3 · Co-docencia';
    if (titulo) titulo.textContent = 'Otro profesor en el aula';
    cuerpo.innerHTML = `
      <div>
        <label class="block font-semibold text-slate-700 mb-1">Profesor adicional de apoyo / co-docencia en la misma aula</label>
        <select id="relValorSelect" class="w-full px-2.5 py-2 bg-white border border-slate-300 rounded-lg">
          ${_buildOptionsHtml(cats.docentes || [], '', d => `${d.abreviatura} — ${d.nombre_completo}`)}
        </select>
      </div>
    `;
  } else if (tipo === 'otra_aula') {
    if (badge) badge.textContent = 'Situación 4 · Espacio extra';
    if (titulo) titulo.textContent = 'Otra aula al profesor';
    cuerpo.innerHTML = `
      <div>
        <label class="block font-semibold text-slate-700 mb-1">Aula adicional ocupada simultáneamente por el profesor</label>
        <select id="relValorSelect" class="w-full px-2.5 py-2 bg-white border border-slate-300 rounded-lg">
          ${_buildOptionsHtml(cats.aulas || [], '', a => a.codigo)}
        </select>
      </div>
    `;
  } else if (tipo === 'otra_materia') {
    if (badge) badge.textContent = 'Situación 5 · Materia compartida';
    if (titulo) titulo.textContent = 'Otra materia en el aula';
    cuerpo.innerHTML = `
      <div class="space-y-2.5">
        <div>
          <label class="block font-semibold text-slate-700 mb-1">Otra materia impartida en el aula</label>
          <select id="relOtraMatSelect" class="w-full px-2.5 py-1.5 bg-white border border-slate-300 rounded-lg">
            ${_buildOptionsHtml(cats.materias || [], ses.materia, m => m.abreviatura || m.nombre)}
          </select>
        </div>
        <div>
          <label class="block font-semibold text-slate-700 mb-1">Grupo de esa materia</label>
          <select id="relOtraMatGrupoSelect" class="w-full px-2.5 py-1.5 bg-white border border-slate-300 rounded-lg">
            ${_buildOptionsHtml(cats.grupos || [], ses.grupo, g => g.codigo)}
          </select>
        </div>
      </div>
    `;
  }

  document.getElementById('modalSesLectRelacion')?.classList.remove('hidden');
}
window.abrirModalRelacionSesLect = abrirModalRelacionSesLect;

function toggleSimModoModal(modo) {
  document.getElementById('simBoxNueva')?.classList.toggle('hidden', modo !== 'nueva');
  document.getElementById('simBoxExistente')?.classList.toggle('hidden', modo !== 'existente');
}
window.toggleSimModoModal = toggleSimModoModal;

function cerrarModalRelacionSesLect() {
  document.getElementById('modalSesLectRelacion')?.classList.add('hidden');
  state.relacionModalCtx = null;
}
window.cerrarModalRelacionSesLect = cerrarModalRelacionSesLect;

async function confirmarRelacionSesLectUI() {
  const ctx = state.relacionModalCtx;
  if (!ctx) return;
  const { sesionId, tipo } = ctx;

  try {
    let url = '';
    let body = {};

    if (tipo === 'simultanea') {
      url = `/api/preparacion/sesiones-lectivas/${sesionId}/simultanea`;
      const simModo = document.querySelector('input[name="simModo"]:checked')?.value || 'nueva';
      if (simModo === 'existente') {
        body = { sesion_existente_id: document.getElementById('relSimExistenteId')?.value };
      } else {
        body = {
          materia: document.getElementById('relSimMateria')?.value || '',
          grupo: document.getElementById('relSimGrupo')?.value || '',
          profesor: document.getElementById('relSimProf')?.value || '',
          aula: document.getElementById('relSimAula')?.value || '',
          tmp: document.getElementById('relSimTmp')?.value || ''
        };
      }
    } else if (tipo === 'otro_grupo') {
      url = `/api/preparacion/sesiones-lectivas/${sesionId}/otros-grupos`;
      body = { grupo: document.getElementById('relValorSelect')?.value || '' };
    } else if (tipo === 'otro_profesor') {
      url = `/api/preparacion/sesiones-lectivas/${sesionId}/otros-profesores`;
      body = { profesor: document.getElementById('relValorSelect')?.value || '' };
    } else if (tipo === 'otra_aula') {
      url = `/api/preparacion/sesiones-lectivas/${sesionId}/otras-aulas`;
      body = { aula: document.getElementById('relValorSelect')?.value || '' };
    } else if (tipo === 'otra_materia') {
      url = `/api/preparacion/sesiones-lectivas/${sesionId}/otras-materias`;
      body = {
        materia: document.getElementById('relOtraMatSelect')?.value || '',
        grupo: document.getElementById('relOtraMatGrupoSelect')?.value || ''
      };
    }

    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al añadir relación');
    cerrarModalRelacionSesLect();
    await cargarSesionesLectivasResumen();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}
window.confirmarRelacionSesLectUI = confirmarRelacionSesLectUI;

async function desvincularSimultaneaUI(sesionId) {
  if (!confirm('¿Desvincular esta sesión del bloque simultáneo?')) return;
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/${sesionId}/simultanea`, { method: 'DELETE' });
    if (!res.ok) throw new Error('Error al desvincular');
    await cargarSesionesLectivasResumen();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}
window.desvincularSimultaneaUI = desvincularSimultaneaUI;

async function quitarOtroGrupoUI(sesionId, grupo) {
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/${sesionId}/otros-grupos/${encodeURIComponent(grupo)}`, { method: 'DELETE' });
    if (!res.ok) throw new Error('Error al quitar grupo');
    await cargarSesionesLectivasResumen();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}
window.quitarOtroGrupoUI = quitarOtroGrupoUI;

async function quitarOtroProfesorUI(sesionId, prof) {
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/${sesionId}/otros-profesores/${encodeURIComponent(prof)}`, { method: 'DELETE' });
    if (!res.ok) throw new Error('Error al quitar profesor');
    await cargarSesionesLectivasResumen();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}
window.quitarOtroProfesorUI = quitarOtroProfesorUI;

async function cambiarOtroProfesorUI(sesionId, profActual, nuevoProf) {
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/${sesionId}/otros-profesores/${encodeURIComponent(profActual)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nuevo_profesor: nuevoProf })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al cambiar profesor');
    await cargarSesionesLectivasResumen();
  } catch (err) {
    alert(`Error: ${err.message}`);
    await cargarSesionesLectivasResumen();
  }
}
window.cambiarOtroProfesorUI = cambiarOtroProfesorUI;

async function quitarOtraAulaUI(sesionId, aula) {
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/${sesionId}/otras-aulas/${encodeURIComponent(aula)}`, { method: 'DELETE' });
    if (!res.ok) throw new Error('Error al quitar aula');
    await cargarSesionesLectivasResumen();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}
window.quitarOtraAulaUI = quitarOtraAulaUI;

async function quitarOtraMateriaUI(sesionId, materia, grupo) {
  try {
    const res = await fetch(`/api/preparacion/sesiones-lectivas/${sesionId}/otras-materias?materia=${encodeURIComponent(materia)}&grupo=${encodeURIComponent(grupo)}`, { method: 'DELETE' });
    if (!res.ok) throw new Error('Error al quitar otra materia');
    await cargarSesionesLectivasResumen();
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}
window.quitarOtraMateriaUI = quitarOtraMateriaUI;
