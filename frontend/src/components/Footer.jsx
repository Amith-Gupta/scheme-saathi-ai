import { ShieldCheck } from 'lucide-react';
import { UI_COPY } from '../constants/languages';
import { LogoMark } from './Navbar';

export default function Footer({ go, language = 'en' }) {
  const copy = UI_COPY[language] || UI_COPY.en;
  const f = copy.footer;

  return (
    <footer className="site-footer">
      <div className="footer-grid">
        <div>
          <LogoMark onClick={() => go('home')} language={language} />
          <p>{f.tagline}</p>
        </div>

        <div>
          <h4>{f.discoverTitle}</h4>
          <button type="button" onClick={() => go('results')}>
            {f.exploreSchemes}
          </button>
          <button type="button" onClick={() => go('chat')}>
            {f.askSaathi}
          </button>
          <button type="button" onClick={() => go('profile')}>
            {f.checkEligibility}
          </button>
        </div>

        <div>
          <h4>{f.supportTitle}</h4>
          <button type="button" onClick={() => go('language')}>
            {f.languageSettings}
          </button>
          <button
            type="button"
            onClick={() => {
              go('home');
              setTimeout(() => document.querySelector('#how')?.scrollIntoView({ behavior: 'smooth' }), 60);
            }}
          >
            {f.howItWorks}
          </button>
          <button
            type="button"
            onClick={() => {
              go('home');
              setTimeout(() => document.querySelector('#about')?.scrollIntoView({ behavior: 'smooth' }), 60);
            }}
          >
            {f.aboutProject}
          </button>
        </div>

        <div>
          <h4>{f.languagesTitle}</h4>
          <p>
            हिन्दी · తెలుగు · தமிழ்
            <br />
            ಕನ್ನಡ · മലയാളം · English
          </p>
        </div>
      </div>

      <div className="disclaimer">
        <ShieldCheck size={18} />
        <p>
          <b>{f.disclaimerBold}</b> {f.disclaimerText}
        </p>
      </div>

      <div className="footer-bottom">
        <span>{f.copyright}</span>
        <span>{f.builtBy}</span>
      </div>
    </footer>
  );
}
