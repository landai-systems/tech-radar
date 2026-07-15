import { useEffect, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { marked } from "marked";
import DOMPurify from "dompurify";
import { api, DigestDetail } from "../api/client";
import { enhanceDigestMarkdown } from "../lib/digestTableEnhancer";
import { estimateReadingMinutes } from "../lib/readingTime";
import { markDigestRead } from "../lib/readState";
import { domainBadge } from "../lib/statusBadges";
import { useI18n } from "../i18n/I18nProvider";

function ScrollProgress() {
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    function handleScroll() {
      const scrollable = document.documentElement.scrollHeight - window.innerHeight;
      const ratio = scrollable > 0 ? window.scrollY / scrollable : 0;
      setProgress(Math.min(1, Math.max(0, ratio)));
    }
    window.addEventListener("scroll", handleScroll, { passive: true });
    handleScroll();
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  return <div className="scroll-progress" style={{ width: `${progress * 100}%` }} />;
}

function SkeletonDigest() {
  return (
    <div>
      <div className="skeleton skeleton-line" style={{ width: "40%" }} />
      <div className="skeleton skeleton-line" style={{ width: "90%" }} />
      <div className="skeleton skeleton-line" style={{ width: "75%" }} />
      <div className="skeleton skeleton-card" style={{ marginTop: "1rem" }} />
    </div>
  );
}

export default function DigestDetailPage() {
  const { date } = useParams<{ date: string }>();
  const { t, locale } = useI18n();
  const [digest, setDigest] = useState<DigestDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const contentRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!date) return;
    setDigest(null);
    api
      .getDigestByDate(date)
      .then((result) => {
        setDigest(result);
        markDigestRead(date);
      })
      .catch((err) => setError(String(err)));
  }, [date]);

  useEffect(() => {
    if (digest && contentRef.current) {
      enhanceDigestMarkdown(contentRef.current, digest.digest_date, t.tableEnhancer, t.badges, t.domains);
    }
  }, [digest, t]);

  if (error) return (
    <p className="error">
      {t.digestDetail.loadError}: {error}
    </p>
  );
  if (digest === null) return <SkeletonDigest />;

  // The digest markdown is LLM-generated from ingested abstracts -- treat
  // it as untrusted content and sanitize before injecting as HTML.
  const html = DOMPurify.sanitize(marked.parse(digest.markdown, { async: false }) as string);
  const readingMinutes = estimateReadingMinutes(digest.markdown);

  return (
    <div>
      <ScrollProgress />
      {digest.domains.length > 0 && (
        <div className="digest-domain-row">
          {digest.domains.map((domain) => {
            const spec = domainBadge(domain, t.domains);
            return (
              <span key={domain} className={spec.className}>
                {spec.label}
              </span>
            );
          })}
        </div>
      )}
      <div className="digest-meta-row">
        <span>{t.digestDetail.minRead(readingMinutes)}</span>
        <span aria-hidden="true">·</span>
        <span>
          {t.digestDetail.generated} {new Date(digest.generated_at).toLocaleString(locale)}
        </span>
      </div>
      <article className="digest-markdown" ref={contentRef} dangerouslySetInnerHTML={{ __html: html }} />
    </div>
  );
}
