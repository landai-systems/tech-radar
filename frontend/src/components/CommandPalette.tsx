import { useEffect, useMemo, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, DigestSummary } from "../api/client";
import { useI18n } from "../i18n/I18nProvider";

interface Command {
  id: string;
  label: string;
  hint?: string;
  action: () => void;
}

export default function CommandPalette() {
  const { t } = useI18n();
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [activeIndex, setActiveIndex] = useState(0);
  const [digests, setDigests] = useState<DigestSummary[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();

  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      const isModK = (event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k";
      if (isModK) {
        event.preventDefault();
        setOpen((current) => !current);
      } else if (event.key === "Escape" && open) {
        setOpen(false);
      }
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [open]);

  useEffect(() => {
    if (open) {
      setQuery("");
      setActiveIndex(0);
      inputRef.current?.focus();
      api.listDigests(10).then(setDigests).catch(() => setDigests([]));
    }
  }, [open]);

  const commands = useMemo<Command[]>(() => {
    const base: Command[] = [
      { id: "nav-home", label: t.commandPalette.goToHome, action: () => navigate("/") },
      { id: "nav-digests", label: t.commandPalette.goToDigests, action: () => navigate("/digests") },
      { id: "nav-query", label: t.commandPalette.askQuestion, action: () => navigate("/query") },
      { id: "nav-about", label: t.commandPalette.goToAbout, action: () => navigate("/about") },
    ];
    const digestCommands: Command[] = digests.map((d) => ({
      id: `digest-${d.digest_date}`,
      label: t.commandPalette.openDigest(d.digest_date),
      hint: t.commandPalette.themesHint(d.theme_count),
      action: () => navigate(`/digest/${d.digest_date}`),
    }));
    return [...base, ...digestCommands];
  }, [digests, navigate, t]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return commands;
    return commands.filter((c) => c.label.toLowerCase().includes(q));
  }, [commands, query]);

  function runCommand(command: Command) {
    command.action();
    setOpen(false);
  }

  function handleKeyDownInInput(event: React.KeyboardEvent) {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      setActiveIndex((i) => Math.min(i + 1, filtered.length - 1));
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      setActiveIndex((i) => Math.max(i - 1, 0));
    } else if (event.key === "Enter" && filtered[activeIndex]) {
      event.preventDefault();
      runCommand(filtered[activeIndex]);
    }
  }

  if (!open) return null;

  return (
    <div className="cmdk-backdrop" onClick={() => setOpen(false)}>
      <div className="cmdk-panel" onClick={(e) => e.stopPropagation()}>
        <input
          ref={inputRef}
          className="cmdk-input"
          placeholder={t.commandPalette.placeholder}
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setActiveIndex(0);
          }}
          onKeyDown={handleKeyDownInInput}
        />
        <div className="cmdk-list">
          {filtered.length === 0 && <div className="cmdk-empty">{t.commandPalette.noMatches}</div>}
          {filtered.map((command, index) => (
            <div
              key={command.id}
              className={`cmdk-item${index === activeIndex ? " active" : ""}`}
              onMouseEnter={() => setActiveIndex(index)}
              onClick={() => runCommand(command)}
            >
              <span>{command.label}</span>
              {command.hint && <span className="muted">{command.hint}</span>}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
