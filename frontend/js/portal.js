/**
 * Lógica del Portal Principal (/):
 * - Estado actual de los ficheros cargados (ITACA .xml, Peñalara .xghc, Auditoría .xrho)
 * - Modales de carga de ITACA, carga de .xghc, Nuevo .xghc e importación de .xrho
 */

document.addEventListener('DOMContentLoaded', () => {
  cargarEstadoPortal();
  setupModalItacaPortal();
  setupModalCargarXghcPortal();
  setupModalNuevoPortal();
  setupModalImportarXrhoPortal();
});

async function cargarEstadoPortal() {
  try {
    const res = await fetch('/api/portal/estado');
    if (!res.ok) return;
    const data = await res.json();

    const elItaca = document.getElementById('estadoFicheroItaca');
    const elXghc = document.getElementById('estadoFicheroXghc');
    const elXrho = document.getElementById('estadoFicheroXrho');

    if (elItaca) {
      elItaca.textContent = data.itaca?.nombre_fichero || 'Sin cargar';
      elItaca.className = data.itaca?.nombre_fichero
        ? 'font-semibold text-amber-800 truncate'
        : 'text-slate-400 italic';
    }
    if (elXghc) {
      if (data.xghc?.nombre_fichero) {
        elXghc.textContent = `${data.xghc.nombre_fichero} (${data.grupos_trabajo} gr. · ${data.sesiones_lectivas} ses.)`;
        elXghc.className = 'font-semibold text-teal-800 truncate';
      } else if (data.grupos_trabajo > 0) {
        elXghc.textContent = `Base activa (${data.grupos_trabajo} gr. · ${data.sesiones_lectivas} ses.)`;
        elXghc.className = 'font-semibold text-teal-800 truncate';
      } else {
        elXghc.textContent = 'En blanco (sin cargar)';
        elXghc.className = 'text-slate-400 italic';
      }
    }
    if (elXrho) {
      if (data.xrho_activa) {
        elXrho.textContent = `${data.xrho_activa.codigo} — ${data.xrho_activa.nombre_fichero}`;
        elXrho.className = 'font-semibold text-indigo-800 truncate';
      } else {
        elXrho.textContent = 'Sin versiones importadas';
        elXrho.className = 'text-slate-400 italic';
      }
    }
  } catch (err) {
    console.error('Error al cargar estado del portal:', err);
  }
}

function setupModalItacaPortal() {
  const modal = document.getElementById('modalCargarItaca');
  const btnAbrir = document.getElementById('btnPortalCargarItaca');
  const btnCerrar = document.getElementById('btnCerrarModalCargarItaca');
  const btnCancelar = document.getElementById('btnCancelarCargarItaca');
  const dropZone = document.getElementById('dropZoneItaca');
  const input = document.getElementById('inputArchivoItacaDirecto');
  const texto = document.getElementById('textoArchivoItacaSeleccionado');
  const btnEjecutar = document.getElementById('btnEjecutarCargaItaca');

  const reset = () => {
    if (input) input.value = '';
    if (texto) texto.innerHTML = 'Haz clic aquí o arrastra tu archivo .xml de ITACA';
    if (btnEjecutar) {
      btnEjecutar.disabled = true;
      btnEjecutar.classList.add('opacity-40', 'cursor-not-allowed');
    }
  };

  const updateInfo = () => {
    const f = input?.files?.[0];
    if (f) {
      const kb = (f.size / 1024).toFixed(1);
      if (texto) texto.innerHTML = `<span class="text-emerald-700 font-bold"><i class="fa-solid fa-file-code mr-1.5"></i>${f.name}</span> <span class="text-slate-400 text-[10px]">(${kb} KB)</span>`;
      if (btnEjecutar) {
        btnEjecutar.disabled = false;
        btnEjecutar.classList.remove('opacity-40', 'cursor-not-allowed');
      }
    } else {
      reset();
    }
  };

  btnAbrir?.addEventListener('click', () => {
    reset();
    modal?.classList.remove('hidden');
  });
  btnCerrar?.addEventListener('click', () => modal?.classList.add('hidden'));
  btnCancelar?.addEventListener('click', () => modal?.classList.add('hidden'));
  dropZone?.addEventListener('click', () => input?.click());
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
    if (e.dataTransfer?.files?.length && input) {
      input.files = e.dataTransfer.files;
      updateInfo();
    }
  });
  input?.addEventListener('change', updateInfo);

  btnEjecutar?.addEventListener('click', async () => {
    const file = input?.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append('file', file);
    formData.append('tipo', 'itaca');

    try {
      btnEjecutar.disabled = true;
      btnEjecutar.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i><span>Importando ITACA...</span>';
      const res = await fetch('/api/preparacion/subir-fichero', { method: 'POST', body: formData });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Error al cargar el fichero de ITACA');
      modal?.classList.add('hidden');
      await cargarEstadoPortal();
      alert(`Datos de ITACA importados correctamente (${file.name}):\n• ${data.grupos || 0} grupos\n• ${data.docentes || 0} docentes\n• ${data.aulas || 0} aulas`);
    } catch (err) {
      alert(`Error al importar ITACA: ${err.message}`);
    } finally {
      if (btnEjecutar) {
        btnEjecutar.disabled = false;
        btnEjecutar.innerHTML = '<i class="fa-solid fa-upload"></i><span>Importar Datos de ITACA</span>';
      }
    }
  });
}

