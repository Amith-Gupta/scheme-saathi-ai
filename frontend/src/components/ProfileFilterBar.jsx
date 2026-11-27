import { Filter, RotateCcw, Search } from 'lucide-react';
import { INDIAN_STATES, OCCUPATION_OPTIONS } from '../constants/languages';

export default function ProfileFilterBar({
  profile,
  onProfileChange,
  onDiscover,
  onReset,
  includeSamples,
  onToggleSamples,
  includeNotEligible,
  onToggleNotEligible,
  loading,
}) {
  const handleField = (field, value) => {
    onProfileChange({ ...profile, [field]: value });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onDiscover();
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="bg-white rounded-2xl border border-slate-200 shadow-xs p-5 sm:p-6 space-y-4"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
        <div className="flex items-center gap-2">
          <Filter className="w-5 h-5 text-[#E06D1B]" />
          <h2 className="text-base sm:text-lg font-bold text-[#0B2545]">
            Citizen Profile & Scheme Discovery
          </h2>
        </div>
        <p className="text-xs text-slate-500">
          Enter your details to rank schemes and run deterministic eligibility checks.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3">
        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1">Age (Years)</label>
          <input
            type="number"
            min="0"
            max="110"
            placeholder="e.g. 38"
            value={profile.age}
            onChange={(e) => handleField('age', e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-[#0B2545] focus:ring-2 focus:ring-[#0B2545]/10 focus:outline-none"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1">Occupation</label>
          <select
            value={profile.occupation}
            onChange={(e) => handleField('occupation', e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white focus:border-[#0B2545] focus:ring-2 focus:ring-[#0B2545]/10 focus:outline-none"
          >
            {OCCUPATION_OPTIONS.map((opt) => (
              <option key={opt.label} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1">State / UT</label>
          <select
            value={profile.state}
            onChange={(e) => handleField('state', e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white focus:border-[#0B2545] focus:ring-2 focus:ring-[#0B2545]/10 focus:outline-none"
          >
            <option value="">All India / Any State</option>
            {INDIAN_STATES.map((st) => (
              <option key={st} value={st}>
                {st}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1">Area</label>
          <select
            value={profile.rural_urban}
            onChange={(e) => handleField('rural_urban', e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white focus:border-[#0B2545] focus:ring-2 focus:ring-[#0B2545]/10 focus:outline-none"
          >
            <option value="any">Rural & Urban</option>
            <option value="rural">Rural (Gramin)</option>
            <option value="urban">Urban</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1">Gender</label>
          <select
            value={profile.gender}
            onChange={(e) => handleField('gender', e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white focus:border-[#0B2545] focus:ring-2 focus:ring-[#0B2545]/10 focus:outline-none"
          >
            <option value="any">Any</option>
            <option value="female">Female</option>
            <option value="male">Male</option>
            <option value="other">Other</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1">
            Annual Income (₹)
          </label>
          <input
            type="number"
            min="0"
            step="10000"
            placeholder="e.g. 200000"
            value={profile.annual_income_inr}
            onChange={(e) => handleField('annual_income_inr', e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-[#0B2545] focus:ring-2 focus:ring-[#0B2545]/10 focus:outline-none"
          />
        </div>
      </div>

      <div className="flex flex-col lg:flex-row gap-3 lg:items-center lg:justify-between pt-1">
        <div className="flex-1">
          <input
            type="text"
            placeholder="Specific requirement (e.g., health insurance, business loan, house, gas connection, scholarship)..."
            value={profile.requirement}
            onChange={(e) => handleField('requirement', e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm focus:border-[#0B2545] focus:ring-2 focus:ring-[#0B2545]/10 focus:outline-none"
          />
        </div>

        <div className="flex flex-wrap items-center gap-4">
          <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={includeSamples}
              onChange={(e) => onToggleSamples(e.target.checked)}
              className="rounded border-slate-300 text-[#0B2545]"
            />
            Include Sample State Demos
          </label>

          <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={includeNotEligible}
              onChange={(e) => onToggleNotEligible(e.target.checked)}
              className="rounded border-slate-300 text-[#0B2545]"
            />
            Show Non-Matching
          </label>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={onReset}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-slate-300 text-xs sm:text-sm font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer"
            >
              <RotateCcw className="w-4 h-4" />
              Reset
            </button>
            <button
              type="submit"
              disabled={loading}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#0B2545] hover:bg-[#143A68] disabled:opacity-60 text-white text-xs sm:text-sm font-semibold shadow-xs cursor-pointer"
            >
              <Search className="w-4 h-4" />
              {loading ? 'Checking...' : 'Find Eligible Schemes'}
            </button>
          </div>
        </div>
      </div>
    </form>
  );
}

