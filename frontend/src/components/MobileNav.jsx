import { Globe, Home, Mic, Search, User } from 'lucide-react';
import { UI_COPY } from '../constants/languages';

export default function MobileNav({ screen, go, language = 'en' }) {
  if (screen === 'chat') return null;

  const copy = (UI_COPY[language] || UI_COPY.en).mobileNav;

  return (
    <nav className="mobile-nav" aria-label="Mobile navigation">
      <button type="button" className={screen === 'home' ? 'active' : ''} onClick={() => go('home')}>
        <Home size={20} />
        <span>{copy.home}</span>
      </button>

      <button
        type="button"
        className={screen === 'results' || screen === 'details' ? 'active' : ''}
        onClick={() => go('results')}
      >
        <Search size={20} />
        <span>{copy.explore}</span>
      </button>

      <button
        type="button"
        className="mobile-mic"
        onClick={() => go('chat')}
        aria-label="Open voice assistant"
      >
        <Mic size={24} />
      </button>

      <button
        type="button"
        className={screen === 'profile' ? 'active' : ''}
        onClick={() => go('profile')}
      >
        <User size={20} />
        <span>{copy.profile}</span>
      </button>

      <button
        type="button"
        className={screen === 'language' ? 'active' : ''}
        onClick={() => go('language')}
      >
        <Globe size={20} />
        <span>{copy.language}</span>
      </button>
    </nav>
  );
}
