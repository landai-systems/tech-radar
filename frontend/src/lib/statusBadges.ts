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
