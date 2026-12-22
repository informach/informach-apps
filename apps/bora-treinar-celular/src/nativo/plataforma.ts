import { Capacitor } from "@capacitor/core";

/** Dentro do APK (e não no navegador do desenvolvimento). */
export const noAparelho = () => Capacitor.isNativePlatform();
