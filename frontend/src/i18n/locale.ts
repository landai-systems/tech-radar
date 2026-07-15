export type Locale = "de" | "en" | "zh";

export const LOCALES: Locale[] = ["de", "en", "zh"];

export const LOCALE_LABELS: Record<Locale, string> = {
  de: "Deutsch",
  en: "English",
  zh: "中文",
};

const STORAGE_KEY = "longevity-radar:locale";

function isLocale(value: string): value is Locale {
  return (LOCALES as string[]).includes(value);
}

export function detectInitialLocale(): Locale {
  const stored = localStorage.getItem(STORAGE_KEY);
  if (stored && isLocale(stored)) return stored;

  const browserLangs = navigator.languages ?? [navigator.language];
  for (const lang of browserLangs) {
    const prefix = lang.slice(0, 2).toLowerCase();
    if (isLocale(prefix)) return prefix;
  }
  return "en";
}

export function storeLocale(locale: Locale): void {
  localStorage.setItem(STORAGE_KEY, locale);
}

export function nextLocale(current: Locale): Locale {
  return LOCALES[(LOCALES.indexOf(current) + 1) % LOCALES.length];
}
