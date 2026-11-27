import { ArrowRight, Check, Globe, Mic } from 'lucide-react';
import { LANGUAGES, UI_COPY } from '../constants/languages';

export default function LanguageFlowPage({ language, onLanguageChange, go }) {
  const selectedLang = LANGUAGES.find((l) => l.code === language) || LANGUAGES[0];
  const copy = (UI_COPY[language] || UI_COPY.en).languagePage;

  return (
    <main className="flow-page language-page">
      <div className="flow-progress" aria-label="Step 1 of 3">
        <span className="done" />
        <span />
        <span />
      </div>

      <div className="flow-heading">
        <span className="flow-icon">
          <Globe size={27} />
        </span>
        <p>{copy.welcome}</p>
        <h1>{copy.title}</h1>
        <span>{copy.subtitle}</span>
      </div>

      <div className="language-grid">
        {LANGUAGES.map((lang) => {
          const isSelected = lang.code === language;
          return (
            <button
              key={lang.code}
              type="button"
              className={isSelected ? 'language-card selected' : 'language-card'}
              onClick={() => onLanguageChange(lang.code)}
            >
              <span className="lang-code">{lang.badge}</span>
              <span>
                <b>{lang.nativeName}</b>
                <small>{lang.name}</small>
              </span>
              <i>{lang.hello}</i>
              {isSelected && (
                <span className="selected-check">
                  <Check size={15} />
                </span>
              )}
            </button>
          );
        })}
      </div>

      <div className="flow-actions">
        <p>
          <Mic size={18} /> {copy.micHintPrefix} ({selectedLang.speechLang})
        </p>
        <button type="button" className="button large" onClick={() => go('chat')}>
          {copy.continueBtn} <ArrowRight size={18} />
        </button>
      </div>
    </main>
  );
}
