import type { Intensidade } from "@/features/treino/catalog/workouts";
import { assertAllowed } from "@/lib/errors";
import { executar, type Tx, transacao } from "~/banco/banco";

export interface PreferenciasDoPerfil {
  intensity?: Intensidade;
  weeklyGoal?: number;
  minutesPref?: number | null;
  onboarded?: boolean;
}

/** Grava o jeito de treinar do perfil. */
export async function salvarPreferencias(
  userId: string,
  id: string,
  p: PreferenciasDoPerfil,
  tx?: Tx,
): Promise<void> {
  if (!tx) return transacao((t) => salvarPreferencias(userId, id, p, t));
  const mudancas: [string, unknown][] = [];
  if (p.intensity) mudancas.push(["intensity", p.intensity]);
  if (p.weeklyGoal) mudancas.push(["weekly_goal", p.weeklyGoal]);
  if (p.minutesPref !== undefined) mudancas.push(["minutes_pref", p.minutesPref]);
  if (p.onboarded) mudancas.push(["onboarded_at", Date.now()]);
  const campos = mudancas.map(([coluna]) => `${coluna} = ?`);
  const valores = mudancas.map(([, valor]) => valor);
  const n = campos.length
    ? await executar(`UPDATE profiles SET ${campos.join(", ")} WHERE id = ?`, [...valores, id], tx)
    : 1;
  assertAllowed(n, "PROFILE", "Perfil não encontrado.");
}
