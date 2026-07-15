import { useI18n } from "../../i18n/I18nProvider";
import LegalNotice from "./LegalNotice";

function DatenschutzDE() {
  return (
    <>
      <h1>Datenschutzerklärung</h1>
      <LegalNotice />

      <h2>1. Verantwortlicher</h2>
      <p>
        Verantwortlicher im Sinne der Datenschutz-Grundverordnung (DSGVO) ist:
        <br />
        [BITTE AUSFÜLLEN: Name, Anschrift, E-Mail — siehe Impressum]
      </p>

      <h2>2. Übersicht der Verarbeitungen</h2>
      <p>
        Diese Anwendung ist ein persönliches Recherche-Tool, das öffentlich zugängliche
        wissenschaftliche Publikationen (arXiv, bioRxiv, medRxiv, PubMed, Europe PMC) einliest,
        mithilfe eines KI-Sprachmodells zusammenfasst und als Digest bereitstellt. Es werden
        grundsätzlich keine Konten oder Profile für Endnutzer geführt.
      </p>

      <h2>3. Server-Logfiles</h2>
      <p>
        Beim Aufruf dieser Anwendung verarbeitet der Hosting-Provider bzw. Webserver automatisch
        technische Zugriffsdaten (u. a. IP-Adresse, Datum/Uhrzeit, aufgerufene URL, verwendeter
        Browser). Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an
        Betriebssicherheit und Fehleranalyse). Eine Zusammenführung mit anderen Datenquellen
        findet nicht statt.
        <br />
        Hosting-Anbieter: [BITTE AUSFÜLLEN]
      </p>

      <h2>4. Verarbeitung durch KI-Dienste (Anthropic API)</h2>
      <p>
        Zur Filterung, kritischen Bewertung und Zusammenfassung von Publikationen werden Titel
        und Abstracts der eingelesenen Paper an die Anthropic API (Anthropic PBC, USA) über eine
        verschlüsselte Verbindung übermittelt. Es werden dabei keine personenbezogenen Daten von
        Endnutzern dieser Anwendung übermittelt — lediglich die Texte der wissenschaftlichen
        Publikationen sowie ggf. bei der Ad-hoc-Abfrage die von Ihnen eingegebene Suchfrage.
        Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an automatisierter
        Literaturauswertung) bzw. Art. 6 Abs. 1 lit. b DSGVO, sofern die Abfragefunktion aktiv
        genutzt wird.
      </p>
      <p>
        [BITTE PRÜFEN: Bei gewerblicher/öffentlicher Bereitstellung ist ein
        Auftragsverarbeitungsvertrag (AVV) mit Anthropic abzuschließen und hier zu referenzieren.
        Aktuelle Informationen: die Datenschutzhinweise von Anthropic unter
        https://www.anthropic.com/legal/privacy.]
      </p>

      <h2>5. Externe wissenschaftliche Datenquellen</h2>
      <p>
        Beim automatisierten Abruf neuer Publikationen sendet diese Anwendung Anfragen an die
        öffentlichen Schnittstellen von arXiv, bioRxiv, medRxiv, PubMed (NCBI) und Europe PMC.
        Dabei werden keine personenbezogenen Daten von Endnutzern dieser Anwendung an diese
        Dienste übermittelt.
      </p>

      <h2>6. Cookies und lokale Speicherung</h2>
      <p>
        Diese Anwendung setzt keine Tracking- oder Analyse-Cookies. Im Browser-„Local Storage"
        werden lediglich rein funktionale, nicht personenbezogene Einstellungen gespeichert
        (Design-Modus hell/dunkel, Sprachauswahl, welche Digests bereits geöffnet wurden) — diese
        Daten verlassen Ihr Gerät nicht und werden nicht an den Server übertragen. [BITTE PRÜFEN
        UND ANPASSEN, falls z. B. Login-/Session-Cookies ergänzt werden.]
      </p>

      <h2>7. Ihre Rechte</h2>
      <p>
        Sie haben nach Maßgabe der gesetzlichen Bestimmungen das Recht auf Auskunft (Art. 15
        DSGVO), Berichtigung (Art. 16 DSGVO), Löschung (Art. 17 DSGVO), Einschränkung der
        Verarbeitung (Art. 18 DSGVO), Datenübertragbarkeit (Art. 20 DSGVO) sowie Widerspruch gegen
        die Verarbeitung (Art. 21 DSGVO). Zudem steht Ihnen ein Beschwerderecht bei einer
        Datenschutzaufsichtsbehörde zu (Art. 77 DSGVO).
      </p>

      <h2>8. Speicherdauer</h2>
      <p>
        Eingelesene Publikationsmetadaten und generierte Digests werden gespeichert, solange sie
        für den Zweck der Anwendung (Aufbau eines durchsuchbaren Archivs) erforderlich sind.
        [BITTE AUSFÜLLEN, falls eine feste Löschfrist gewünscht ist.]
      </p>

      <p className="muted">Stand: [BITTE AUSFÜLLEN: Datum der letzten Aktualisierung]</p>
    </>
  );
}

