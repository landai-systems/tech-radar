// Defaults to "/api", proxied by nginx to the backend container in the
// docker-compose deploy (see frontend/nginx.conf). For running the Vite dev
// server against a locally-running backend, set VITE_API_BASE_URL in
// frontend/.env.local (e.g. http://localhost:8000).
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api";

export interface DigestSummary {
  digest_date: string;
  theme_count: number;
  generated_at: string;
  preview: string | null;
  domains: string[];
}

export interface DigestDetail {
  digest_date: string;
  markdown: string;
  generated_at: string;
  domains: string[];
}

export interface SourceExcerpt {
  paper_id: string;
  excerpt: string;
  score: number;
  title: string | null;
  url: string | null;
}

export interface QueryResponse {
  answer: string;
  sources: SourceExcerpt[];
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    const body = await response.text();
    throw new Error(`Request to ${path} failed (${response.status}): ${body}`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  listDigests: (limit = 30) => request<DigestSummary[]>(`/digests?limit=${limit}`),
  getLatestDigest: () => request<DigestDetail>("/digests/latest"),
  getDigestByDate: (date: string) => request<DigestDetail>(`/digests/${date}`),
  askQuery: (question: string) =>
    request<QueryResponse>("/query", { method: "POST", body: JSON.stringify({ question }) }),
};
