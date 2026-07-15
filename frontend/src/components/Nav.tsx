import { Link, useLocation } from "react-router-dom";
import ThemeToggle from "./ThemeToggle";
import LocaleSwitcher from "./LocaleSwitcher";
import { useI18n } from "../i18n/I18nProvider";

export default function Nav() {
  const location = useLocation();
  const { t } = useI18n();
  const isMac = typeof navigator !== "undefined" && /Mac/.test(navigator.platform);

  return (
    <nav className="nav">
      <Link to="/" className="nav-brand">
        <img src="/brand/landai-mark.png" className="nav-brand-mark" alt="" aria-hidden="true" />
        Tech Radar
      </Link>
      <div className="nav-right">
        <div className="nav-links">
          <Link to="/" className={location.pathname === "/" ? "active" : undefined}>
            {t.nav.home}
          </Link>
          <Link to="/digests" className={location.pathname === "/digests" ? "active" : undefined}>
            {t.nav.digests}
          </Link>
          <Link to="/query" className={location.pathname === "/query" ? "active" : undefined}>
            {t.nav.askQuestion}
          </Link>
          <Link to="/about" className={location.pathname === "/about" ? "active" : undefined}>
            {t.nav.about}
          </Link>
        </div>
        <span className="kbd-hint" title={t.nav.commandPaletteHint}>
          {isMac ? "⌘" : "Ctrl"}K
        </span>
        <LocaleSwitcher />
        <ThemeToggle />
      </div>
    </nav>
  );
}
