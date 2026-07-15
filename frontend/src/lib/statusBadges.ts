import { Dictionary } from "../i18n/dictionary";

export interface BadgeSpec {
  label: string;
  className: string;
  icon: string;
}

const FALLBACK = (raw: string): BadgeSpec => ({
  label: raw.replace(/_/g, " "),
  className: "badge badge-neutral",
  icon: "•",
});

export function hypeRiskBadge(raw: string, badges: Dictionary["badges"]): BadgeSpec {
  const map: Record<string, BadgeSpec> = {
    low: { label: badges.lowHype, className: "badge badge-good", icon: "✓" },
    medium: { label: badges.mediumHype, className: "badge badge-warning", icon: "▲" },
    high: { label: badges.highHype, className: "badge badge-critical", icon: "▲" },
  };
  return map[raw] ?? FALLBACK(raw);
}

export function peerReviewBadge(raw: string, badges: Dictionary["badges"]): BadgeSpec {
  const map: Record<string, BadgeSpec> = {
    peer_reviewed: { label: badges.peerReviewed, className: "badge badge-good", icon: "✓" },
    preprint: { label: badges.preprint, className: "badge badge-warning", icon: "○" },
  };
  return map[raw] ?? FALLBACK(raw);
}

export function reproducibilityBadge(raw: string, badges: Dictionary["badges"]): BadgeSpec {
  const map: Record<string, BadgeSpec> = {
    code_and_data_available: { label: badges.codeAndDataAvailable, className: "badge badge-good", icon: "✓" },
    code_available: { label: badges.codeAvailable, className: "badge badge-good", icon: "✓" },
    promised: { label: badges.reproducibilityPromised, className: "badge badge-warning", icon: "○" },
    not_available: { label: badges.notReproducible, className: "badge badge-critical", icon: "▲" },
  };
  return map[raw] ?? FALLBACK(raw);
}

const DOMAIN_CLASS: Record<string, string> = {
  ai: "badge-domain-ai",
  nuclear_fusion: "badge-domain-nuclear_fusion",
  robotics: "badge-domain-robotics",
  quantum_computing: "badge-domain-quantum_computing",
};

export function domainBadge(raw: string, domains: Dictionary["domains"]): BadgeSpec {
  const label = (domains as unknown as Record<string, string>)[raw] ?? raw.replace(/_/g, " ");
  const className = DOMAIN_CLASS[raw];
  return className ? { label, className: `badge ${className}`, icon: "" } : FALLBACK(raw);
}
