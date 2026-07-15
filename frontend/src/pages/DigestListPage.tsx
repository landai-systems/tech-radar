import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, DigestSummary } from "../api/client";
import { isDigestRead } from "../lib/readState";
import { useI18n } from "../i18n/I18nProvider";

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

  useEffect(() => {
    api
      .listDigests()
      .then(setDigests)
      .catch((err) => setError(String(err)));
  }, []);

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
          <ul className="digest-list">
            {digests.map((d) => {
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
                    {d.preview && <p className="digest-card-preview">{d.preview}</p>}
                  </Link>
                </li>
              );
            })}
          </ul>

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
