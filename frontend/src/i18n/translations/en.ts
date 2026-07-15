import { Dictionary } from "../dictionary";

export const en: Dictionary = {
  nav: {
    home: "Home",
    digests: "Digests",
    askQuestion: "Ask a question",
    about: "About",
    commandPaletteHint: "Open command palette",
    themeLabel: { system: "Theme: system", light: "Theme: light", dark: "Theme: dark" },
  },
  home: {
    heroTitle: "Tech Radar",
    heroTagline:
      "A daily radar on real progress in AI, nuclear fusion, robotics, and quantum computing — built to separate signal from hype.",
    ctaDigests: "View today's digest",
    ctaQuery: "Ask a question",
    whatTitle: "What is it?",
    whatBody:
      "Tech Radar is an autonomous research agent. Every day it pulls new papers and preprints from arXiv across four domains — AI, nuclear fusion, robotics, and quantum computing — filters them against a domain-specific topic profile, and critically appraises each one — evidence type, research origin, reproducibility, peer-review status — before an AI editor groups the survivors into a short, themed digest per domain. You can also ask it ad-hoc questions against the entire accumulated corpus.",
    pipelineTitle: "How a digest gets made",
    pipelineStages: [
      { title: "Ingest", body: "Pulls new papers daily from arXiv across AI, fusion, robotics & quantum categories." },
      { title: "Filter", body: "Keyword pass plus a cheap-tier LLM check assigns each paper to its domain(s)." },
      { title: "Appraise", body: "A capable-tier LLM rates evidence type, research origin, reproducibility, hype risk." },
      { title: "Synthesize", body: "Groups the survivors into a themed digest per domain — never launders the hype." },
      { title: "Ask", body: "Query the whole accumulated corpus anytime, in plain language." },
    ],
    previewTitle: "What a digest entry looks like",
    previewPaper: "A 500B-parameter model claims emergent reasoning (press release)",
    sourcesTitle: "Domains it watches",
    whyTitle: "Why use it?",
    whyItems: [
      {
        title: "Signal over hype",
        body: "Every finding is tagged with an explicit hype-risk level and a rigor table, so a press release never gets to masquerade as a peer-reviewed breakthrough.",
      },
      {
        title: "Minutes, not hours",
        body: "Skim one themed digest per domain instead of dozens of abstracts a day — the appraisal work is already done for you.",
      },
      {
        title: "Nothing dismissed silently",
        body: "Preprint or peer-reviewed, code available or not — every paper's caveats are on the table, not buried in the prose.",
      },
      {
        title: "Ask anything",
        body: "Query the full accumulated corpus in plain language and get an answer grounded in your own archive, with sources.",
      },
    ],
    audienceTitle: "Who is this for?",
    audienceItems: [
      {
        title: "Engineers & researchers",
        body: "who want a fast, rigorous triage of fast-moving literature across four domains without reading every abstract themselves.",
      },
      {
        title: "Tech-curious readers",
        body: "who want claims checked against evidence instead of headline framing.",
      },
      {
        title: "Solo builders",
        body: "who want to self-host their own research pipeline on a single VPS, fully under their own control.",
      },
    ],
  },
  about: {
    title: "Human + AI",
    paragraphs: [
      "Tech Radar isn't a startup, a company, or a glossy “AI-first” origin story — it's the result of a fairly ordinary evening: someone who wanted a saner way to track AI, fusion, robotics, and quantum computing progress, and Claude (an AI by Anthropic), typing along dutifully.",
      "The division of labor went roughly like this: the human brought domain curiosity, patience, and the decisive line “are you finally done testing?” when the API budget melted faster than planned. The AI brought typing speed, a fondness for unit tests — and a remarkable talent for building the same bug twice before a real browser test finally caught it on the third try.",
      "What came out of it is nonetheless — or precisely because of that — thoroughly tested: real Docker runs, real API calls, real screenshots in light and dark mode. No feature that merely “should probably work.”",
      "In short: a human with a feel for what's actually novel versus merely loud, an AI with a lot of patience for refactors — and one shared goal: less hype, more signal.",
    ],
  },
  footer: {
    impressum: "Legal notice",
    datenschutz: "Privacy policy",
    agb: "Terms of service",
    copyright: "© {{year}} LandAI Systems. All rights reserved.",
  },
  domains: {
    ai: "AI",
    nuclear_fusion: "Nuclear Fusion",
    robotics: "Robotics",
    quantum_computing: "Quantum Computing",
    allDomains: "All domains",
  },
  digestList: {
    title: "Digests",
    loadError: "Could not load digests",
    empty:
      "No digests generated yet. The daily pipeline runs automatically — check back after the next scheduled run, or trigger it manually via the API.",
    unread: "Unread",
    themes: (count) => `${count} theme${count === 1 ? "" : "s"}`,
    statArchived: "Digests archived",
    statThemes: "Themes covered",
    filterHint: "Filter by domain",
    noneInDomain: "No digests cover this domain yet.",
  },
  digestDetail: {
    loadError: "Could not load digest",
    minRead: (n) => `${n} min read`,
    generated: "Generated",
  },
  tableEnhancer: {
    showPapers: (n) => `Show ${n} papers`,
    hidePapers: "Hide papers",
  },
  badges: {
    peerReviewed: "Peer-reviewed",
    preprint: "Preprint",
    lowHype: "Low hype",
    mediumHype: "Medium hype",
    highHype: "High hype",
    codeAndDataAvailable: "Code + data available",
    codeAvailable: "Code available",
    reproducibilityPromised: "Repro promised",
    notReproducible: "Not reproducible",
  },
  query: {
    title: "Ask the corpus",
    placeholder: "e.g. What's the evidence for recent quantum error-correction claims?",
    ask: "Ask",
    asking: "Asking…",
    thinking: "Thinking",
    sources: "Sources",
    loadError: "Could not get an answer",
    suggestions: [
      "What's the strongest recent evidence on scaling laws?",
      "Summarize what's new in fusion confinement results",
      "Any peer-reviewed humanoid robot field trials lately?",
      "What's likely hype vs. real signal in recent quantum advantage claims?",
    ],
  },
  commandPalette: {
    placeholder: "Jump to a digest, ask a question…",
    noMatches: "No matches",
    goToHome: "Go to Home",
    goToDigests: "Go to Digests",
    askQuestion: "Ask a question",
    goToAbout: "About Tech Radar",
    openDigest: (date) => `Open digest — ${date}`,
    themesHint: (n) => `${n} themes`,
  },
  legal: {
    draftNotice:
      "This is an auto-generated template based on common requirements (TMG/DDG, GDPR). It does not replace legal advice. Please replace every [PLEASE FILL IN] placeholder with real information and have it reviewed before going live.",
    translationNotice:
      "This English text is a convenience translation. The German version is the legally binding one — see the German page for the authoritative text.",
  },
};
