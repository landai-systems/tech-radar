import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api, DigestSummary } from "../api/client";
import { isDigestRead } from "../lib/readState";
import { domainBadge } from "../lib/statusBadges";
import { useI18n } from "../i18n/I18nProvider";

const DOMAIN_ORDER = ["ai", "nuclear_fusion", "robotics", "quantum_computing"] as const;

function SkeletonList() {
  return (
    <div>
      <div className="skeleton skeleton-card" />
      <div className="skeleton skeleton-card" />
      <div className="skeleton skeleton-card" />
    </div>
  );
}

export default function DigestListPage() {
  const { t } = useI18n();
  const [digests, setDigests] = useState<DigestSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeDomain, setActiveDomain] = useState<string | null>(null);

  useEffect(() => {
    api
      .listDigests()
      .then(setDigests)
      .catch((err) => setError(String(err)));
  }, []);

  const availableDomains = useMemo(() => {
    if (!digests) return [];
    const present = new Set(digests.flatMap((d) => d.domains));
    return DOMAIN_ORDER.filter((domain) => present.has(domain));
  }, [digests]);

  const filteredDigests = useMemo(() => {
    if (!digests) return null;
    if (!activeDomain) return digests;
    return digests.filter((d) => d.domains.includes(activeDomain));
  }, [digests, activeDomain]);

  if (error) return (
    <p className="error">
      {t.digestList.loadError}: {error}
    </p>
  );

  return (
    <div>
      <h1>{t.digestList.title}</h1>

      {digests === null && <SkeletonList />}

      {digests !== null && digests.length === 0 && <p className="muted">{t.digestList.empty}</p>}

      {digests !== null && digests.length > 0 && (
        <>
          {availableDomains.length > 1 && (
            <div className="domain-filter-row" role="group" aria-label={t.digestList.filterHint}>
              <button
                type="button"
                className={`chip${activeDomain === null ? " chip-active" : ""}`}
                aria-pressed={activeDomain === null}
                onClick={() => setActiveDomain(null)}
              >
                {t.domains.allDomains}
              </button>
              {availableDomains.map((domain) => (
                <button
                  key={domain}
                  type="button"
                  className={`chip${activeDomain === domain ? " chip-active" : ""}`}
                  aria-pressed={activeDomain === domain}
                  onClick={() => setActiveDomain(domain)}
                >
                  {t.domains[domain]}
                </button>
              ))}
            </div>
          )}

          {filteredDigests !== null && filteredDigests.length === 0 && (
            <p className="muted">{t.digestList.noneInDomain}</p>
          )}

          {filteredDigests !== null && filteredDigests.length > 0 && (
            <ul className="digest-list">
              {filteredDigests.map((d) => {
                const unread = !isDigestRead(d.digest_date);
                return (
                  <li key={d.digest_date}>
                    <Link to={`/digest/${d.digest_date}`} className="digest-card">
                      <div className="digest-card-head">
                        <span className="digest-card-date">
                          {unread && <span className="unread-dot" aria-label={t.digestList.unread} title={t.digestList.unread} />}
                          {d.digest_date}
                        </span>
                        <span className="muted">{t.digestList.themes(d.theme_count)}</span>
                      </div>
                      {d.domains.length > 0 && (
                        <div className="digest-card-domains">
                          {d.domains.map((domain) => {
                            const spec = domainBadge(domain, t.domains);
                            return (
                              <span key={domain} className={spec.className}>
                                {spec.label}
                              </span>
                            );
                          })}
                        </div>
                      )}
                      {d.preview && <p className="digest-card-preview">{d.preview}</p>}
                    </Link>
                  </li>
                );
              })}
            </ul>
          )}

          <div className="stat-row">
            <div className="stat-tile">
              <span className="value">{digests.length}</span>
              <span className="label">{t.digestList.statArchived}</span>
            </div>
            <div className="stat-tile">
              <span className="value">{digests.reduce((sum, d) => sum + d.theme_count, 0)}</span>
              <span className="label">{t.digestList.statThemes}</span>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
