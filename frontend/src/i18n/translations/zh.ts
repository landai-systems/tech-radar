import { Dictionary } from "../dictionary";

export const zh: Dictionary = {
  nav: {
    home: "首页",
    digests: "摘要",
    askQuestion: "提问",
    about: "关于",
    commandPaletteHint: "打开命令面板",
    themeLabel: { system: "主题：跟随系统", light: "主题：浅色", dark: "主题：深色" },
  },
  home: {
    heroTitle: "Tech Radar",
    heroTagline: "一个追踪人工智能、核聚变、机器人与量子计算真实进展的每日雷达——旨在把信号从炒作中分离出来。",
    ctaDigests: "查看今日摘要",
    ctaQuery: "提问",
    whatTitle: "这是什么？",
    whatBody:
      "Tech Radar 是一个自主运行的研究代理。它每天从 arXiv 抓取涵盖四个领域——人工智能、核聚变、机器人与量子计算——的新论文与预印本，依据各领域的主题画像进行筛选，并对每一篇论文进行批判性评估——证据类型、研究来源、可复现性、同行评审状态——然后由 AI 编辑将通过筛选的论文按领域归纳为简短的主题化摘要。你也可以就已积累的全部语料库提出即时问题。",
    pipelineTitle: "摘要是如何生成的",
    pipelineStages: [
      { title: "抓取", body: "每天从 arXiv 抓取涵盖 AI、聚变、机器人与量子类别的新论文。" },
      { title: "筛选", body: "关键词匹配加低成本 AI 校验，将每篇论文归类到对应领域。" },
      { title: "评估", body: "高性能 AI 对证据类型、研究来源、可复现性、炒作风险进行评分。" },
      { title: "归纳总结", body: "将通过筛选的论文按领域归纳为摘要——绝不粉饰炒作。" },
      { title: "提问", body: "随时用日常语言向整个语料库提问。" },
    ],
    previewTitle: "摘要条目大致是这样的",
    previewPaper: "某 5000 亿参数模型宣称具备涌现推理能力（新闻稿）",
    sourcesTitle: "关注的领域",
    whyTitle: "为什么要用它？",
    whyItems: [
      {
        title: "信号优先于炒作",
        body: "每个发现都会被标注明确的炒作风险等级和严谨性评估表，一篇新闻稿永远无法冒充同行评审的突破。",
      },
      {
        title: "分钟而非小时",
        body: "每天只需浏览各领域的一份主题化摘要，而不是几十篇摘要——评估工作已经替你完成。",
      },
      {
        title: "没有任何内容被悄悄忽略",
        body: "无论是预印本还是同行评审、有无开源代码——每篇论文的局限性都摆在明面上，而不是被埋没在行文中。",
      },
      {
        title: "随时提问",
        body: "用日常语言向整个语料库提问，获得基于你自己档案库、并附带来源的回答。",
      },
    ],
    audienceTitle: "适合哪些人？",
    audienceItems: [
      {
        title: "工程师与研究人员",
        body: "希望快速、严谨地筛查四个领域中快速演变的文献，而无需亲自阅读每一篇摘要。",
      },
      {
        title: "对科技感兴趣的读者",
        body: "希望看到的是经过证据核验的说法，而非标题党式的叙述。",
      },
      {
        title: "独立开发者",
        body: "希望在单台 VPS 上自托管并完全掌控自己的研究流程。",
      },
    ],
  },
  about: {
    title: "人类 + AI",
    paragraphs: [
      "Tech Radar 不是一家创业公司，也不是什么光鲜亮丽的「AI 优先」故事——它诞生于一个再普通不过的夜晚：一个想要更靠谱地追踪 AI、聚变、机器人与量子计算进展的人，和一个乖乖敲代码的 Claude（Anthropic 出品的 AI）。",
      "分工大概是这样的：人类负责对该领域的好奇心、耐心，以及在 API 额度消耗得比预期快时那句关键的「你到底测完了没有？」；AI 负责打字速度、对单元测试的执着——以及一种令人印象深刻的本领：把同一个 bug 写出来两次，直到第三次真实浏览器测试终于逮住它。",
      "最终的成果依然——或者说正因如此——经过了充分测试：真实的 Docker 运行、真实的 API 调用、浅色和深色模式下的真实截图。没有一个功能只是「应该能用」。",
      "简而言之：一个能分辨真正的新意与单纯的喧嚣的人类，一个对重构极有耐心的 AI——共同的目标是：少一点炒作，多一点真实信号。",
    ],
  },
  footer: {
    impressum: "法律声明",
    datenschutz: "隐私政策",
    agb: "服务条款",
    copyright: "© {{year}} LandAI Systems. 保留所有权利。",
  },
  domains: {
    ai: "人工智能",
    nuclear_fusion: "核聚变",
    robotics: "机器人",
    quantum_computing: "量子计算",
    allDomains: "所有领域",
  },
  digestList: {
    title: "摘要",
    loadError: "无法加载摘要",
    empty: "尚未生成任何摘要。每日流程会自动运行——请在下次计划运行后查看，或通过 API 手动触发。",
    unread: "未读",
    themes: (count) => `${count} 个主题`,
    statArchived: "已归档摘要",
    statThemes: "涵盖主题",
    filterHint: "按领域筛选",
    noneInDomain: "该领域暂无摘要。",
  },
  digestDetail: {
    loadError: "无法加载该摘要",
    minRead: (n) => `阅读约需 ${n} 分钟`,
    generated: "生成于",
  },
  tableEnhancer: {
    showPapers: (n) => `显示全部 ${n} 篇论文`,
    hidePapers: "收起论文列表",
  },
  badges: {
    peerReviewed: "同行评审",
    preprint: "预印本",
    lowHype: "炒作风险：低",
    mediumHype: "炒作风险：中",
    highHype: "炒作风险：高",
    codeAndDataAvailable: "代码与数据均可用",
    codeAvailable: "代码可用",
    reproducibilityPromised: "承诺后续开放",
    notReproducible: "不可复现",
  },
  query: {
    title: "向语料库提问",
    placeholder: "例如：近期量子纠错方面的说法有哪些证据支持？",
    ask: "提问",
    asking: "提问中…",
    thinking: "思考中",
    sources: "来源",
    loadError: "无法获取回答",
    suggestions: [
      "关于扩展定律（scaling laws）最新最有力的证据是什么？",
      "总结一下聚变约束方面的最新进展",
      "近期有没有经过同行评审的人形机器人实地测试？",
      "近期的量子优势说法中，哪些是真正的信号，哪些更像炒作？",
    ],
  },
  commandPalette: {
    placeholder: "跳转到某个摘要，或提出一个问题…",
    noMatches: "没有匹配结果",
    goToHome: "前往首页",
    goToDigests: "前往摘要列表",
    askQuestion: "提问",
    goToAbout: "关于 Tech Radar",
    openDigest: (date) => `打开摘要 — ${date}`,
    themesHint: (n) => `${n} 个主题`,
  },
  legal: {
    draftNotice:
      "这是根据常见法律要求（德国 TMG/DDG、GDPR）自动生成的模板，不能替代专业法律意见。请将所有 [请填写] 占位符替换为真实信息，并在上线前请专业人士审核。",
    translationNotice: "本中文文本仅为便利性翻译。具有法律效力的是德文版本——请以德文页面为准。",
  },
};
