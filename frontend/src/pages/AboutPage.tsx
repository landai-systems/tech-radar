import { useI18n } from "../i18n/I18nProvider";

export default function AboutPage() {
  const { t } = useI18n();

  return (
    <div className="about-statement">
      <h1>{t.about.title}</h1>
      {t.about.paragraphs.map((paragraph, index) => (
        <p key={index}>{paragraph}</p>
      ))}
    </div>
  );
}
