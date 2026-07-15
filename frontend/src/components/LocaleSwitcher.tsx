import { useI18n } from "../i18n/I18nProvider";
import { LOCALE_LABELS, nextLocale } from "../i18n/locale";

export default function LocaleSwitcher() {
  const { locale, setLocale } = useI18n();

  return (
    <button
      type="button"
      className="icon-button locale-button"
      onClick={() => setLocale(nextLocale(locale))}
      title={`Language: ${LOCALE_LABELS[locale]}`}
      aria-label={`Language: ${LOCALE_LABELS[locale]}`}
    >
      {locale.toUpperCase()}
    </button>
  );
}
