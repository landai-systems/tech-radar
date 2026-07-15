import { FormEvent, useState } from "react";
import { api, QueryResponse } from "../api/client";
import { useI18n } from "../i18n/I18nProvider";

export default function QueryPage() {
  const { t } = useI18n();
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<QueryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submitQuestion(value: string) {
    if (!value.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const response = await api.askQuery(value.trim());
      setResult(response);
    } catch (err) {
      setError(String(err));
    } finally {
      setLoading(false);
    }
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    await submitQuestion(question);
  }

  return (
    <div>
      <h1>{t.query.title}</h1>

      {!result && (
        <div className="suggestion-chips">
          {t.query.suggestions.map((s) => (
            <button
              key={s}
              type="button"
              className="chip"
              onClick={() => {
                setQuestion(s);
                submitQuestion(s);
              }}
            >
              {s}
            </button>
          ))}
        </div>
      )}

      <form onSubmit={handleSubmit} className="query-form">
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder={t.query.placeholder}
          rows={3}
        />
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? t.query.asking : t.query.ask}
        </button>
      </form>

      {loading && (
        <div className="typing-indicator" aria-label={t.query.thinking}>
          <span />
          <span />
          <span />
        </div>
      )}

      {error && (
        <p className="error">
          {t.query.loadError}: {error}
        </p>
      )}

      {result && (
        <div className="query-result">
          <div className="query-answer-card">{result.answer}</div>
          {result.sources.length > 0 && (
            <>
              <h2>{t.query.sources}</h2>
              <ul style={{ padding: 0 }}>
                {result.sources.map((s) => (
                  <li key={s.paper_id} className="source-card">
                    <div className="source-card-head">
                      {s.url ? (
                        <a href={s.url} target="_blank" rel="noreferrer">
                          {s.title ?? s.paper_id}
                        </a>
                      ) : (
                        <span>{s.title ?? s.paper_id}</span>
                      )}
                      <span
                        className="relevance-meter"
                        title={`${Math.round(s.score * 100)}%`}
                        aria-label={`${Math.round(s.score * 100)}%`}
                      >
                        <span
                          className="relevance-meter-fill"
                          style={{ width: `${Math.max(0, Math.min(100, s.score * 100))}%` }}
                        />
                      </span>
                    </div>
                    <p className="muted">{s.excerpt}</p>
                  </li>
                ))}
              </ul>
            </>
          )}
        </div>
      )}
    </div>
  );
}
