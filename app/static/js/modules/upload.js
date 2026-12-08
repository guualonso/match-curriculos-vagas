import { icone } from './icones.js';
import { show, hide, showToast } from './ui.js';

const EXTS  = ['pdf', 'docx', 'txt'];
export const ICONS = {
  pdf: icone('file-text', 'arquivo-pdf'),
  docx: icone('file-text', 'arquivo-docx'),
  txt: icone('file-text', 'arquivo-txt'),
};

export function validarExtensao(arquivo) {
  const ext = arquivo.name.split('.').pop().toLowerCase();
  return EXTS.includes(ext) ? ext : null;
}

export function setupUploadSimples(dropId, inputId, iconId, nameId, removeId, onFile) {
  const drop   = document.querySelector(`#${dropId}`);
  const input  = document.querySelector(`#${inputId}`);
  const info   = drop?.nextElementSibling;
  const icon   = document.querySelector(`#${iconId}`);
  const name   = document.querySelector(`#${nameId}`);
  const remove = document.querySelector(`#${removeId}`);
  if (!drop || !input) return () => null;

  let arquivo = null;

  function setFile(f) {
    if (!f) return;
    const ext = validarExtensao(f);
    if (!ext) { showToast('Formato não suportado.', 'error'); return; }
    arquivo = f;
    if (icon) icon.innerHTML = ICONS[ext] || ICONS.txt;
    if (name) name.textContent = f.name;
    hide(drop);
    if (info) show(info);
    onFile(f);
  }

  input.addEventListener('change', e => setFile(e.target.files[0]));

  drop.addEventListener('click', e => {
    if (e.target.closest('label')) return;
    input.click();
  });

  remove?.addEventListener('click', () => {
    arquivo = null;
    input.value = '';
    if (info) hide(info);
    show(drop);
    onFile(null);
  });

  ['dragover', 'dragenter'].forEach(ev =>
    drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.add('drag-over'); }));

  ['dragleave', 'drop'].forEach(ev =>
    drop.addEventListener(ev, e => {
      e.preventDefault();
      drop.classList.remove('drag-over');
      if (ev === 'drop') setFile(e.dataTransfer.files[0]);
    }));

  return () => arquivo;
}
