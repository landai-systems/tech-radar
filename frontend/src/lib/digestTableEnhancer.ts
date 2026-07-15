import { Dictionary } from "../i18n/dictionary";
import { domainBadge, hypeRiskBadge, peerReviewBadge, reproducibilityBadge } from "./statusBadges";

const COLLAPSE_THRESHOLD = 5;

type BadgeKind = "hype" | "status" | "reproducibility";

function badgeSpanHTML(raw: string, kind: BadgeKind, badges: Dictionary["badges"]): string {
  const spec =
    kind === "hype" ? hypeRiskBadge(raw, badges) : kind === "status" ? peerReviewBadge(raw, badges) : reproducibilityBadge(raw, badges);
  return `<span class="${spec.className}"><span aria-hidden="true">${spec.icon}</span>${spec.label}</span>`;
}

function findColumnIndex(headerCells: HTMLTableCellElement[], match: RegExp): number {
  return headerCells.findIndex((cell) => match.test(cell.textContent ?? ""));
}

const DOMAIN_HEADING_PATTERN = /^\[([a-z_]+)\]\s*/i;
const DOMAIN_SLUG_TO_KEY: Record<string, keyof Dictionary["domains"]> = {
  ai: "ai",
  "nuclear fusion": "nuclear_fusion",
  robotics: "robotics",
  "quantum computing": "quantum_computing",
};

/** Turns a `## [AI] Some title` digest heading into a domain badge followed
 * by the plain title text, instead of showing the raw bracket syntax. */
function enhanceDomainHeadings(container: HTMLElement, domains: Dictionary["domains"]): void {
  const headings = Array.from(container.querySelectorAll("h2"));
  headings.forEach((heading) => {
    const text = heading.textContent ?? "";
    const match = DOMAIN_HEADING_PATTERN.exec(text);
    if (!match) return;
    const domainLabel = match[1].trim().toLowerCase();
    const domainKey = DOMAIN_SLUG_TO_KEY[domainLabel] ?? domainLabel.replace(/ /g, "_");
    const spec = domainBadge(domainKey, domains);
    const restOfTitle = text.slice(match[0].length);
    heading.innerHTML = `<span class="${spec.className}">${spec.label}</span> ${restOfTitle}`;
  });
}

/** Post-processes already-sanitized digest HTML: turns plain-text rigor
 * table cells into color+icon+label badges, prefixes theme headings with a
 * domain badge, and makes long tables collapsible so a reader isn't
 * confronted with a wall of rows. Runs on already-sanitized DOM -- it only
 * rewrites cell/heading innerHTML using a fixed internal badge vocabulary,
 * never inserts caller-controlled markup. */
export function enhanceDigestMarkdown(
  container: HTMLElement,
  key: string,
  strings: Dictionary["tableEnhancer"],
  badges: Dictionary["badges"],
  domains: Dictionary["domains"]
): void {
  // Idempotency guard, keyed by digest date + locale: React 18 StrictMode
  // double-invokes effects in dev (and dangerouslySetInnerHTML doesn't reset
  // the DOM if the HTML string's *value* is unchanged, since JS string
  // equality is by value) -- without this guard a second invocation on the
  // already-enhanced DOM inserted a second toggle button per table, observed
  // in manual verification. Keying by digest date (rather than a plain
  // boolean) still lets re-enhancement run when the container is reused for
  // a *different* digest, or when the locale (and thus badge/toggle text)
  // changes while viewing the same digest.
  const enhancementKey = `${key}:${badges.lowHype}`;
  if (container.dataset.enhancedFor === enhancementKey) return;
  container.dataset.enhancedFor = enhancementKey;

  enhanceDomainHeadings(container, domains);

  const tables = Array.from(container.querySelectorAll("table"));

  tables.forEach((table, tableIndex) => {
    const headerCells = Array.from(table.querySelectorAll("thead th")) as HTMLTableCellElement[];
    const hypeIndex = findColumnIndex(headerCells, /hype/i);
    const statusIndex = findColumnIndex(headerCells, /status/i);
    const reproducibilityIndex = findColumnIndex(headerCells, /reproducib/i);

    const rows = Array.from(table.querySelectorAll("tbody tr"));
    rows.forEach((row) => {
      const cells = row.querySelectorAll("td");
      if (hypeIndex >= 0 && cells[hypeIndex]) {
        const raw = cells[hypeIndex].textContent?.trim() ?? "";
        cells[hypeIndex].innerHTML = badgeSpanHTML(raw, "hype", badges);
      }
      if (statusIndex >= 0 && cells[statusIndex]) {
        const raw = cells[statusIndex].textContent?.trim() ?? "";
        cells[statusIndex].innerHTML = badgeSpanHTML(raw, "status", badges);
      }
      if (reproducibilityIndex >= 0 && cells[reproducibilityIndex]) {
        const raw = cells[reproducibilityIndex].textContent?.trim() ?? "";
        cells[reproducibilityIndex].innerHTML = badgeSpanHTML(raw, "reproducibility", badges);
      }
    });

    if (rows.length > COLLAPSE_THRESHOLD) {
      const tableId = `digest-table-${tableIndex}`;
      table.id = tableId;
      table.dataset.collapsed = "true";

      const toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "theme-table-toggle";
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-controls", tableId);
      toggle.innerHTML = `<span class="chevron">▸</span> ${strings.showPapers(rows.length)}`;
      toggle.addEventListener("click", () => {
        const collapsed = table.dataset.collapsed === "true";
        table.dataset.collapsed = collapsed ? "false" : "true";
        toggle.setAttribute("aria-expanded", collapsed ? "true" : "false");
        toggle.innerHTML = collapsed
          ? `<span class="chevron">▸</span> ${strings.hidePapers}`
          : `<span class="chevron">▸</span> ${strings.showPapers(rows.length)}`;
      });

      table.parentElement?.insertBefore(toggle, table);
    }
  });
}
