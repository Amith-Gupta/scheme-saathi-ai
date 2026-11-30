"""Deterministic, verifiable eligibility assessment and scheme discovery ranking."""

from typing import Any, Dict, List, Optional


OCCUPATION_SYNONYMS = {
    "farmer": {"farmer", "agriculture", "kisan", "rythu", "cultivator", "farm"},
    "student": {"student", "college", "school", "scholar", "learner", "youth"},
    "artisan": {
        "artisan",
        "craftsperson",
        "carpenter",
        "blacksmith",
        "goldsmith",
        "potter",
        "tailor",
        "mason",
        "barber",
        "cobbler",
        "weaver",
        "sculptor",
        "washerman",
    },
    "vendor": {"vendor", "street vendor", "hawker", "small trader", "shopkeeper"},
    "business": {"business", "entrepreneur", "self-employed", "msme", "shopkeeper", "dairy", "service provider"},
    "homemaker": {"homemaker", "housewife", "woman"},
    "worker": {"worker", "laborer", "labourer", "daily wage", "domestic worker", "migrant worker", "construction", "gig worker"},
    "senior citizen": {"senior", "senior citizen", "elderly", "retired"},
}

NEED_KEYWORDS = {
    "Agriculture": {"farm", "farmer", "crop", "kisan", "land", "agriculture", "seed", "irrigation", "fasal", "bima", "insurance"},
    "Healthcare": {"health", "hospital", "medical", "treatment", "insurance", "doctor", "surgery", "senior"},
    "Business & Loans": {"loan", "business", "credit", "shop", "vendor", "startup", "mudra", "svanidhi", "capital"},
    "Artisans & Skills": {"artisan", "tool", "toolkit", "carpenter", "tailor", "potter", "vishwakarma", "skill", "craft"},
    "Housing": {"house", "home", "housing", "awas", "pucca", "shelter"},
    "Pension & Social Security": {"pension", "retirement", "old age", "atal", "monthly income", "nsap", "widow", "disability"},
    "Education & Scholarships": {"scholarship", "study", "school", "college", "tuition", "student", "education", "skill"},
    "Women & Child": {"girl", "daughter", "woman", "women", "sukanya", "marriage", "child", "maternity", "pregnant", "matru"},
    "Energy & Welfare": {"gas", "lpg", "cooking", "cylinder", "ujjwala", "stove", "solar", "rooftop", "electricity", "bijli", "surya"},
    "Financial Inclusion": {"bank", "account", "jan dhan", "pmjdy", "rupay", "overdraft", "zero balance"},
    "Employment & Social Security": {"eshram", "e-shram", "uan", "unorganised", "worker", "gig", "labour", "labor"},
}


def _normalize_occupation(occupation: Optional[str]) -> str:
    return (occupation or "").strip().lower()


def _occupation_matches(user_occ: str, rule_occs: List[str]) -> bool:
    if not user_occ or "all" in rule_occs:
        return True
    if user_occ in rule_occs:
        return True
    for rule_occ in rule_occs:
        if rule_occ in user_occ or user_occ in rule_occ:
            return True
    for group_terms in OCCUPATION_SYNONYMS.values():
        if any(term in user_occ for term in group_terms):
            if any(rule_occ in group_terms for rule_occ in rule_occs):
                return True
    return False


