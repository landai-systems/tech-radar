import { useEffect, useState } from "react";
import { applyTheme, getStoredTheme, nextTheme, setStoredTheme, ThemePreference } from "../lib/theme";
import { useI18n } from "../i18n/I18nProvider";

const ICONS: Record<ThemePreference, string> = {
  system: "◐",
  light: "☀",
  dark: "☾",
};

export default function ThemeToggle() {
  const { t } = useI18n();
  const [preference, setPreference] = useState<ThemePreference>(() => getStoredTheme());

  useEffect(() => {
    applyTheme(preference);
  }, []);

  function handleClick() {
    const next = nextTheme(preference);
    setStoredTheme(next);
    setPreference(next);
  }

  const label = t.nav.themeLabel[preference];

  return (
    <button type="button" className="icon-button" onClick={handleClick} title={label} aria-label={label}>
      {ICONS[preference]}
    </button>
  );
}
