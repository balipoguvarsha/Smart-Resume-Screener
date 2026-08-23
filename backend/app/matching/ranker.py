"""
Candidate Ranking Engine.
Sorts evaluated candidates deterministically by final score, breaks ties systematically,
and assigns 1-indexed ranks.
"""
from typing import List
from backend.app.schemas.matching import FinalMatchResult


class CandidateRanker:
    """Ranks multiple evaluated candidates with consistent tie-breaking rules."""

    @staticmethod
    def rank_candidates(results: List[FinalMatchResult]) -> List[FinalMatchResult]:
        """
        Sorts candidates by:
        1. final_score (descending)
        2. semantic_score (descending)
        3. baseline_score (descending)
        4. candidate_name (alphabetical ascending)
        """
        if not results:
            return []

        # Sort with deterministic tuple key
        sorted_results = sorted(
            results,
            key=lambda r: (
                -r.final_score,
                -r.semantic_score,
                -r.baseline_score,
                r.candidate_name.lower(),
            ),
        )

        # Assign ranks
        for idx, result in enumerate(sorted_results, start=1):
            result.rank = idx

        return sorted_results


candidate_ranker = CandidateRanker()