def evaluate_scheme_eligibility(
    scheme: Dict[str, Any], profile: Dict[str, Any]
) -> Dict[str, Any]:
    """Evaluate a user profile deterministically against a scheme's verified rules.

    Never fabricates rules: explicitly distinguishes hard disqualifiers from
    criteria that require official portal verification (e.g., SECC/land records).
    """
    rules = scheme.get("eligibility_rules", {})
    passed: List[str] = []
    failed: List[str] = []
    verification_needed: List[str] = []
    score = 50

    age = profile.get("age")
    if age is not None and age != "":
        try:
            age_val = int(age)
        except (TypeError, ValueError):
            age_val = None
    else:
        age_val = None

    gender = (profile.get("gender") or "").strip().lower()
    occupation = _normalize_occupation(profile.get("occupation"))
    state = (profile.get("state") or "").strip()
    rural_urban = (profile.get("rural_urban") or "").strip().lower()
    income = profile.get("annual_income_inr")
    if income is not None and income != "":
        try:
            income_val = int(income)
        except (TypeError, ValueError):
            income_val = None
    else:
        income_val = None
    requirement = (profile.get("requirement") or "").strip().lower()

    # 1. State / Location check
    states_eligible = scheme.get("states_eligible", ["All India"])
    if state:
        if "All India" in states_eligible or any(
            s.lower() == state.lower() for s in states_eligible
        ):
            passed.append(f"Available in {state}")
            score += 10
        else:
            failed.append(
                f"Only listed for {', '.join(states_eligible)} (selected: {state})"
            )
            score -= 40

    # 2. Rural / Urban check
    rule_area = (rules.get("rural_urban") or "both").lower()
    if rural_urban and rural_urban != "any":
        if rule_area == "both" or rule_area == rural_urban:
            passed.append(f"Applicable to {rural_urban} residents")
            score += 5
        else:
            failed.append(
                f"Scheme targets {rule_area} areas (profile is {rural_urban})"
            )
            score -= 35

    # 3. Gender check
    rule_gender = (rules.get("gender") or "any").lower()
    if gender and gender != "any":
        if rule_gender == "any" or rule_gender == gender:
            passed.append(f"Matches gender criterion ({rule_gender})")
            score += 8
        else:
            failed.append(
                f"Scheme is specifically for {rule_gender} beneficiaries"
            )
            score -= 45

    # 4. Age check (with special 70+ expansion handling for AB PM-JAY)
    min_age = rules.get("min_age")
    max_age = rules.get("max_age")
    if age_val is not None:
        if scheme["slug"] == "ayushman-bharat-pmjay" and age_val >= 70:
            passed.append(
                "Age 70+ qualifies under the Senior Citizen ₹5 lakh expansion irrespective of income"
            )
            score += 25
        else:
            if min_age is not None and age_val < min_age:
                failed.append(f"Minimum age required is {min_age} years (given: {age_val})")
                score -= 40
            elif max_age is not None and age_val > max_age:
                if scheme["slug"] == "sukanya-samriddhi-yojana":
                    failed.append(
                        f"Girl child account must be opened before age 10 (given age: {age_val}; if you are a parent opening for a daughter under 10, check her age)"
                    )
                else:
                    failed.append(f"Maximum age limit is {max_age} years (given: {age_val})")
                score -= 40
            elif min_age is not None or max_age is not None:
                bounds = f"{min_age or 0}–{max_age or 'above'} years"
                passed.append(f"Age {age_val} is within eligible range ({bounds})")
                score += 12

    # 5. Income check
    max_income = rules.get("max_annual_income_inr")
    if income_val is not None and max_income is not None:
        if income_val <= max_income:
            passed.append(
                f"Annual income ₹{income_val:,} is within ₹{max_income:,} reference ceiling"
            )
            score += 10
        else:
            failed.append(
                f"Annual income ₹{income_val:,} exceeds ₹{max_income:,} reference threshold"
            )
            score -= 35

    # 6. Occupation check
    rule_occs = rules.get("occupations", ["all"])
    if occupation:
        if _occupation_matches(occupation, rule_occs):
            if "all" not in rule_occs:
                passed.append(f"Occupation '{occupation}' aligns with scheme target group")
                score += 22
            else:
                passed.append("Open across general occupations subject to scheme criteria")
                score += 5
        else:
            # Any scheme with explicit occupation restrictions (no "all") marks mismatched occupations ineligible
            if "all" not in rule_occs:
                failed.append(
                    f"Targeted specifically at {', '.join(rule_occs[:4])} (profile: {occupation})"
                )
                score -= 30

    # 7. Requirement keyword relevance boost
    if requirement:
        cat_keywords = NEED_KEYWORDS.get(scheme["category"], set())
        haystack = f"{scheme['name']} {scheme['summary']} {' '.join(scheme['benefits'])}".lower()
        if any(kw in requirement for kw in cat_keywords) or any(
            word in haystack for word in requirement.split() if len(word) > 2
        ):
            passed.append(f"Matches your stated need ('{profile.get('requirement')}')")
            score += 25

    # Official verification notes for non-trivial external databases
    for criterion in rules.get("criteria_list", []):
        verification_needed.append(criterion)

    if failed:
        status = "not_eligible"
    elif passed and len(passed) >= 2:
        status = "likely_eligible"
    else:
        status = "needs_verification"

    if scheme.get("verification_status") == "sample_demo":
        score -= 10  # Prefer verified official schemes ahead of sample demos

    return {
        "status": status,
        "score": max(0, min(100, score)),
        "passed_checks": passed,
        "failed_checks": failed,
        "verification_needed": verification_needed,
        "exclusions": rules.get("exclusions", []),
    }


def discover_schemes(
    schemes: List[Dict[str, Any]],
    profile: Dict[str, Any],
    include_not_eligible: bool = False,
) -> List[Dict[str, Any]]:
    """Rank and annotate schemes for a citizen profile."""
    results: List[Dict[str, Any]] = []
    for scheme in schemes:
        assessment = evaluate_scheme_eligibility(scheme, profile)
        if not include_not_eligible and assessment["status"] == "not_eligible":
            continue
        enriched = dict(scheme)
        enriched["eligibility_assessment"] = assessment
        results.append(enriched)

    status_rank = {"likely_eligible": 0, "needs_verification": 1, "not_eligible": 2}
    results.sort(
        key=lambda item: (
            status_rank.get(item["eligibility_assessment"]["status"], 2),
            1 if item["is_sample"] else 0,
            -item["eligibility_assessment"]["score"],
        )
    )
    return results

