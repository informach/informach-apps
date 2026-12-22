import { LocalNotifications, Weekday } from "@capacitor/local-notifications";
import { noAparelho } from "./plataforma";

/** Os ids 1 a 7 são os lembretes de domingo a sábado. */
const IDS = [1, 2, 3, 4, 5, 6, 7];
const DIAS: Weekday[] = [
  Weekday.Sunday,
  Weekday.Monday,
  Weekday.Tuesday,
  Weekday.Wednesday,
  Weekday.Thursday,
  Weekday.Friday,
  Weekday.Saturday,
];

/**
 * O lembrete do app web era um e-mail; aqui é uma notificação do próprio celular, nos dias
 * marcados (bit 0 = domingo), na hora escolhida. Devolve false se a pessoa negou a permissão.
 */
export async function agendarLembretes(dias: number, hora: number): Promise<boolean> {
  if (!noAparelho()) return true;
  await LocalNotifications.cancel({ notifications: IDS.map((id) => ({ id })) });
  if (!dias) return true;
  const permissao = await LocalNotifications.requestPermissions();
  if (permissao.display !== "granted") return false;
  await LocalNotifications.schedule({
    notifications: DIAS.flatMap((weekday, i) =>
      dias & (1 << i)
        ? [
            {
              id: IDS[i] as number,
              title: "Bora treinar?",
              body: "O treino de hoje está esperando. Bastam alguns minutos.",
              schedule: { on: { weekday, hour: hora, minute: 0 } },
              // um lembrete de treino não precisa do minuto exato: sem isso o Android pede a
              // permissão de "Alarmes e lembretes" numa tela de configurações
              isExactNotification: false,
            },
          ]
        : [],
    ),
  });
  return true;
}
