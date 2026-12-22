import type { CapacitorConfig } from "@capacitor/cli";

const config: CapacitorConfig = {
  appId: "br.com.informach.boratreinar",
  appName: "Bora Treinar",
  webDir: "dist",
  backgroundColor: "#0B0D10",
  android: { allowMixedContent: false, webContentsDebuggingEnabled: false },
  plugins: {
    // ícones claros nas barras do sistema, sobre o fundo escuro do app
    SystemBars: { style: "DARK" },
    CapacitorSQLite: { androidIsEncryption: false },
    LocalNotifications: { iconColor: "#C8FF2E" },
  },
};

export default config;
