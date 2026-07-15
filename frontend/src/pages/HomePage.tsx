import { Link } from "react-router-dom";
import { domainBadge } from "../lib/statusBadges";
import { useI18n } from "../i18n/I18nProvider";

const DOMAINS = ["ai", "nuclear_fusion", "robotics", "quantum_computing"] as const;

function RadarMark() {
  return (
    <svg
      className="radar-mark"
      viewBox="0 0 120 120"
      width="88"
      height="88"
      role="img"
      aria-label="Tech Radar"
    >
      <circle cx="60" cy="60" r="52" className="radar-ring" />
      <circle cx="60" cy="60" r="34" className="radar-ring" />
      <circle cx="60" cy="60" r="16" className="radar-ring" />
      <line x1="60" y1="60" x2="60" y2="8" className="radar-sweep" />
      <circle cx="88" cy="34" r="4" className="radar-blip" />
      <circle cx="34" cy="78" r="3" className="radar-blip" />
      <circle cx="60" cy="60" r="3.5" className="radar-center" />
    </svg>
  );
}

export default function HomePage() {
  const { t } = useI18n();

  return (
    <div className="home-page">
      <section className="hero hero-split">
        <div>
          <h1>{t.home.heroTitle}</h1>
          <p className="tagline">{t.home.heroTagline}</p>
          <div className="hero-ctas">
            <Link to="/digests" className="btn-primary">
              {t.home.ctaDigests}
            </Link>
            <Link to="/query" className="btn-secondary">
              {t.home.ctaQuery}
            </Link>
          </div>
        </div>
        <RadarMark />
      </section>

      <h2 className="section-title">{t.home.whatTitle}</h2>
      <p>{t.home.whatBody}</p>

      <h2 className="section-title">{t.home.pipelineTitle}</h2>
      <div className="pipeline">
        {t.home.pipelineStages.map((stage, index) => (
          <div className="pipeline-stage" key={stage.title}>
            <span className="pipeline-step">{index + 1}</span>
            <h3>{stage.title}</h3>
            <p>{stage.body}</p>
          </div>
        ))}
      </div>

      <h2 className="section-title">{t.home.previewTitle}</h2>
      <div className="preview-card">
        <div className="preview-card-title">{t.home.previewPaper}</div>
        <div className="preview-card-meta">
          <span className="muted">press_release</span>
          <span className="muted">·</span>
          <span className="muted">industry_product_team</span>
          <span className="badge badge-critical">
            <span aria-hidden="true">▲</span>
            {t.badges.notReproducible}
          </span>
          <span className="badge badge-critical">
            <span aria-hidden="true">▲</span>
            {t.badges.highHype}
          </span>
        </div>
      </div>

      <h2 className="section-title">{t.home.sourcesTitle}</h2>
      <div className="source-pills">
        {DOMAINS.map((domain) => {
          const spec = domainBadge(domain, t.domains);
          return (
            <span className={spec.className} key={domain}>
              {spec.label}
            </span>
          );
        })}
      </div>

      <h2 className="section-title">{t.home.whyTitle}</h2>
      <div className="feature-grid">
        {t.home.whyItems.map((item) => (
          <div className="feature-card" key={item.title}>
            <h3>{item.title}</h3>
            <p>{item.body}</p>
          </div>
        ))}
      </div>

      <h2 className="section-title">{t.home.audienceTitle}</h2>
      <div className="feature-grid">
        {t.home.audienceItems.map((item) => (
          <div className="feature-card" key={item.title}>
            <h3>{item.title}</h3>
            <p>{item.body}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