function DatenschutzEN() {
  return (
    <>
      <h1>Privacy Policy</h1>
      <LegalNotice />

      <h2>1. Controller</h2>
      <p>
        The controller within the meaning of the General Data Protection Regulation (GDPR) is:
        <br />
        [PLEASE FILL IN: name, address, email — see legal notice]
      </p>

      <h2>2. Overview of processing</h2>
      <p>
        This application is a personal research tool that ingests publicly available scientific
        publications (arXiv, bioRxiv, medRxiv, PubMed, Europe PMC), summarizes them using an AI
        language model, and provides them as a digest. No user accounts or profiles are
        maintained for end users.
      </p>

      <h2>3. Server log files</h2>
      <p>
        When you access this application, the hosting provider / web server automatically
        processes technical access data (including IP address, date/time, requested URL, browser
        used). The legal basis is Art. 6(1)(f) GDPR (legitimate interest in operational security
        and error analysis). This data is not combined with other data sources.
        <br />
        Hosting provider: [PLEASE FILL IN]
      </p>

      <h2>4. Processing by AI services (Anthropic API)</h2>
      <p>
        To filter, critically appraise, and summarize publications, the titles and abstracts of
        ingested papers are transmitted to the Anthropic API (Anthropic PBC, USA) over an
        encrypted connection. No personal data of end users of this application is transmitted in
        this process — only the text of the scientific publications and, where the ad-hoc query
        feature is used, the question you entered. The legal basis is Art. 6(1)(f) GDPR
        (legitimate interest in automated literature analysis) or Art. 6(1)(b) GDPR where the
        query feature is actively used.
      </p>
      <p>
        [PLEASE CHECK: For commercial/public deployment, a data processing agreement (DPA) with
        Anthropic must be concluded and referenced here. Current information: Anthropic's privacy
        notice at https://www.anthropic.com/legal/privacy.]
      </p>

      <h2>5. External scientific data sources</h2>
      <p>
        When automatically retrieving new publications, this application sends requests to the
        public interfaces of arXiv, bioRxiv, medRxiv, PubMed (NCBI), and Europe PMC. No personal
        data of end users of this application is transmitted to these services.
      </p>

      <h2>6. Cookies and local storage</h2>
      <p>
        This application does not use tracking or analytics cookies. The browser's "local
        storage" holds only purely functional, non-personal settings (light/dark theme,
        language selection, which digests have already been opened) — this data never leaves
        your device and is not transmitted to the server. [PLEASE CHECK AND ADAPT if, e.g.,
        login/session cookies are added later.]
      </p>

      <h2>7. Your rights</h2>
      <p>
        Subject to applicable law, you have the right to access (Art. 15 GDPR), rectification
        (Art. 16 GDPR), erasure (Art. 17 GDPR), restriction of processing (Art. 18 GDPR), data
        portability (Art. 20 GDPR), and objection to processing (Art. 21 GDPR). You also have the
        right to lodge a complaint with a data protection supervisory authority (Art. 77 GDPR).
      </p>

      <h2>8. Storage period</h2>
      <p>
        Ingested publication metadata and generated digests are stored for as long as they are
        needed for the application's purpose (building a searchable archive). [PLEASE FILL IN if
        a fixed retention/deletion period is desired.]
      </p>

      <p className="muted">Last updated: [PLEASE FILL IN: date of last update]</p>
    </>
  );
}

