import { Dictionary } from "../dictionary";

export const de: Dictionary = {
  nav: {
    home: "Start",
    digests: "Digests",
    askQuestion: "Frage stellen",
    about: "Über",
    commandPaletteHint: "Befehlspalette öffnen",
    themeLabel: { system: "Design: System", light: "Design: Hell", dark: "Design: Dunkel" },
  },
  home: {
    heroTitle: "Tech Radar",
    heroTagline:
      "Ein täglicher Radar für echten Fortschritt in KI, Kernfusion, Robotik und Quantencomputing — gebaut, um Signal von Hype zu trennen.",
    ctaDigests: "Heutiges Digest ansehen",
    ctaQuery: "Frage stellen",
    whatTitle: "Was ist das?",
    whatBody:
      "Tech Radar ist ein autonomer Recherche-Agent. Er zieht täglich neue Paper und Preprints von arXiv aus vier Domänen — KI, Kernfusion, Robotik und Quantencomputing —, filtert sie anhand eines domänenspezifischen Themenprofils und bewertet jedes einzelne kritisch — Evidenztyp, Forschungsherkunft, Reproduzierbarkeit, Peer-Review-Status —, bevor ein KI-Redakteur die verbliebenen Paper zu einem kurzen, nach Domäne gruppierten Digest zusammenfasst. Zusätzlich kannst du dem gesamten angesammelten Korpus Ad-hoc-Fragen stellen.",
    pipelineTitle: "So entsteht ein Digest",
    pipelineStages: [
      { title: "Einlesen", body: "Zieht täglich neue Paper von arXiv aus den Kategorien für KI, Fusion, Robotik & Quanten." },
      { title: "Filtern", body: "Keyword-Check plus günstige KI-Stufe ordnet jedes Paper seiner Domäne zu." },
      { title: "Bewerten", body: "Leistungsfähige KI-Stufe bewertet Evidenztyp, Forschungsherkunft, Reproduzierbarkeit, Hype-Risiko." },
      { title: "Zusammenfassen", body: "Gruppiert die verbliebenen Paper zu einem Digest je Domäne — ohne Hype zu waschen." },
      { title: "Fragen", body: "Frag jederzeit den gesamten Korpus in normaler Sprache." },
    ],
    previewTitle: "So sieht ein Digest-Eintrag aus",
    previewPaper: "Ein 500-Milliarden-Parameter-Modell behauptet emergentes Schlussfolgern (Pressemitteilung)",
    sourcesTitle: "Beobachtete Domänen",
    whyTitle: "Warum nutzen?",
    whyItems: [
      {
        title: "Signal statt Hype",
        body: "Jeder Fund wird mit einem expliziten Hype-Risiko-Level und einer Rigor-Tabelle versehen — eine Pressemitteilung kann sich nie als peer-reviewter Durchbruch tarnen.",
      },
      {
        title: "Minuten statt Stunden",
        body: "Überflieg ein Digest je Domäne statt täglich Dutzender Abstracts — die Bewertungsarbeit ist bereits erledigt.",
      },
      {
        title: "Nichts wird stillschweigend übergangen",
        body: "Preprint oder Peer-reviewed, Code verfügbar oder nicht — jede Einschränkung eines Papers liegt offen auf dem Tisch, statt in der Prosa zu verschwinden.",
      },
      {
        title: "Frag alles",
        body: "Stelle dem gesamten angesammelten Korpus Fragen in normaler Sprache und erhalte eine Antwort, die in deinem eigenen Archiv verankert ist — inklusive Quellen.",
      },
    ],
    audienceTitle: "Für wen ist das?",
    audienceItems: [
      {
        title: "Ingenieur:innen & Forschende",
        body: "die eine schnelle, rigorose Triage einer sich schnell bewegenden Literatur über vier Domänen wollen, ohne jeden Abstract selbst zu lesen.",
      },
      {
        title: "Technikinteressierte Leser:innen",
        body: "die Behauptungen an Evidenz statt an Schlagzeilen gemessen sehen wollen.",
      },
      {
        title: "Solo-Entwickler:innen",
        body: "die ihre eigene Recherche-Pipeline auf einem einzelnen VPS selbst hosten und voll kontrollieren wollen.",
      },
    ],
  },
  about: {
    title: "Mensch + KI, gegen den Hype",
    tagline:
      "Tech Radar ist kein Startup und keine Content-Farm. Es ist ein schlankes, unabhängig betriebenes Recherche-Tool — gebaut von einem Menschen und einer KI, mit einem einzigen Ziel: bessere Signale, weniger Rauschen.",
    pillarsTitle: "Worauf wir Wert legen",
    pillars: [
      {
        title: "Radikale Transparenz",
        body: "Jeder Fund zeigt Evidenztyp, Hype-Risiko und Reproduzierbarkeit offen an — keine Blackbox-Bewertung.",
      },
      {
        title: "Unabhängig, nicht gesponsert",
        body: "Kein Sponsor, kein Werbenetzwerk, keine Partnerschaft mit den Quellen, die wir bewerten.",
      },
      {
        title: "Selbst gehostet, voll kontrolliert",
        body: "Läuft auf einem einzigen VPS unter unserer eigenen Kontrolle — kein Vendor-Lock-in, keine Blackbox-API von Dritten.",
      },
      {
        title: "Täglich frisch",
        body: "Die Pipeline läuft automatisch, jeden Tag — kein manuelles Kuratieren, keine verpassten Preprints.",
      },
    ],
    stats: [
      { value: "4", label: "beobachtete Domänen" },
      { value: "24/7", label: "automatisierte Pipeline" },
      { value: "100%", label: "selbst gehostet" },
    ],
    storyTitle: "Wie es entstand",
    storyParagraphs: [
      "Tech Radar ist keine Firma und keine „AI-first“-Hochglanzstory — sondern das Ergebnis eines ziemlich normalen Abends: jemand, der eine vernünftigere Art wollte, Fortschritt in KI, Fusion, Robotik und Quantencomputing zu verfolgen, und Claude (eine KI von Anthropic), die brav mitgetippt hat.",
      "Der Mensch brachte Neugier, Geduld und den entscheidenden Satz „bist du jetzt endlich fertig mit testen?“ ein, als das API-Guthaben schneller schmolz als geplant. Die KI brachte Tippgeschwindigkeit, eine Vorliebe für Unit-Tests — und ein bemerkenswertes Talent, denselben Bug zweimal zu bauen, bevor ein echter Browser-Test ihn beim dritten Mal endlich fand. Herausgekommen ist trotzdem — oder gerade deshalb — ein gründlich getestetes Produkt: echte Docker-Läufe, echte API-Calls, echte Screenshots in Hell und Dunkel.",
    ],
    makerTitle: "Gebaut von LandAI Systems",
    makerBody:
      "LandAI Systems baut agentische KI-Werkzeuge, die echte Arbeit automatisieren — von Softwareentwicklung (DevHands, RefactorMate) über kreative Unterstützung (InspAIre) bis zu neuen Formen sozialer Verifikation (VERIDA). Tech Radar ist unser eigenes Recherche-Werkzeug: eine klare, gerade Furche durchs Forschungsfeld statt eines Nebels aus Schlagzeilen.",
    makerLinkLabel: "LandAI Systems auf GitHub",
    ctaTitle: "Bereit für weniger Hype?",
    ctaBody: "Sieh dir das heutige Digest an oder stell dem gesamten Archiv direkt eine Frage.",
  },
  footer: {
    impressum: "Impressum",
    datenschutz: "Datenschutzerklärung",
    agb: "AGB",
    copyright: "© {{year}} LandAI Systems. Alle Rechte vorbehalten.",
    builtBy: "Gebaut von {{name}}",
  },
  domains: {
    ai: "KI",
    nuclear_fusion: "Kernfusion",
    robotics: "Robotik",
    quantum_computing: "Quantencomputing",
    allDomains: "Alle Domänen",
  },
  digestList: {
    title: "Digests",
    loadError: "Digests konnten nicht geladen werden",
    empty:
      "Noch keine Digests erzeugt. Die tägliche Pipeline läuft automatisch — schau nach dem nächsten geplanten Lauf wieder vorbei, oder löse ihn manuell über die API aus.",
    unread: "Ungelesen",
    themes: (count) => `${count} Thema${count === 1 ? "" : "en"}`,
    statArchived: "Archivierte Digests",
    statThemes: "Behandelte Themen",
    filterHint: "Nach Domäne filtern",
    noneInDomain: "Für diese Domäne gibt es noch keine Digests.",
  },
  digestDetail: {
    loadError: "Digest konnte nicht geladen werden",
    minRead: (n) => `${n} Min. Lesezeit`,
    generated: "Erstellt am",
  },
  tableEnhancer: {
    showPapers: (n) => `${n} Paper anzeigen`,
    hidePapers: "Paper ausblenden",
  },
  badges: {
    peerReviewed: "Peer-reviewed",
    preprint: "Preprint",
    lowHype: "Geringes Hype-Risiko",
    mediumHype: "Mittleres Hype-Risiko",
    highHype: "Hohes Hype-Risiko",
    codeAndDataAvailable: "Code + Daten verfügbar",
    codeAvailable: "Code verfügbar",
    reproducibilityPromised: "Repro angekündigt",
    notReproducible: "Nicht reproduzierbar",
  },
  query: {
    title: "Frag den Korpus",
    placeholder: "z. B. Wie gut ist die Evidenz für aktuelle Behauptungen zur Quantenfehlerkorrektur?",
    ask: "Fragen",
    asking: "Frage läuft…",
    thinking: "Denkt nach",
    sources: "Quellen",
    loadError: "Antwort konnte nicht abgerufen werden",
    suggestions: [
      "Was ist die stärkste aktuelle Evidenz zu Scaling Laws?",
      "Fasse zusammen, was es Neues bei Fusions-Confinement-Ergebnissen gibt",
      "Gibt es peer-reviewte Feldtests mit humanoiden Robotern?",
      "Was ist bei aktuellen Quantenvorteil-Behauptungen eher Hype als echtes Signal?",
    ],
  },
  commandPalette: {
    placeholder: "Zu einem Digest springen, eine Frage stellen…",
    noMatches: "Keine Treffer",
    goToHome: "Zur Startseite",
    goToDigests: "Zu den Digests",
    askQuestion: "Frage stellen",
    goToAbout: "Über Tech Radar",
    openDigest: (date) => `Digest öffnen — ${date}`,
    themesHint: (n) => `${n} Themen`,
  },
  legal: {
    draftNotice:
      "Dies ist ein automatisch erzeugtes Muster auf Basis gängiger Anforderungen (TMG/DDG, DSGVO). Es ersetzt keine Rechtsberatung. Bitte alle [BITTE AUSFÜLLEN]-Platzhalter mit echten Angaben ersetzen und vor Live-Schaltung von einer sachkundigen Stelle prüfen lassen.",
    translationNotice: "",
  },
};
