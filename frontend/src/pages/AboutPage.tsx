import { Link } from "react-router-dom";
import { useI18n } from "../i18n/I18nProvider";

export default function AboutPage() {
  const { t } = useI18n();

  return (
    <div className="about-page">
      <section className="hero">
        <h1>{t.about.title}</h1>
        <p className="tagline">{t.about.tagline}</p>
        <div className="hero-ctas">
          <Link to="/digests" className="btn-primary">
            {t.home.ctaDigests}
          </Link>
          <Link to="/query" className="btn-secondary">
            {t.home.ctaQuery}
          </Link>
        </div>
      </section>

      <div className="stat-row">
        {t.about.stats.map((stat) => (
          <div className="stat-tile" key={stat.label}>
            <span className="value">{stat.value}</span>
            <span className="label">{stat.label}</span>
          </div>
        ))}
      </div>

      <h2 className="section-title">{t.about.pillarsTitle}</h2>
      <div className="feature-grid">
        {t.about.pillars.map((item) => (
          <div className="feature-card" key={item.title}>
            <h3>{item.title}</h3>
            <p>{item.body}</p>
          </div>
        ))}
      </div>

      <h2 className="section-title">{t.about.storyTitle}</h2>
      <div className="about-story">
        {t.about.storyParagraphs.map((paragraph, index) => (
          <p key={index}>{paragraph}</p>
        ))}
      </div>

      <div className="maker-card">
        <img src="/brand/landai-mark.png" alt="" aria-hidden="true" />
        <div>
          <h3>{t.about.makerTitle}</h3>
          <p>{t.about.makerBody}</p>
          <a
            href="https://github.com/landai-systems"
            target="_blank"
            rel="noopener noreferrer"
            className="maker-link"
          >
            {t.about.makerLinkLabel} →
          </a>
        </div>
      </div>

      <section className="cta-banner">
        <h2>{t.about.ctaTitle}</h2>
        <p>{t.about.ctaBody}</p>
        <div className="hero-ctas">
          <Link to="/digests" className="btn-primary">
            {t.home.ctaDigests}
          </Link>
          <Link to="/query" className="btn-secondary">
            {t.home.ctaQuery}
          </Link>
        </div>
      </section>
    </div>
  );
}
