// Toggle de tema com persistência em localStorage
(function () {
  const btn = document.getElementById('toggle-tema');
  if (!btn) return;
  btn.addEventListener('click', () => {
    const isDark = document.documentElement.classList.toggle('dark');
    localStorage.setItem('tema', isDark ? 'dark' : 'light');
  });
})();

// Toast helper — disparado por evento HTMX ou chamada direta
function mostrarToast(mensagem, tipo = 'sucesso') {
  const container = document.getElementById('toast-container');
  const cores = {
    sucesso: 'bg-emerald-600 text-white',
    erro: 'bg-rose-600 text-white',
    info: 'bg-zinc-800 text-white',
  };
  const el = document.createElement('div');
  el.className = `${cores[tipo] || cores.info} px-4 py-3 rounded-lg shadow-lg
                  text-sm font-medium animate-[slide-in_0.2s_ease-out]
                  flex items-center gap-2`;
  el.textContent = mensagem;
  container.appendChild(el);
  setTimeout(() => {
    el.style.transition = 'opacity 0.3s';
    el.style.opacity = '0';
    setTimeout(() => el.remove(), 300);
  }, 3000);
}

// Liga eventos HX-Trigger emitidos pelo backend a toasts
document.body.addEventListener('livro-criado', () =>
  mostrarToast('Livro cadastrado com sucesso', 'sucesso')
);
document.body.addEventListener('livro-atualizado', () =>
  mostrarToast('Livro atualizado', 'sucesso')
);
document.body.addEventListener('livro-deletado', () =>
  mostrarToast('Livro removido', 'sucesso')
);

// Animação slide-in via Tailwind keyframes
const style = document.createElement('style');
style.textContent = `
  @keyframes slide-in {
    from { transform: translateX(100%); opacity: 0; }
    to   { transform: translateX(0);    opacity: 1; }
  }
`;
document.head.appendChild(style);
