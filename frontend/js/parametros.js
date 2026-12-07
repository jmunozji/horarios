/**
 * Gestión de la pantalla dedicada de Parámetros y Expectativas del Centro (/parametros).
 */

let parametrosLocales = null;

function escapeHtmlParam(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

document.addEventListener('DOMContentLoaded', () => {
  cargarParametrosCentro();
});

async function cargarParametrosCentro() {
  try {
    const res = await fetch('/api/parametros');
    parametrosLocales = await res.json();

    const valRedTfp = parametrosLocales.reduccion_guardias_tutor_fp !== undefined
      ? parametrosLocales.reduccion_guardias_tutor_fp
      : 1;
    document.getElementById('paramReduccionGuardiasTutorFP').value = valRedTfp;
    document.getElementById('paramGuardiasEquipoDirectivo').value = parametrosLocales.guardias_equipo_directivo !== undefined ? parametrosLocales.guardias_equipo_directivo : 0;
    document.getElementById('paramMaxHorasDia').value = parametrosLocales.max_horas_lectivas_dia || 5;
    document.getElementById('paramMinHorasDia').value = parametrosLocales.min_horas_lectivas_dia || 2;
    document.getElementById('paramCorteTarde').value = parametrosLocales.hora_corte_tarde || '15:00:00';

    if (!Array.isArray(parametrosLocales.horas_permanencia) && Array.isArray(parametrosLocales.horarios_parciales)) {
      parametrosLocales.horas_permanencia = parametrosLocales.horarios_parciales;
    }

    const grpEsp = parametrosLocales.grupos_esperados || { ESO: 17, BACH: 4, FP: 62 };
    document.getElementById('paramGruposESO').value = grpEsp.ESO !== undefined ? grpEsp.ESO : 17;
    document.getElementById('paramGruposBACH').value = grpEsp.BACH !== undefined ? grpEsp.BACH : 4;
    document.getElementById('paramGruposFP').value = grpEsp.FP !== undefined ? grpEsp.FP : 62;

    renderizarTablaParamDepartamentos();
    renderizarTablaParamNiveles();
    renderizarParamGuardias();
    renderizarTablaParamPermanencia();
  } catch (err) {
    console.error('Error al cargar parámetros:', err);
    alert('Error al cargar parámetros: ' + err.message);
  }
}

function renderizarTablaParamDepartamentos() {
  const tbody = document.getElementById('tbodyParamDepartamentos');
  if (!tbody) return;
  tbody.innerHTML = '';

  const dptos = parametrosLocales.departamentos_esperados || [];
  dptos.forEach((dept, index) => {
    const tr = document.createElement('tr');
    tr.className = 'hover:bg-slate-50 transition-colors';

    const parcialesHtml = (dept.parciales || []).map((p, pIdx) => `
      <span class="inline-flex items-center bg-amber-50 border border-amber-200 text-amber-900 text-[11px] font-semibold px-2 py-0.5 rounded mr-1.5 mb-1">
        <span>${escapeHtmlParam(p.descripcion || `${p.horas}h`)}</span>
        <button type="button" onclick="eliminarParcialDeDepartamento(${index}, ${pIdx})" class="ml-1.5 text-amber-600 hover:text-amber-900 font-bold" title="Eliminar este parcial">&times;</button>
      </span>
    `).join('');

    tr.innerHTML = `
      <td class="py-2.5 px-3">
        <input type="text" value="${escapeHtmlParam(dept.nombre)}" onchange="actualizarNombreDepartamento(${index}, this.value)" class="text-xs font-bold text-slate-800 bg-transparent border-b border-dashed border-slate-300 focus:border-indigo-500 outline-none w-full">
      </td>
      <td class="py-2.5 px-3 text-center">
        <input type="number" value="${dept.completos}" min="0" onchange="actualizarCompletosDepartamento(${index}, this.value)" class="w-16 text-center text-xs font-bold text-slate-800 bg-slate-50 border border-slate-200 rounded py-1 outline-none focus:ring-1 focus:ring-indigo-500">
      </td>
      <td class="py-2.5 px-4">
        <div class="flex flex-wrap items-center">
          ${parcialesHtml}
          <button type="button" onclick="agregarParcialADepartamentoModal(${index})" class="text-[10px] text-indigo-600 hover:text-indigo-800 font-bold bg-indigo-50 px-2 py-0.5 rounded border border-indigo-200 mb-1" title="Añadir profesor a tiempo parcial">
            + Añadir Parcial
          </button>
        </div>
      </td>
      <td class="py-2.5 px-3 text-center">
        <button type="button" onclick="eliminarDepartamento(${index})" class="text-rose-500 hover:text-rose-700 font-bold text-xs" title="Borrar departamento">
          <i class="fa-solid fa-trash-can"></i>
        </button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

function actualizarNombreDepartamento(idx, val) {
  if (parametrosLocales && parametrosLocales.departamentos_esperados[idx]) {
    parametrosLocales.departamentos_esperados[idx].nombre = val.trim();
  }
}

function actualizarCompletosDepartamento(idx, val) {
  if (parametrosLocales && parametrosLocales.departamentos_esperados[idx]) {
    parametrosLocales.departamentos_esperados[idx].completos = parseInt(val, 10) || 0;
  }
}

function agregarDepartamentoModal() {
  const nombre = prompt('Nombre del nuevo departamento (ej. Filosofia, Alemán...):');
  if (!nombre || !nombre.trim()) return;
  if (!parametrosLocales.departamentos_esperados) {
    parametrosLocales.departamentos_esperados = [];
  }
  parametrosLocales.departamentos_esperados.push({
    nombre: nombre.trim(),
    completos: 1,
    parciales: []
  });
  renderizarTablaParamDepartamentos();
}

function eliminarDepartamento(idx) {
  if (confirm(`¿Seguro que deseas eliminar el departamento "${parametrosLocales.departamentos_esperados[idx].nombre}" de la configuración?`)) {
    parametrosLocales.departamentos_esperados.splice(idx, 1);
    renderizarTablaParamDepartamentos();
  }
}

function agregarParcialADepartamentoModal(deptIdx) {
  const horasStr = prompt('Indica las horas lectivas del profesor a tiempo parcial (ej. 9, 12, 16):');
  if (!horasStr) return;
  const horas = parseInt(horasStr, 10);
  if (isNaN(horas) || horas <= 0) {
    alert('Por favor, introduce un número válido de horas.');
    return;
  }
  const desc = prompt('Descripción opcional (ej. 1 a 9h lectivas):', `1 a ${horas}h lectivas`) || `1 a ${horas}h lectivas`;
  parametrosLocales.departamentos_esperados[deptIdx].parciales.push({
    horas,
    descripcion: desc
  });
  renderizarTablaParamDepartamentos();
}

function eliminarParcialDeDepartamento(deptIdx, parcIdx) {
  parametrosLocales.departamentos_esperados[deptIdx].parciales.splice(parcIdx, 1);
  renderizarTablaParamDepartamentos();
}

function renderizarTablaParamNiveles() {
  const tbody = document.getElementById('tbodyParamNiveles');
  if (!tbody) return;
  tbody.innerHTML = '';

  const niveles = parametrosLocales.horas_por_nivel || [];
  niveles.forEach((item, index) => {
    const tr = document.createElement('tr');
    tr.className = 'hover:bg-slate-50 transition-colors';

    const hPres = (item.horas_presencial !== undefined && item.horas_presencial !== null)
      ? item.horas_presencial
      : (item.horas !== undefined ? item.horas : 30);
    const hSemi = (item.horas_semipresencial !== undefined && item.horas_semipresencial !== null)
      ? item.horas_semipresencial
      : '';

    tr.innerHTML = `
      <td class="py-2.5 px-3">
        <input type="text" value="${escapeHtmlParam(item.nivel)}" onchange="actualizarCodigoNivel(${index}, this.value)" class="text-xs font-bold text-indigo-700 bg-transparent border-b border-dashed border-slate-300 focus:border-indigo-500 outline-none w-28 uppercase">
      </td>
      <td class="py-2.5 px-4">
        <input type="text" value="${escapeHtmlParam(item.nombre || item.nivel)}" onchange="actualizarNombreNivel(${index}, this.value)" class="text-xs text-slate-700 bg-transparent border-b border-dashed border-slate-300 focus:border-indigo-500 outline-none w-full">
      </td>
      <td class="py-2.5 px-3 text-center">
        <div class="inline-flex items-center space-x-1">
          <input type="number" min="0" max="40" value="${hPres}" onchange="actualizarHorasNivel(${index}, 'presencial', this.value)" class="w-16 text-center text-xs font-bold text-slate-800 bg-slate-50 border border-slate-200 rounded py-1 outline-none focus:ring-1 focus:ring-indigo-500">
          <span class="text-xs text-slate-500 font-semibold">h</span>
        </div>
      </td>
      <td class="py-2.5 px-3 text-center">
        <div class="inline-flex items-center space-x-1">
          <input type="number" min="0" max="40" value="${hSemi}" placeholder="-" onchange="actualizarHorasNivel(${index}, 'semipresencial', this.value)" class="w-16 text-center text-xs font-bold text-purple-700 bg-purple-50/50 border border-purple-200 rounded py-1 outline-none focus:ring-1 focus:ring-purple-500">
          <span class="text-xs text-slate-500 font-semibold">h</span>
        </div>
      </td>
      <td class="py-2.5 px-3 text-center">
        <button type="button" onclick="eliminarNivelParam(${index})" class="text-rose-500 hover:text-rose-700 font-bold text-xs" title="Borrar nivel">
          <i class="fa-solid fa-trash-can"></i>
        </button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

function actualizarCodigoNivel(idx, val) {
  if (parametrosLocales && parametrosLocales.horas_por_nivel[idx]) {
    parametrosLocales.horas_por_nivel[idx].nivel = val.trim().toUpperCase();
  }
}

function actualizarNombreNivel(idx, val) {
  if (parametrosLocales && parametrosLocales.horas_por_nivel[idx]) {
    parametrosLocales.horas_por_nivel[idx].nombre = val.trim();
  }
}

function actualizarHorasNivel(idx, tipo, val) {
  if (parametrosLocales && parametrosLocales.horas_por_nivel[idx]) {
    const raw = String(val).trim();
    if (tipo === 'presencial') {
      const num = raw === '' ? 0 : parseInt(raw, 10) || 0;
      parametrosLocales.horas_por_nivel[idx].horas_presencial = num;
      parametrosLocales.horas_por_nivel[idx].horas = num;
    } else {
      const num = raw === '' ? null : parseInt(raw, 10);
      parametrosLocales.horas_por_nivel[idx].horas_semipresencial = isNaN(num) ? null : num;
    }
  }
}

function agregarNivelParamModal() {
  const cod = prompt('Código del nuevo nivel (ej. 1ESO, CFGM, CESCI, 1BACH...):');
  if (!cod || !cod.trim()) return;
  const nombre = prompt('Descripción del nivel:', cod.trim()) || cod.trim();
  const horasPresStr = prompt('Horas lectivas semanales para modalidad PRESENCIAL:', '30');
  const horasPres = parseInt(horasPresStr, 10) || 30;
  const horasSemiStr = prompt('Horas lectivas semanales para modalidad SEMIPRESENCIAL (dejar vacío si no aplica):', '');
  const horasSemi = horasSemiStr && horasSemiStr.trim() !== '' ? parseInt(horasSemiStr, 10) : null;

  if (!parametrosLocales.horas_por_nivel) {
    parametrosLocales.horas_por_nivel = [];
  }
  parametrosLocales.horas_por_nivel.push({
    nivel: cod.trim().toUpperCase(),
    nombre: nombre.trim(),
    horas_presencial: horasPres,
    horas_semipresencial: horasSemi,
    horas: horasPres
  });
  renderizarTablaParamNiveles();
}

function eliminarNivelParam(idx) {
  if (confirm(`¿Seguro que deseas eliminar el nivel "${parametrosLocales.horas_por_nivel[idx].nivel}" de la configuración?`)) {
    parametrosLocales.horas_por_nivel.splice(idx, 1);
    renderizarTablaParamNiveles();
  }
}

function renderizarParamGuardias() {
  const cont = document.getElementById('contenedorParamGuardias');
  if (!cont) return;
  cont.innerHTML = '';

  const guardias = parametrosLocales.guardias_esperadas || [];
  guardias.forEach((g, idx) => {
    const card = document.createElement('div');
    card.className = 'bg-slate-50 p-3 rounded-lg border border-slate-200 flex items-center justify-between';
    card.innerHTML = `
      <div class="truncate mr-2">
        <span class="text-xs font-bold text-slate-800">${escapeHtmlParam(g.nombre)}</span>
      </div>
      <div class="flex items-center space-x-1.5">
        <input type="number" min="0" value="${g.horasEsperadas || 0}" onchange="actualizarHorasGuardia(${idx}, this.value)" class="w-16 text-xs text-center font-bold bg-white border border-slate-300 rounded py-1">
        <span class="text-[11px] text-slate-500">h</span>
      </div>
    `;
    cont.appendChild(card);
  });
}

function actualizarHorasGuardia(idx, val) {
  if (parametrosLocales && parametrosLocales.guardias_esperadas[idx]) {
    parametrosLocales.guardias_esperadas[idx].horasEsperadas = parseInt(val, 10) || 0;
  }
}

function agregarGuardiaParam() {
  const nom = prompt('Nombre del nuevo tipo de guardia:');
  if (!nom || !nom.trim()) return;
  const horasStr = prompt('Horas esperadas a la semana:', '10');
  const horas = parseInt(horasStr, 10) || 0;

  if (!parametrosLocales.guardias_esperadas) parametrosLocales.guardias_esperadas = [];
  parametrosLocales.guardias_esperadas.push({ nombre: nom.trim(), horasEsperadas: horas });
  renderizarParamGuardias();
}

function renderizarTablaParamPermanencia() {
  const tbody = document.getElementById('tbodyParamPermanencia');
  if (!tbody) return;
  tbody.innerHTML = '';

  const filas = parametrosLocales.horas_permanencia || [];
  if (filas.length === 0) {
    tbody.innerHTML = '<tr><td colspan="7" class="py-4 text-center text-slate-400">No hay filas definidas. Pulsa "+ Añadir Fila" para crear una.</td></tr>';
    return;
  }

  filas.forEach((item, index) => {
    const tr = document.createElement('tr');
    tr.className = 'hover:bg-slate-50 transition-colors';

    const lec = Math.max(0, parseInt(item.lectivas, 10) || 0);
    const gua = Math.max(0, parseInt(item.guardias, 10) || 0);
    const fam = Math.max(0, parseInt(item.atencion_familias, 10) || 0);
    const rdd = Math.max(0, parseInt(item.reunion_dpto, 10) || 0);
    const aut = Math.max(0, parseInt(item.autorizadas, 10) || 0);
    const totalPerm = lec + gua + fam + rdd + aut;

    const inputHtml = (campo, val) => `
      <input type="number" min="0" step="1" value="${val}"
        onchange="actualizarCampoHoraPermanencia(${index}, '${campo}', this)"
        class="w-20 text-center text-xs font-bold text-slate-800 bg-slate-50 border border-slate-200 rounded py-1 outline-none focus:ring-1 focus:ring-indigo-500">
    `;

    tr.innerHTML = `
      <td class="py-2.5 px-3 text-center">${inputHtml('lectivas', lec)}</td>
      <td class="py-2.5 px-3 text-center">${inputHtml('guardias', gua)}</td>
      <td class="py-2.5 px-3 text-center">${inputHtml('atencion_familias', fam)}</td>
      <td class="py-2.5 px-3 text-center">${inputHtml('reunion_dpto', rdd)}</td>
      <td class="py-2.5 px-3 text-center">${inputHtml('autorizadas', aut)}</td>
      <td class="py-2.5 px-3 text-center font-bold text-indigo-700" id="totalPermFila-${index}">${totalPerm}h</td>
      <td class="py-2.5 px-3 text-center">
        <button type="button" onclick="eliminarHoraPermanenciaFila(${index})" class="text-rose-500 hover:text-rose-700 font-bold text-xs" title="Borrar fila">
          <i class="fa-solid fa-trash-can"></i>
        </button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

function actualizarCampoHoraPermanencia(idx, campo, inputEl) {
  if (!parametrosLocales || !parametrosLocales.horas_permanencia || !parametrosLocales.horas_permanencia[idx]) return;
  const raw = typeof inputEl === 'object' && inputEl !== null ? inputEl.value : inputEl;
  const parsed = parseInt(raw, 10);
  const intVal = isNaN(parsed) || parsed < 0 ? 0 : parsed;
  if (typeof inputEl === 'object' && inputEl !== null) {
    inputEl.value = intVal;
  }
  parametrosLocales.horas_permanencia[idx][campo] = intVal;
  const item = parametrosLocales.horas_permanencia[idx];
  const totalPerm =
    (parseInt(item.lectivas, 10) || 0) +
    (parseInt(item.guardias, 10) || 0) +
    (parseInt(item.atencion_familias, 10) || 0) +
    (parseInt(item.reunion_dpto, 10) || 0) +
    (parseInt(item.autorizadas, 10) || 0);
  const elTot = document.getElementById(`totalPermFila-${idx}`);
  if (elTot) elTot.textContent = `${totalPerm}h`;
}

function agregarHoraPermanenciaFila() {
  if (!parametrosLocales) return;
  if (!parametrosLocales.horas_permanencia) {
    parametrosLocales.horas_permanencia = [];
  }
  parametrosLocales.horas_permanencia.push({
    lectivas: 18,
    guardias: 3,
    atencion_familias: 1,
    reunion_dpto: 1,
    autorizadas: 2
  });
  renderizarTablaParamPermanencia();
}

function eliminarHoraPermanenciaFila(idx) {
  if (!parametrosLocales || !parametrosLocales.horas_permanencia) return;
  parametrosLocales.horas_permanencia.splice(idx, 1);
  renderizarTablaParamPermanencia();
}

async function guardarTodosLosParametros() {
  if (!parametrosLocales) return;

  const valRedTfp = parseInt(document.getElementById('paramReduccionGuardiasTutorFP').value, 10);
  parametrosLocales.reduccion_guardias_tutor_fp = !isNaN(valRedTfp) && valRedTfp >= 0 ? valRedTfp : 1;
  const valEqDir = parseInt(document.getElementById('paramGuardiasEquipoDirectivo').value, 10);
  parametrosLocales.guardias_equipo_directivo = !isNaN(valEqDir) ? valEqDir : 0;
  parametrosLocales.max_horas_lectivas_dia = parseInt(document.getElementById('paramMaxHorasDia').value, 10);
  parametrosLocales.min_horas_lectivas_dia = parseInt(document.getElementById('paramMinHorasDia').value, 10);
  parametrosLocales.hora_corte_tarde = document.getElementById('paramCorteTarde').value;
  delete parametrosLocales.horas_lectivas_completas;
  delete parametrosLocales.permanencia_maxima;
  delete parametrosLocales.guardias_tutor_fp;

  parametrosLocales.grupos_esperados = {
    ESO: parseInt(document.getElementById('paramGruposESO').value, 10) || 17,
    BACH: parseInt(document.getElementById('paramGruposBACH').value, 10) || 4,
    FP: parseInt(document.getElementById('paramGruposFP').value, 10) || 62
  };

  if (parametrosLocales.horas_por_nivel) {
    const mapaHoras = {};
    parametrosLocales.horas_por_nivel.forEach(item => {
      const hPres = parseInt(item.horas_presencial !== undefined && item.horas_presencial !== null ? item.horas_presencial : item.horas, 10) || 30;
      item.horas_presencial = hPres;
      item.horas = hPres;
      if (item.horas_semipresencial !== undefined && item.horas_semipresencial !== null && item.horas_semipresencial !== '') {
        item.horas_semipresencial = parseInt(item.horas_semipresencial, 10) || null;
      } else {
        item.horas_semipresencial = null;
      }
      mapaHoras[item.nivel] = hPres;
      if (item.nivel === 'CFGM') mapaHoras['GM'] = hPres;
      if (item.nivel === 'CFGS') mapaHoras['GS'] = hPres;
    });
    parametrosLocales.horas_presenciales_por_etapa = mapaHoras;
  }

  if (Array.isArray(parametrosLocales.horas_permanencia)) {
    parametrosLocales.horas_permanencia = parametrosLocales.horas_permanencia
      .map(item => ({
        lectivas: Math.max(0, parseInt(item.lectivas, 10) || 0),
        guardias: Math.max(0, parseInt(item.guardias, 10) || 0),
        atencion_familias: Math.max(0, parseInt(item.atencion_familias, 10) || 0),
        reunion_dpto: Math.max(0, parseInt(item.reunion_dpto, 10) || 0),
        autorizadas: Math.max(0, parseInt(item.autorizadas, 10) || 0)
      }))
      .sort((a, b) => a.lectivas - b.lectivas);
    renderizarTablaParamPermanencia();
  }

  try {
    const res = await fetch('/api/parametros', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(parametrosLocales)
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Error al guardar parámetros');
    }
    alert('¡Parámetros guardados con éxito!\nSe aplicarán tanto a las comprobaciones de preparación (.xghc) como a la auditoría (.xrho).');
  } catch (err) {
    alert('Error al guardar parámetros: ' + err.message);
  }
}