function setupModalCargarXghcPortal() {
  const modal = document.getElementById('modalCargar');
  const btnAbrir = document.getElementById('btnPortalCargarXghc');
  const btnCerrar = document.getElementById('btnCerrarModalCargar');
  const btnCancelar = document.getElementById('btnCancelarCargar');
  const dropZone = document.getElementById('dropZoneXghc');
  const input = document.getElementById('inputCargarFicheroXghc');
  const texto = document.getElementById('textoArchivoSeleccionado');
  const btnEjecutar = document.getElementById('btnEjecutarCargaXghc');

  const reset = () => {
    if (input) input.value = '';
    if (texto) texto.innerHTML = 'Haz clic aquí o arrastra tu archivo .xghc';
    if (btnEjecutar) {
      btnEjecutar.disabled = true;
      btnEjecutar.classList.add('opacity-40', 'cursor-not-allowed');
    }
  };

  const updateInfo = () => {
    const f = input?.files?.[0];
    if (f) {
      const kb = (f.size / 1024).toFixed(1);
      if (texto) texto.innerHTML = `<span class="text-emerald-700 font-bold"><i class="fa-solid fa-file-lines mr-1.5"></i>${f.name}</span> <span class="text-slate-400 text-[10px]">(${kb} KB)</span>`;
      if (btnEjecutar) {
        btnEjecutar.disabled = false;
        btnEjecutar.classList.remove('opacity-40', 'cursor-not-allowed');
      }
    } else {
      reset();
    }
  };

  btnAbrir?.addEventListener('click', () => {
    reset();
    modal?.classList.remove('hidden');
  });
  btnCerrar?.addEventListener('click', () => modal?.classList.add('hidden'));
  btnCancelar?.addEventListener('click', () => modal?.classList.add('hidden'));
  dropZone?.addEventListener('click', () => input?.click());
  dropZone?.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('border-teal-500', 'bg-teal-50/50');
  });
  dropZone?.addEventListener('dragleave', () => {
    dropZone.classList.remove('border-teal-500', 'bg-teal-50/50');
  });
  dropZone?.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('border-teal-500', 'bg-teal-50/50');
    if (e.dataTransfer?.files?.length && input) {
      input.files = e.dataTransfer.files;
      updateInfo();
    }
  });
  input?.addEventListener('change', updateInfo);

  btnEjecutar?.addEventListener('click', async () => {
    const file = input?.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append('file', file);

    try {
      btnEjecutar.disabled = true;
      btnEjecutar.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i><span>Cargando .xghc...</span>';
      const res = await fetch('/api/preparacion/cargar-xghc', { method: 'POST', body: formData });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Error al cargar el fichero .xghc');
      modal?.classList.add('hidden');
      await cargarEstadoPortal();
      alert(`Fichero .xghc cargado con éxito (${data.fichero || file.name}):\n• ${data.grupos_cargados ?? data.grupos ?? 0} grupos\n• ${data.docentes_cargados ?? data.profesores ?? 0} docentes\n• ${data.aulas_cargadas ?? data.aulas ?? 0} aulas\n• ${data.sesiones_lectivas ?? 0} sesiones lectivas`);
    } catch (err) {
      alert(`Error al cargar .xghc: ${err.message}`);
    } finally {
      if (btnEjecutar) {
        btnEjecutar.disabled = false;
        btnEjecutar.innerHTML = '<i class="fa-solid fa-upload"></i><span>Cargar en Base de Datos</span>';
      }
    }
  });
}

