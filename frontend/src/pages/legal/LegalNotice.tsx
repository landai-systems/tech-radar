import { useI18n } from "../../i18n/I18nProvider";

export default function LegalNotice() {
  const { t, locale } = useI18n();

  return (
    <>
      <p className="legal-draft-notice">
        <strong>{locale === "de" ? "Hinweis:" : locale === "zh" ? "提示：" : "Note:"}</strong>{" "}
        {t.legal.draftNotice}
      </p>
      {locale !== "de" && <p className="legal-translation-notice">{t.legal.translationNotice}</p>}
    </>
  );
}
