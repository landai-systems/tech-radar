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
    heroTitle: "Longevity Radar",
    heroTagline:
      "Ein wissenschaftliches zweites Gehirn für Altern- und Langlebigkeitsforschung — gebaut, um echtes Signal von Hype zu trennen.",
    ctaDigests: "Heutiges Digest ansehen",
    ctaQuery: "Frage stellen",
    whatTitle: "Was ist das?",
    whatBody:
      "Longevity Radar ist ein autonomer Recherche-Agent. Er zieht täglich neue Paper und Preprints von arXiv, bioRxiv, medRxiv, PubMed und Europe PMC, filtert sie anhand eines auf Langlebigkeit fokussierten Themenprofils und bewertet jedes einzelne kritisch — Studiendesign, Modellsystem, Stichprobengröße, Peer-Review-Status —, bevor ein KI-Redakteur die verbliebenen Paper zu einem kurzen, thematisch gruppierten Digest zusammenfasst. Zusätzlich kannst du dem gesamten angesammelten Korpus Ad-hoc-Fragen stellen.",
    pipelineTitle: "So entsteht ein Digest",
    pipelineStages: [
      { title: "Einlesen", body: "Zieht täglich neue Paper von arXiv, bioRxiv, medRxiv, PubMed & Europe PMC." },
      { title: "Filtern", body: "Keyword-Check plus günstige KI-Stufe behält nur, was zu deinen Themen passt." },
      { title: "Bewerten", body: "Leistungsfähige KI-Stufe bewertet Studiendesign, Modellsystem, Stichprobe, Hype-Risiko." },
      { title: "Zusammenfassen", body: "Gruppiert die verbliebenen Paper zu einem kurzen Digest — ohne Hype zu waschen." },
      { title: "Fragen", body: "Frag jederzeit den gesamten Korpus in normaler Sprache." },
    ],
    previewTitle: "So sieht ein Digest-Eintrag aus",
    previewPaper: "Rapamycin verlängert die Lebensspanne gealterter Mäuse",
    sourcesTitle: "Liest direkt aus",
    whyTitle: "Warum nutzen?",
    whyItems: [
      {
        title: "Signal statt Hype",
        body: "Jeder Fund wird mit einem expliziten Hype-Risiko-Level und einer Rigor-Tabelle versehen — ein reines Tierstudien-Ergebnis kann sich nie als menschlicher Durchbruch tarnen.",
      },
      {
        title: "Minuten statt Stunden",
        body: "Überflieg ein thematisch gruppiertes Digest statt täglich Dutzender Abstracts — die Bewertungsarbeit ist bereits erledigt.",
      },
      {
        title: "Nichts wird stillschweigend übergangen",
        body: "Preprint oder Peer-reviewed, kleine oder große Stichprobe — jede Einschränkung eines Papers liegt offen auf dem Tisch, statt in der Prosa zu verschwinden.",
      },
      {
        title: "Frag alles",
        body: "Stelle dem gesamten angesammelten Korpus Fragen in normaler Sprache und erhalte eine Antwort, die in deinem eigenen Archiv verankert ist — inklusive Quellen.",
      },
    ],
    audienceTitle: "Für wen ist das?",
    audienceItems: [
      {
        title: "Bioinformatiker:innen & Forschende",
        body: "die eine schnelle, rigorose Triage einer sich schnell bewegenden Literatur wollen, ohne jeden Abstract selbst zu lesen.",
      },
      {
        title: "Longevity-interessierte Leser:innen",
        body: "die wissenschaftlich fundierte Antworten statt Supplement-Werbe-Framing wollen.",
      },
      {
        title: "Solo-Entwickler:innen",
        body: "die ihre eigene Recherche-Pipeline auf einem einzelnen VPS selbst hosten und voll kontrollieren wollen.",
      },
    ],
  },
  about: {
    title: "Mensch + KI",
    paragraphs: [
      "Longevity Radar ist keine Firma, kein Startup und keine „AI-first“-Hochglanzstory — sondern das Ergebnis eines ziemlich normalen Abends: ein Bioinformatiker mit einer Idee und zu viel Kaffee, und Claude (eine KI von Anthropic), die brav mitgetippt hat.",
      "Die Arbeitsteilung war ungefähr so: Der Mensch hatte die Domänenkenntnis, die Geduld und den entscheidenden Satz „bist du jetzt endlich mal fertig mit testen?“, als das Guthaben schneller schmolz als geplant. Die KI hatte die Tippgeschwindigkeit, eine Vorliebe für Unit-Tests — und die bemerkenswerte Fähigkeit, denselben Bug zweimal zu bauen, bevor ein echter Browser-Test ihn beim dritten Mal endlich gefunden hat.",
      "Was dabei rauskam, ist trotzdem — oder gerade deshalb — gründlich getestet: echte Docker-Läufe, echte API-Calls, echte Screenshots in Hell und Dunkel. Kein Feature, das nur „sollte eigentlich funktionieren“.",
      "Kurz gesagt: ein Mensch mit Ahnung von Biologie und Softwarearchitektur, eine KI mit viel Geduld für Refactorings — und ein gemeinsames Ziel: weniger Hype, mehr Signal.",
    ],
  },
  footer: {
    impressum: "Impressum",
    datenschutz: "Datenschutzerklärung",
    agb: "AGB",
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
  },
  query: {
    title: "Frag den Korpus",
    placeholder: "z. B. Wie gut ist die Evidenz für NAD+-Vorstufen bei der Verlängerung der menschlichen Lebensspanne?",
    ask: "Fragen",
    asking: "Frage läuft…",
    thinking: "Denkt nach",
    sources: "Quellen",
    loadError: "Antwort konnte nicht abgerufen werden",
    suggestions: [
      "Was ist die stärkste aktuelle Evidenz zu Senolytika?",
      "Fasse zusammen, was es Neues zu NAD+-Vorstufen gibt",
      "Gibt es Humanstudien zu Rapamycin und Langlebigkeit?",
      "Was ist bei epigenetischen Uhren aktuell eher Hype als echtes Signal?",
    ],
  },
  commandPalette: {
    placeholder: "Zu einem Digest springen, eine Frage stellen…",
    noMatches: "Keine Treffer",
    goToHome: "Zur Startseite",
    goToDigests: "Zu den Digests",
    askQuestion: "Frage stellen",
    goToAbout: "Über Longevity Radar",
    openDigest: (date) => `Digest öffnen — ${date}`,
    themesHint: (n) => `${n} Themen`,
  },
  legal: {
    draftNotice:
      "Dies ist ein automatisch erzeugtes Muster auf Basis gängiger Anforderungen (TMG/DDG, DSGVO). Es ersetzt keine Rechtsberatung. Bitte alle [BITTE AUSFÜLLEN]-Platzhalter mit echten Angaben ersetzen und vor Live-Schaltung von einer sachkundigen Stelle prüfen lassen.",
    translationNotice: "",
  },
};
