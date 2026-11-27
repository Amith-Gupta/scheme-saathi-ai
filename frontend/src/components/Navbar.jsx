import { useState } from 'react';
import { Globe, Menu, X } from 'lucide-react';
import { LANGUAGES, UI_COPY } from '../constants/languages';

export function LogoMark({ onClick, language = 'en' }) {
  const copy = UI_COPY[language] || UI_COPY.en;
  return (
    <button type="button" className="logo" onClick={onClick} aria-label="Scheme Saathi AI home">
      <span className="logo-mark">
        <span>सा</span>
      </span>
      <span className="logo-copy">
        <b>SCHEME SAATHI</b>
        <small>{copy.brandSubtitle}</small>
      </span>
    </button>
  );
}

export default function Navbar({ screen, go, language, onLanguageChange, healthStatus }) {
  const [menuOpen, setMenuOpen] = useState(false);
  const copy = UI_COPY[language] || UI_COPY.en;

  const handleNav = (targetScreen, scrollSelector = null) => {
    go(targetScreen);
    setMenuOpen(false);
    if (scrollSelector) {
      setTimeout(() => {
        document.querySelector(scrollSelector)?.scrollIntoView({ behavior: 'smooth' });
      }, 60);
    }
  };

  return (
    <header className="navbar">
      <LogoMark onClick={() => handleNav('home')} language={language} />

      <nav className={menuOpen ? 'nav-links open' : 'nav-links'}>
        <button
          type="button"
          className={screen === 'home' ? 'active' : ''}
          onClick={() => handleNav('home')}
        >
          {copy.nav.home}
        </button>
        <button
          type="button"
          className={screen === 'results' || screen === 'details' || screen === 'profile' ? 'active' : ''}
          onClick={() => handleNav('results')}
        >
          {copy.nav.explore}
        </button>
        <button type="button" onClick={() => handleNav('home', '#how')}>
          {copy.nav.howItWorks}
        </button>
        <button type="button" onClick={() => handleNav('home', '#about')}>
          {copy.nav.about}
        </button>
      </nav>

      <div className="nav-actions">
        {healthStatus && (
          <span
            title={
              healthStatus.status === 'ok'
                ? `Backend connected (${healthStatus.schemes_loaded} schemes · ${
                    healthStatus.llm_configured ? healthStatus.llm_provider : 'Grounded SQLite'
                  })`
                : 'Backend server unreachable on port 5000'
            }
            className="hidden sm:inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border border-[#dfe7f1] bg-[#f7f9fc] text-[11px] font-semibold text-[#475569]"
          >
            <span
              className={`w-2 h-2 rounded-full ${
                healthStatus.status === 'ok' ? 'bg-[#16865b]' : 'bg-[#f39a36]'
              }`}
            />
            {healthStatus.status === 'ok'
              ? healthStatus.llm_configured
                ? copy.nav.aiReady
                : copy.nav.connected
              : copy.nav.offline}
          </span>
        )}

        <div className="language-pill-wrap">
          <div className="language-pill">
            <Globe size={16} />
            <select
              aria-label="Select Language"
              value={language}
              onChange={(e) => onLanguageChange(e.target.value)}
            >
              {LANGUAGES.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.badge} · {lang.nativeName}
                </option>
              ))}
            </select>
          </div>
        </div>

        <button type="button" className="button small" onClick={() => handleNav('language')}>
          {copy.nav.startConversation}
        </button>

        <button
          type="button"
          className="menu-button"
          onClick={() => setMenuOpen((o) => !o)}
          aria-label="Toggle navigation"
        >
          {menuOpen ? <X size={22} /> : <Menu size={22} />}
        </button>
      </div>
    </header>
  );
}
