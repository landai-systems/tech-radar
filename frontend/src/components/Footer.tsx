import { Link } from "react-router-dom";
import { useI18n } from "../i18n/I18nProvider";

export default function Footer() {
  const { t } = useI18n();
  const [builtByBefore, builtByAfter] = t.footer.builtBy.split("{{name}}");

  return (
    <footer className="footer">
      <div className="footer-links">
        <Link to="/impressum">{t.footer.impressum}</Link>
        <span aria-hidden="true">·</span>
        <Link to="/datenschutz">{t.footer.datenschutz}</Link>
        <span aria-hidden="true">·</span>
        <Link to="/agb">{t.footer.agb}</Link>
      </div>
      <a
        href="https://github.com/landai-systems"
        target="_blank"
        rel="noopener noreferrer"
        className="footer-brand"
      >
        <img src="/brand/landai-mark.png" alt="" aria-hidden="true" />
        <span>
          {builtByBefore}
          <strong>LandAI Systems</strong>
          {builtByAfter}
        </span>
      </a>
      <div className="footer-copyright">
        {t.footer.copyright.replace("{{year}}", String(new Date().getFullYear()))}
      </div>
    </footer>
  );
}
