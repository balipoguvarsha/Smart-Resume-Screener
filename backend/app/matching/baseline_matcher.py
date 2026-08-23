"""
Deterministic Baseline Matching Engine.
Calculates a rule-based match score without LLM inference, using alias dictionaries,
token normalization, required vs preferred weights, and experience heuristics.

LIMITATIONS DOCUMENTATION:
- Lexical / Rule-based: Matches only exact tokens and mapped alias synonyms.
- Cannot evaluate semantic relevance (e.g., understands 'PostgreSQL' matches 'PostgreSQL',
  but without explicit rules cannot deduce that 'PostgreSQL' qualifies for 'relational databases').
- Does not assess quality, leadership impact, or depth of project involvement.
"""
import re
from typing import List, Set, Dict, Tuple
from backend.app.schemas.resume import CandidateProfile
from backend.app.schemas.job import JobProfile
from backend.app.schemas.matching import BaselineEvaluation
from backend.app.core.logging import logger

# Comprehensive Skill Aliases Mapping (Normalized target -> synomyms)
SKILL_ALIASES: Dict[str, Set[str]] = {
    "python": {"py", "python3", "python 3", "python2", "python programming"},
    "fastapi": {"fast api", "fast-api"},
    "django": {"django rest framework", "drf"},
    "flask": {"flask framework"},
    "react": {"reactjs", "react.js", "react native"},
    "typescript": {"ts", "type script"},
    "javascript": {"js", "ecmascript", "es6", "vanilla js"},
    "node.js": {"nodejs", "node js", "node"},
    "sql": {"structured query language", "relational sql"},
    "postgresql": {"postgres", "psql", "pgsql", "postgres db"},
    "mysql": {"my sql", "mariadb"},
    "mongodb": {"mongo", "mongo db"},
    "sqlite": {"sqlite3"},
    "redis": {"redis cache", "redis key-value"},
    "docker": {"docker containers", "docker compose", "containerization"},
    "kubernetes": {"k8s", "k8s cluster", "helm"},
    "aws": {"amazon web services", "aws cloud", "ec2", "s3", "lambda"},
    "gcp": {"google cloud platform", "google cloud"},
    "azure": {"microsoft azure", "azure cloud"},
    "ci/cd": {"cicd", "continuous integration", "github actions", "gitlab ci", "jenkins"},
    "git": {"github", "gitlab", "version control"},
    "rest api": {"restful api", "rest apis", "restful web services", "rest"},
    "graphql": {"graph ql", "apollo graphql"},
    "machine learning": {"ml", "data science", "statistical modeling"},
    "deep learning": {"dl", "neural networks", "cnn", "rnn"},
    "nlp": {"natural language processing", "text processing"},
    "llm": {"large language models", "generative ai", "genai"},
    "pytorch": {"torch"},
    "tensorflow": {"tf", "keras"},
    "scikit-learn": {"sklearn", "scikit learn"},
    "pandas": {"pd"},
    "numpy": {"np"},
    "html": {"html5"},
    "css": {"css3", "sass", "scss", "tailwind", "bootstrap"},
    "linux": {"unix", "ubuntu", "debian", "redhat", "centos", "bash", "shell scripting"},
    "c++": {"cpp", "c plus plus"},
    "golang": {"go", "golang language"},
    "java": {"core java", "java 17", "java 11", "spring", "springboot", "spring boot"},
}


