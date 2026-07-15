const STORAGE_KEY = "longevity-radar:read-digests";

function readSet(): Set<string> {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return new Set(raw ? (JSON.parse(raw) as string[]) : []);
  } catch {
    return new Set();
  }
}

function writeSet(dates: Set<string>): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify([...dates]));
}

export function isDigestRead(digestDate: string): boolean {
  return readSet().has(digestDate);
}

export function markDigestRead(digestDate: string): void {
  const dates = readSet();
  if (dates.has(digestDate)) return;
  dates.add(digestDate);
  writeSet(dates);
}
