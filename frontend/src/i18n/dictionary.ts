export interface FeatureItem {
  title: string;
  body: string;
}

export interface StatItem {
  value: string;
  label: string;
}

export interface Dictionary {
  nav: {
    home: string;
    digests: string;
    askQuestion: string;
    about: string;
    commandPaletteHint: string;
    themeLabel: { system: string; light: string; dark: string };
  };
  home: {
    heroTitle: string;
    heroTagline: string;
    ctaDigests: string;
    ctaQuery: string;
    whatTitle: string;
    whatBody: string;
    pipelineTitle: string;
    pipelineStages: FeatureItem[];
    previewTitle: string;
    previewPaper: string;
    sourcesTitle: string;
    whyTitle: string;
    whyItems: FeatureItem[];
    audienceTitle: string;
    audienceItems: FeatureItem[];
  };
  about: {
    title: string;
    tagline: string;
    pillarsTitle: string;
    pillars: FeatureItem[];
    stats: StatItem[];
    storyTitle: string;
    storyParagraphs: string[];
    makerTitle: string;
    makerBody: string;
    makerLinkLabel: string;
    ctaTitle: string;
    ctaBody: string;
  };
  footer: {
    impressum: string;
    datenschutz: string;
    agb: string;
    copyright: string;
    builtBy: string;
  };
  domains: {
    ai: string;
    nuclear_fusion: string;
    robotics: string;
    quantum_computing: string;
    allDomains: string;
  };
  digestList: {
    title: string;
    loadError: string;
    empty: string;
    unread: string;
    themes: (count: number) => string;
    statArchived: string;
    statThemes: string;
    filterHint: string;
    noneInDomain: string;
  };
  digestDetail: {
    loadError: string;
    minRead: (n: number) => string;
    generated: string;
  };
  tableEnhancer: {
    showPapers: (n: number) => string;
    hidePapers: string;
  };
  badges: {
    peerReviewed: string;
    preprint: string;
    lowHype: string;
    mediumHype: string;
    highHype: string;
    codeAndDataAvailable: string;
    codeAvailable: string;
    reproducibilityPromised: string;
    notReproducible: string;
  };
  query: {
    title: string;
    placeholder: string;
    ask: string;
    asking: string;
    thinking: string;
    sources: string;
    loadError: string;
    suggestions: string[];
  };
  commandPalette: {
    placeholder: string;
    noMatches: string;
    goToHome: string;
    goToDigests: string;
    askQuestion: string;
    goToAbout: string;
    openDigest: (date: string) => string;
    themesHint: (n: number) => string;
  };
  legal: {
    draftNotice: string;
    translationNotice: string;
  };
}
