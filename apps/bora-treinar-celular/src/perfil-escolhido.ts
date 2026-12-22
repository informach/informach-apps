/** O perfil escolhido em "Quem vai treinar?" (no app web, um cookie). */
const CHAVE = "bt-perfil";

export const perfilEscolhido = () => localStorage.getItem(CHAVE);
export const lembrarPerfil = (id: string) => localStorage.setItem(CHAVE, id);
export function esquecerPerfil(id?: string) {
  if (!id || localStorage.getItem(CHAVE) === id) localStorage.removeItem(CHAVE);
}
