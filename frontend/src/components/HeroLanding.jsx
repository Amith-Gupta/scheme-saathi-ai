import { ArrowRight, Check, FileText, Globe, Mic, Sparkles } from 'lucide-react';
import { UI_COPY } from '../constants/languages';
import Footer from './Footer';

export default function HeroLanding({ language, go, schemeCount }) {
  const copy = UI_COPY[language] || UI_COPY.en;

  const featureIcons = [Mic, Globe, Sparkles];
  const featureTargets = ['chat', 'language', 'profile'];
  const stepIcons = [Globe, Mic, FileText];

  return (
    <>
      <main>
        {/* Hero */}
        <section className="hero">
          <div className="hero-copy">
            <div className="eyebrow">
              <span className="live-dot" />
              {copy.eyebrow}
            </div>

            <h1>
              {copy.heroTitleTop}
              <br />
              <em>{copy.heroTitleAccent}</em>
            </h1>

            <p className="hero-lead">{copy.heroSubtitle}</p>

            <div className="hero-actions">
              <button type="button" className="button large" onClick={() => go('language')}>
                <Mic size={19} />
                {copy.startConvBtn}
                <ArrowRight size={18} />
              </button>
              <button
                type="button"
                className="button large secondary"
                onClick={() => go('results')}
              >
                {copy.exploreBtn}
              </button>
            </div>

            <div className="trust-row">
              <span>
                <Check size={16} /> {copy.heroTrust.free}
              </span>
              <span>
                <Check size={16} /> {copy.heroTrust.noAccount}
              </span>
              <span>
                <Check size={16} /> {schemeCount || 12} {copy.heroTrust.curatedCountSuffix}
              </span>
            </div>
          </div>

          <div className="hero-visual">
            <div className="hero-image-wrap">
              <img
                src="/scheme-saathi-hero.png"
                alt="An Indian citizen using the Scheme Saathi voice assistant"
              />
            </div>

            <div className="floating-card transcript">
              <span className="sound-bars" aria-hidden="true">
                <i />
                <i />
                <i />
                <i />
                <i />
              </span>
              <div>
                <b>{copy.listeningPreviewTitle}</b>
                <small>{copy.listeningPreviewQuote}</small>
              </div>
            </div>

            <div className="floating-card match">
              <span className="match-icon">
                <Sparkles size={17} />
              </span>
              <div>
                <b>{copy.heroTrust.matchesTitle}</b>
                <small>{copy.heroTrust.matchesSub}</small>
              </div>
            </div>

            <span className="hero-orbit one" aria-hidden="true" />
            <span className="hero-orbit two" aria-hidden="true" />
          </div>
        </section>

        {/* Confidence Strip */}
        <section className="confidence-strip">
          <p>{copy.confidenceStrip.title}</p>
          <div>
            <span>{copy.confidenceStrip.languagesCount}</span> {copy.confidenceStrip.languagesLabel}
          </div>
          <i aria-hidden="true" />
          <div>
            <span>{copy.confidenceStrip.voiceTitle}</span> {copy.confidenceStrip.voiceLabel}
          </div>
          <i aria-hidden="true" />
          <div>
            <span>{copy.confidenceStrip.simpleTitle}</span> {copy.confidenceStrip.simpleLabel}
          </div>
          <i aria-hidden="true" />
          <div>
            <span>{copy.confidenceStrip.officialTitle}</span> {copy.confidenceStrip.officialLabel}
          </div>
        </section>

        {/* Feature Cards */}
        <section className="feature-section">
          <div className="section-heading">
            <div>
              <span className="kicker">{copy.featuresSection.kicker}</span>
              <h2>
                {copy.featuresSection.titleLine1}
                <br />
                {copy.featuresSection.titleLine2}
              </h2>
            </div>
            <p>{copy.featuresSection.subtitle}</p>
          </div>

          <div className="feature-grid">
            {copy.featuresSection.items.map((feat, idx) => {
              const Icon = featureIcons[idx];
              return (
                <article key={feat.title} className={`feature-card tone-${idx}`}>
                  <span className="feature-icon">
                    <Icon size={22} />
                  </span>
                  <span className="feature-number">0{idx + 1}</span>
                  <h3>{feat.title}</h3>
                  <p>{feat.desc}</p>
                  <button type="button" onClick={() => go(featureTargets[idx])}>
                    {copy.featuresSection.learnMore} <ArrowRight size={16} />
                  </button>
                </article>
              );
            })}
          </div>
        </section>

        {/* How It Works */}
        <section className="how-section" id="how">
          <div className="how-intro">
            <span className="kicker light">{copy.howSection.kicker}</span>
            <h2>
              {copy.howSection.titleLine1}
              <br />
              {copy.howSection.titleLine2}
            </h2>
            <p>{copy.howSection.subtitle}</p>
            <button type="button" className="text-link" onClick={() => go('language')}>
              {copy.howSection.tryNow} <ArrowRight size={17} />
            </button>
          </div>

          <div className="steps">
            {copy.howSection.steps.map((step, idx) => {
              const Icon = stepIcons[idx];
              return (
                <div key={step.title} className="step">
                  <span className="step-icon">
                    <Icon size={22} />
                  </span>
                  <div>
                    <b>0{idx + 1}</b>
                    <h3>{step.title}</h3>
                    <p>{step.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        {/* Mission Card */}
        <section className="mission" id="about">
          <div className="mission-copy">
            <span className="kicker">{copy.missionSection.kicker}</span>
            <h2>{copy.missionSection.title}</h2>
            <p>{copy.missionSection.subtitle}</p>
          </div>
          <button type="button" className="button large" onClick={() => go('language')}>
            {copy.missionSection.cta} <ArrowRight size={18} />
          </button>
        </section>
      </main>

      <Footer go={go} language={language} />
    </>
  );
}
