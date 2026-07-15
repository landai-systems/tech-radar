import { createContext, ReactNode, useContext, useEffect, useState } from "react";
import { Dictionary } from "./dictionary";
import { detectInitialLocale, Locale, storeLocale } from "./locale";
import { de } from "./translations/de";
import { en } from "./translations/en";
import { zh } from "./translations/zh";

const DICTIONARIES: Record<Locale, Dictionary> = { de, en, zh };

interface I18nContextValue {
  locale: Locale;
  setLocale: (locale: Locale) => void;
  t: Dictionary;
}

const I18nContext = createContext<I18nContextValue | null>(null);

export function I18nProvider({ children }: { children: ReactNode }) {
  const [locale, setLocaleState] = useState<Locale>(() => detectInitialLocale());

  useEffect(() => {
    document.documentElement.lang = locale;
  }, [locale]);

  function setLocale(next: Locale) {
    storeLocale(next);
    setLocaleState(next);
  }

  return (
    <I18nContext.Provider value={{ locale, setLocale, t: DICTIONARIES[locale] }}>{children}</I18nContext.Provider>
  );
}

export function useI18n(): I18nContextValue {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error("useI18n must be used within I18nProvider");
  return ctx;
}
