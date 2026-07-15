import { Routes, Route } from "react-router-dom";
import Nav from "./components/Nav";
import Footer from "./components/Footer";
import CommandPalette from "./components/CommandPalette";
import { ToastProvider } from "./components/ToastProvider";
import { I18nProvider } from "./i18n/I18nProvider";
import HomePage from "./pages/HomePage";
import AboutPage from "./pages/AboutPage";
import DigestListPage from "./pages/DigestListPage";
import DigestDetailPage from "./pages/DigestDetailPage";
import QueryPage from "./pages/QueryPage";
import Impressum from "./pages/legal/Impressum";
import Datenschutz from "./pages/legal/Datenschutz";
import AGB from "./pages/legal/AGB";

export default function App() {
  return (
    <I18nProvider>
      <ToastProvider>
        <div className="app-shell">
          <Nav />
          <main className="content">
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/digests" element={<DigestListPage />} />
              <Route path="/about" element={<AboutPage />} />
              <Route path="/digest/:date" element={<DigestDetailPage />} />
              <Route path="/query" element={<QueryPage />} />
              <Route path="/impressum" element={<Impressum />} />
              <Route path="/datenschutz" element={<Datenschutz />} />
              <Route path="/agb" element={<AGB />} />
            </Routes>
          </main>
          <Footer />
        </div>
        <CommandPalette />
      </ToastProvider>
    </I18nProvider>
  );
}