function DatenschutzZH() {
  return (
    <>
      <h1>隐私政策</h1>
      <LegalNotice />

      <h2>1. 数据控制者</h2>
      <p>
        依据《通用数据保护条例》（GDPR），本应用的数据控制者为：
        <br />
        [请填写：姓名、地址、电子邮箱 — 参见法律声明页]
      </p>

      <h2>2. 数据处理概览</h2>
      <p>
        本应用是一款个人研究工具，用于抓取公开可获取的科学出版物（arXiv、bioRxiv、medRxiv、PubMed、Europe
        PMC），通过人工智能语言模型进行摘要，并以摘要（digest）形式提供。本应用不为终端用户建立账户或用户画像。
      </p>

      <h2>3. 服务器日志文件</h2>
      <p>
        访问本应用时，托管服务商/网络服务器会自动处理技术性访问数据（包括 IP
        地址、日期/时间、请求的
        URL、所使用的浏览器）。法律依据为 GDPR 第 6 条第 1 款 (f)
        项（出于运营安全与故障分析的正当利益）。这些数据不会与其他数据源合并。
        <br />
        托管服务商：[请填写]
      </p>

      <h2>4. 通过人工智能服务（Anthropic API）进行的处理</h2>
      <p>
        为筛选、批判性评估和总结出版物，抓取到的论文标题与摘要会通过加密连接传输至 Anthropic API（Anthropic
        PBC，美国）。此过程中不会传输本应用终端用户的任何个人数据——仅传输科学出版物的文本内容，以及在您使用即时问答功能时您所输入的问题。法律依据为
        GDPR 第 6 条第 1 款 (f) 项（自动化文献分析的正当利益），若您主动使用问答功能，则依据 GDPR 第 6 条第 1 款
        (b) 项。
      </p>
      <p>
        [请核实：如用于商业性/公开性部署，须与 Anthropic
        签订数据处理协议（DPA），并在此处引用。当前信息请参见 Anthropic 的隐私声明：
        https://www.anthropic.com/legal/privacy。]
      </p>

      <h2>5. 外部科学数据源</h2>
      <p>
        在自动抓取新出版物时，本应用会向 arXiv、bioRxiv、medRxiv、PubMed（NCBI）及 Europe PMC
        的公开接口发送请求。此过程中不会向这些服务传输本应用终端用户的任何个人数据。
      </p>

      <h2>6. Cookie 与本地存储</h2>
      <p>
        本应用不使用跟踪或分析类 Cookie。浏览器的“本地存储（local
        storage）”中仅保存纯功能性、非个人化的设置（浅色/深色主题、语言选择、哪些摘要已被打开）——这些数据不会离开您的设备，也不会传输至服务器。[如后续新增登录/会话
        Cookie，请核实并调整本节内容。]
      </p>

      <h2>7. 您的权利</h2>
      <p>
        依据适用法律，您享有查询权（GDPR 第 15 条）、更正权（第 16
        条）、删除权（第
        17 条）、限制处理权（第 18 条）、数据可携权（第 20 条）以及反对处理权（第 21
        条）。此外，您有权向数据保护监管机构提出申诉（第 77 条）。
      </p>

      <h2>8. 存储期限</h2>
      <p>
        抓取的出版物元数据及生成的摘要将被保存，直至其不再为本应用之目的（建立可检索的档案库）所必需。[如需固定的删除期限，请在此填写。]
      </p>

      <p className="muted">最近更新：[请填写：最近一次更新的日期]</p>
    </>
  );
}

export default function Datenschutz() {
  const { locale } = useI18n();
  return (
    <div className="legal-page">
      {locale === "de" && <DatenschutzDE />}
      {locale === "en" && <DatenschutzEN />}
      {locale === "zh" && <DatenschutzZH />}
    </div>
  );
}