function setupModalNuevoPortal() {
  const modal = document.getElementById('modalNuevo');
  const btnAbrir = document.getElementById('btnPortalNuevoXghc');
  const btnCancelar = document.getElementById('btnCancelarNuevo');
  const input = document.getElementById('inputConfirmarBorrar');
  const btnConfirmar = document.getElementById('btnConfirmarBorrar');

  btnAbrir?.addEventListener('click', () => {
    if (input) input.value = '';
    if (btnConfirmar) {
      btnConfirmar.disabled = true;
      btnConfirmar.classList.add('opacity-40', 'cursor-not-allowed');
    }
    modal?.classList.remove('hidden');
    input?.focus();
  });

  btnCancelar?.addEventListener('click', () => modal?.classList.add('hidden'));

  input?.addEventListener('input', (e) => {
    const valido = e.target.value.trim() === 'Borrar';
    if (btnConfirmar) {
      btnConfirmar.disabled = !valido;
      btnConfirmar.classList.toggle('opacity-40', !valido);
      btnConfirmar.classList.toggle('cursor-not-allowed', !valido);
    }
  });

  btnConfirmar?.addEventListener('click', async () => {
    if (btnConfirmar.disabled) return;
    try {
      btnConfirmar.disabled = true;
      btnConfirmar.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i><span>Borrando...</span>';
      const res = await fetch('/api/preparacion/nuevo', { method: 'POST' });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Error al reiniciar tablas');
      modal?.classList.add('hidden');
      await cargarEstadoPortal();
      alert('Base de datos de preparación reiniciada. Se han vaciado todas las tablas para iniciar un nuevo .xghc.');
    } catch (err) {
      alert(`Error al reiniciar: ${err.message}`);
    } finally {
      if (btnConfirmar) {
        btnConfirmar.disabled = false;
        btnConfirmar.innerHTML = '<i class="fa-solid fa-trash-can"></i><span>Borrar y Crear Nuevo</span>';
      }
    }
  });
}

function setupModalImportarXrhoPortal() {
  const modal = document.getElementById('modalImportar');
  const btnAbrir = document.getElementById('btnPortalImportarXrho');
  const btnCerrar = document.getElementById('btnCerrarModalImportar');
  const btnCancelar = document.getElementById('btnCancelarModalImportar');
  const form = document.getElementById('formImportar');
  const fileInput = document.getElementById('inputArchivoXrho');
  const codInput = document.getElementById('inputCodigoVersion');
  const notasInput = document.getElementById('inputNotasVersion');
  const btnSubmit = document.getElementById('btnSubmitImportar');

  btnAbrir?.addEventListener('click', () => {
    form?.reset();
    modal?.classList.remove('hidden');
  });
  btnCerrar?.addEventListener('click', () => modal?.classList.add('hidden'));
  btnCancelar?.addEventListener('click', () => modal?.classList.add('hidden'));

  form?.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!fileInput?.files?.length) {
      alert('Por favor, selecciona un archivo .xrho');
      return;
    }

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    if (codInput?.value.trim()) formData.append('codigo', codInput.value.trim());
    if (notasInput?.value.trim()) formData.append('notas', notasInput.value.trim());

    if (btnSubmit) {
      btnSubmit.disabled = true;
      btnSubmit.innerHTML = '<i class="fa-solid fa-spinner fa-spin mr-1"></i><span>Procesando...</span>';
    }
    try {
      const res = await fetch('/api/versiones/importar', { method: 'POST', body: formData });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Error en la importación');
      modal?.classList.add('hidden');
      await cargarEstadoPortal();
      alert(`¡Horario de auditoría importado con éxito!\nVersión: ${data.codigo}\nProfesores: ${data.profesores}\nGrupos: ${data.grupos}\nAulas: ${data.aulas}`);
    } catch (err) {
      alert(`Error al importar .xrho: ${err.message}`);
    } finally {
      if (btnSubmit) {
        btnSubmit.disabled = false;
        btnSubmit.innerHTML = '<i class="fa-solid fa-cloud-arrow-up"></i><span>Procesar e Importar</span>';
      }
    }
  });
}