class BaselineMatcher:
    """
    Deterministic evaluation engine using token matching, alias expansion,
    and rule-based scoring.
    """

    def __init__(
        self,
        required_weight: float = 0.70,
        preferred_weight: float = 0.20,
        education_weight: float = 0.05,
        experience_weight: float = 0.05,
    ):
        self.required_weight = required_weight
        self.preferred_weight = preferred_weight
        self.education_weight = education_weight
        self.experience_weight = experience_weight

    def normalize_skill(self, skill: str) -> str:
        """Standardize a skill string to lower-case stripped alphanumeric representation."""
        clean = skill.lower().strip()
        clean = re.sub(r"[^\w\s\+\#\.\/]", "", clean)
        return clean

    def get_candidate_skill_tokens(self, candidate: CandidateProfile) -> Set[str]:
        """Collect all canonical and aliased skills detected for candidate."""
        tokens = set()
        
        # 1. From candidate.skills list
        for skill in candidate.skills:
            norm = self.normalize_skill(skill)
            tokens.add(norm)
            # Add canonical key if match found
            for canonical, aliases in SKILL_ALIASES.items():
                if norm == canonical or norm in aliases:
                    tokens.add(canonical)

        # 2. Also inspect raw resume text for known aliases
        raw_lower = (candidate.raw_text or "").lower()
        for canonical, aliases in SKILL_ALIASES.items():
            if re.search(rf"\b{re.escape(canonical)}\b", raw_lower):
                tokens.add(canonical)
            for alias in aliases:
                if re.search(rf"\b{re.escape(alias)}\b", raw_lower):
                    tokens.add(canonical)

        return tokens

    def match_skill_list(self, jd_skills: List[str], candidate_tokens: Set[str]) -> Tuple[List[str], List[str], float]:
        """Matches a list of job skills against candidate tokens, returning matched, missing, and match pct."""
        if not jd_skills:
            return [], [], 100.0

        matched = []
        missing = []

        for skill in jd_skills:
            norm_skill = self.normalize_skill(skill)
            
            # Check direct match or canonical alias match
            is_matched = False
            if norm_skill in candidate_tokens:
                is_matched = True
            else:
                for canonical, aliases in SKILL_ALIASES.items():
                    if norm_skill == canonical or norm_skill in aliases:
                        if canonical in candidate_tokens or any(a in candidate_tokens for a in aliases):
                            is_matched = True
                            break

            if is_matched:
                matched.append(skill)
            else:
                missing.append(skill)

        pct = (len(matched) / len(jd_skills)) * 100.0 if jd_skills else 100.0
        return matched, missing, round(pct, 2)

    def evaluate_experience(self, candidate: CandidateProfile, job: JobProfile) -> Tuple[bool, float]:
        """Checks if candidate has relevant experience."""
        total_exp_items = len(candidate.experience)
        if total_exp_items > 0:
            return True, 100.0
        return False, 40.0

    def evaluate_education(self, candidate: CandidateProfile, job: JobProfile) -> Tuple[bool, float]:
        """Checks candidate education credentials against job requirements."""
        if not job.education_requirements:
            return True, 100.0
        if candidate.education and len(candidate.education) > 0:
            return True, 100.0
        # If candidate has raw text mentioning degree
        raw = (candidate.raw_text or "").lower()
        if any(deg in raw for deg in ["bachelor", "master", "degree", "b.s.", "m.s.", "b.tech", "ph.d."]):
            return True, 90.0
        return False, 50.0

    def evaluate(self, candidate: CandidateProfile, job: JobProfile) -> BaselineEvaluation:
        """
        Executes complete deterministic baseline evaluation.
        """
        candidate_tokens = self.get_candidate_skill_tokens(candidate)

        # 1. Match Required Skills
        matched_req, missing_req, req_pct = self.match_skill_list(job.required_skills, candidate_tokens)

        # 2. Match Preferred Skills
        matched_pref, missing_pref, pref_pct = self.match_skill_list(job.preferred_skills, candidate_tokens)

        # 3. Experience & Education heuristics
        exp_matched, exp_score = self.evaluate_experience(candidate, job)
        edu_matched, edu_score = self.evaluate_education(candidate, job)

        # 4. Compute Weighted Composite Score (0-100)
        # If job has no preferred skills, redistribute preferred weight to required skills
        if not job.preferred_skills:
            adjusted_req_weight = self.required_weight + self.preferred_weight
            adjusted_pref_weight = 0.0
        else:
            adjusted_req_weight = self.required_weight
            adjusted_pref_weight = self.preferred_weight

        composite_score = (
            (req_pct * adjusted_req_weight) +
            (pref_pct * adjusted_pref_weight) +
            (exp_score * self.experience_weight) +
            (edu_score * self.education_weight)
        )
        baseline_score = round(max(0.0, min(100.0, composite_score)), 1)

        all_matched = list(dict.fromkeys(matched_req + matched_pref))
        all_missing = list(dict.fromkeys(missing_req + missing_pref))

        explanation = (
            f"Deterministic Baseline: Required Skills ({len(matched_req)}/{len(job.required_skills)} matched = {req_pct}%), "
            f"Preferred Skills ({len(matched_pref)}/{len(job.preferred_skills)} matched = {pref_pct}%), "
            f"Experience: {'Yes' if exp_matched else 'No'}, Education: {'Yes' if edu_matched else 'No'}. "
            f"Calculated rule score: {baseline_score}/100."
        )

        return BaselineEvaluation(
            baseline_score=baseline_score,
            required_skills_match_pct=req_pct,
            preferred_skills_match_pct=pref_pct,
            experience_years_matched=exp_matched,
            education_level_matched=edu_matched,
            matched_skills=all_matched,
            missing_skills=all_missing,
            explanation=explanation,
        )


baseline_matcher = BaselineMatcher()
