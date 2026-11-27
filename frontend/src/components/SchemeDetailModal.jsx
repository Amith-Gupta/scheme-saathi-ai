import { useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  ClipboardCheck,
  ExternalLink,
  FileCheck,
  HelpCircle,
  ListOrdered,
  ShieldCheck,
  Volume2,
  VolumeX,
  X,
  XCircle,
} from 'lucide-react';
import { checkEligibilityApi } from '../services/api';

export default function SchemeDetailModal({
  scheme,
  language,
  speechLang,
  profile,
  onClose,
  tts,
}) {
  const [liveAssessment, setLiveAssessment] = useState(scheme?.eligibility_assessment || null);
  const [checking, setChecking] = useState(false);

  if (!scheme) return null;

  const handleRunEligibilityCheck = async () => {
    setChecking(true);
    try {
      const res = await checkEligibilityApi({
        slug: scheme.slug,
        language,
        profile,
      });
      setLiveAssessment(res.eligibility_assessment);
    } catch {
      // Keep existing assessment if request fails
    } finally {
      setChecking(false);
    }
  };

  const summarySpeechText = `${scheme.localized_name || scheme.name}. ${
    scheme.localized_summary || scheme.summary
  }. Key benefits: ${scheme.benefits.join('. ')}. Required documents: ${scheme.documents.join(', ')}.`;

  const isSpeakingThis = tts.isSpeaking && tts.speakingMessageId === `modal-${scheme.slug}`;

  return (
    <div
      className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-xs flex items-center justify-center p-3 sm:p-6 overflow-y-auto"
      role="dialog"
      aria-modal="true"
      aria-label={scheme.name}
    >
      <div className="bg-white rounded-3xl max-w-3xl w-full max-h-[90vh] overflow-y-auto shadow-2xl border border-slate-200">
        {/* Header */}
        <div className="sticky top-0 z-10 bg-white/95 backdrop-blur border-b border-slate-200 px-6 py-4 flex items-start justify-between gap-4">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-slate-100 text-[#0B2545]">
                {scheme.category}
              </span>
              {scheme.is_sample ? (
                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-100 text-amber-900 border border-amber-300">
                  <AlertTriangle className="w-3.5 h-3.5" />
                  SAMPLE DEMO DATA
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-800 border border-emerald-200">
                  <ShieldCheck className="w-3.5 h-3.5" />
                  Verified Official Portal
                </span>
              )}
            </div>
            <h2 className="text-xl sm:text-2xl font-extrabold text-[#0B2545]">
              {scheme.localized_name || scheme.name}
            </h2>
            <p className="text-xs text-slate-500">
              {scheme.ministry} • States: {scheme.states_eligible.join(', ')}
            </p>
          </div>

          <button
            type="button"
            onClick={onClose}
            aria-label="Close scheme details"
            className="p-2 rounded-xl text-slate-500 hover:bg-slate-100 hover:text-slate-900 cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Body */}
        <div className="p-6 space-y-6">
          {/* Verification notice */}
          <div
            className={`rounded-2xl p-4 border text-xs sm:text-sm ${
              scheme.is_sample
                ? 'bg-amber-50 border-amber-300 text-amber-950'
                : 'bg-emerald-50/70 border-emerald-200 text-emerald-950'
            }`}
          >
            <p className="font-semibold mb-0.5">
              {scheme.is_sample ? 'Sample / Unverified Placeholder Notice' : 'Source Verification'}
            </p>
            <p>{scheme.verification_note}</p>
          </div>

          {/* Voice Readout + Official Portal Actions */}
          <div className="flex flex-wrap items-center gap-3">
            {tts.isSupported && (
              <button
                type="button"
                onClick={() =>
                  isSpeakingThis
                    ? tts.stop()
                    : tts.speak(summarySpeechText, speechLang, `modal-${scheme.slug}`)
                }
                className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-orange-50 hover:bg-orange-100 text-[#C95E12] border border-orange-200 text-sm font-semibold cursor-pointer"
              >
                {isSpeakingThis ? (
                  <>
                    <VolumeX className="w-4 h-4" />
                    Stop Voice
                  </>
                ) : (
                  <>
                    <Volume2 className="w-4 h-4" />
                    Listen to Summary
                  </>
                )}
              </button>
            )}

            <button
              type="button"
              onClick={handleRunEligibilityCheck}
              disabled={checking}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-[#0B2545] text-sm font-semibold cursor-pointer"
            >
              <ClipboardCheck className="w-4 h-4" />
              {checking ? 'Checking...' : 'Check Against My Profile'}
            </button>

            <a
              href={scheme.official_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-[#0B2545] hover:bg-[#153E70] text-white text-sm font-semibold ml-auto"
            >
              Open Official Portal
              <ExternalLink className="w-4 h-4" />
            </a>
          </div>

          {/* Profile Eligibility Evaluation */}
          {liveAssessment && (
            <section className="rounded-2xl border border-slate-200 bg-slate-50 p-4 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold text-[#0B2545] flex items-center gap-2">
                  {liveAssessment.status === 'likely_eligible' && (
                    <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  )}
                  {liveAssessment.status === 'needs_verification' && (
                    <HelpCircle className="w-4 h-4 text-sky-600" />
                  )}
                  {liveAssessment.status === 'not_eligible' && (
                    <XCircle className="w-4 h-4 text-rose-600" />
                  )}
                  Profile Eligibility Assessment
                </h3>
                <span className="text-xs font-bold uppercase tracking-wide text-slate-600">
                  {liveAssessment.status.replace('_', ' ')}
                </span>
              </div>

              {liveAssessment.passed_checks?.length > 0 && (
                <ul className="space-y-1 text-xs sm:text-sm text-emerald-900">
                  {liveAssessment.passed_checks.map((item) => (
                    <li key={item} className="flex items-start gap-2">
                      <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              )}

              {liveAssessment.failed_checks?.length > 0 && (
                <ul className="space-y-1 text-xs sm:text-sm text-rose-800">
                  {liveAssessment.failed_checks.map((item) => (
                    <li key={item} className="flex items-start gap-2">
                      <XCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          )}

          {/* Benefits */}
          <section className="space-y-2.5">
            <h3 className="text-base font-bold text-[#0B2545]">Scheme Benefits</h3>
            <ul className="space-y-2">
              {scheme.benefits.map((benefit) => (
                <li
                  key={benefit}
                  className="flex items-start gap-2.5 text-sm text-slate-700 bg-slate-50 rounded-xl p-3 border border-slate-100"
                >
                  <CheckCircle2 className="w-4 h-4 text-[#138808] shrink-0 mt-0.5" />
                  <span>{benefit}</span>
                </li>
              ))}
            </ul>
          </section>

          {/* Official Eligibility & Exclusions */}
          <section className="grid sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <h3 className="text-base font-bold text-[#0B2545]">Official Eligibility Criteria</h3>
              <ul className="space-y-1.5 text-sm text-slate-700 list-disc pl-5">
                {scheme.eligibility_rules?.criteria_list?.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
            </div>
            <div className="space-y-2">
              <h3 className="text-base font-bold text-[#0B2545]">Key Exclusions</h3>
              <ul className="space-y-1.5 text-sm text-slate-700 list-disc pl-5">
                {scheme.eligibility_rules?.exclusions?.map((ex) => (
                  <li key={ex}>{ex}</li>
                ))}
              </ul>
            </div>
          </section>

          {/* Required Documents */}
          <section className="space-y-2.5">
            <h3 className="text-base font-bold text-[#0B2545] flex items-center gap-2">
              <FileCheck className="w-5 h-5 text-[#E06D1B]" />
              Required Documents
            </h3>
            <div className="grid sm:grid-cols-2 gap-2">
              {scheme.documents.map((doc) => (
                <div
                  key={doc}
                  className="flex items-start gap-2 text-sm text-slate-800 bg-orange-50/50 border border-orange-100 rounded-xl px-3.5 py-2.5"
                >
                  <span className="w-2 h-2 rounded-full bg-[#E06D1B] mt-1.5 shrink-0" />
                  <span>{doc}</span>
                </div>
              ))}
            </div>
          </section>

          {/* Application Procedure */}
          <section className="space-y-2.5">
            <h3 className="text-base font-bold text-[#0B2545] flex items-center gap-2">
              <ListOrdered className="w-5 h-5 text-[#0B2545]" />
              Step-by-Step Application Procedure
            </h3>
            <ol className="space-y-2">
              {scheme.application_steps.map((step, index) => (
                <li
                  key={step}
                  className="flex items-start gap-3 text-sm text-slate-700 bg-white border border-slate-200 rounded-xl p-3"
                >
                  <span className="w-6 h-6 rounded-full bg-[#0B2545] text-white text-xs font-bold flex items-center justify-center shrink-0">
                    {index + 1}
                  </span>
                  <span>{step}</span>
                </li>
              ))}
            </ol>
          </section>
        </div>
      </div>
    </div>
  );
}

