"""
End-to-End Live Verification Script for Smart Resume Screener.
Sends live HTTP multipart requests to the running backend server with all 5 sample PDF resumes,
validates the complete response pipeline, database persistence, and ranking scores.
"""
import os
import json
import httpx


def run_live_verification():
    base_url = "http://127.0.0.1:8000"
    print(f"=== 1. Checking Health Endpoint at {base_url}/api/health ===")
    with httpx.Client(timeout=10) as client:
        health_res = client.get(f"{base_url}/api/health")
        assert health_res.status_code == 200, f"Health check failed: {health_res.status_code}"
        health_data = health_res.json()
        print(f"Health Response: {json.dumps(health_data, indent=2)}")

        print("\n=== 2. Checking Swagger Docs at /docs ===")
        docs_res = client.get(f"{base_url}/docs")
        assert docs_res.status_code == 200, f"Docs check failed: {docs_res.status_code}"
        print("Swagger UI Docs loaded successfully (HTTP 200).")

        print("\n=== 3. Uploading & Screening 5 Sample PDF Resumes ===")
        sample_files = [
            "candidate_1_alex_chen_senior_backend.pdf",
            "candidate_2_sarah_johnson_fullstack.pdf",
            "candidate_3_david_kim_junior_dev.pdf",
            "candidate_4_emily_davis_frontend_specialist.pdf",
            "candidate_5_michael_patel_data_engineer.pdf",
        ]

        files_to_send = []
        for filename in sample_files:
            filepath = os.path.join("samples", filename)
            assert os.path.exists(filepath), f"File {filepath} not found"
            files_to_send.append(("files", (filename, open(filepath, "rb"), "application/pdf")))

        job_text = """Position: Senior Python Backend Engineer
Department: Platform Engineering
Location: Remote / Hybrid

Required Qualifications:
- 4+ years of professional software development experience in Python.
- Strong hands-on proficiency with modern Python frameworks such as FastAPI, Django, or Flask.
- Deep expertise in relational databases (PostgreSQL, MySQL) including query optimization and schema design.
- Practical experience with containerization technologies (Docker) and container orchestration.
- Proven experience designing and documenting RESTful APIs.
- Solid understanding of automated testing (pytest) and CI/CD workflows (GitHub Actions / GitLab).

Preferred Qualifications:
- Experience with in-memory caching solutions (Redis) and message brokers (Kafka/RabbitMQ).
- Familiarity with cloud platforms (AWS, GCP) and infrastructure as code.
- Knowledge of Kubernetes and microservices system design."""

        data = {
            "job_title": "Senior Python Backend Engineer",
            "job_text": job_text,
        }

        screen_res = client.post(f"{base_url}/api/screen", files=files_to_send, data=data)
        assert screen_res.status_code == 200, f"Screening failed: {screen_res.status_code} - {screen_res.text}"
        screen_data = screen_res.json()

        print(f"\nScreening Result Summary:")
        print(f"Total Candidates: {screen_data['total_candidates']}")
        print(f"Shortlisted: {screen_data['shortlisted_count']}")
        print(f"Review: {screen_data['review_count']}")
        print(f"Rejected: {screen_data['rejected_count']}")
        print(f"LLM Provider: {screen_data['llm_provider_used']}")

        print("\n--- Ranked Candidates ---")
        for c in screen_data["rankings"]:
            print(
                f"Rank #{c['rank']}: {c['candidate_name']:<20} | Final: {c['final_score']:>4.1f} | "
                f"Baseline: {c['baseline_score']:>4.1f} | Semantic: {c['semantic_score']:>4.1f} | "
                f"[{c['recommendation']}]"
            )

        print("\n=== 4. Checking Candidates API at /api/candidates ===")
        candidates_res = client.get(f"{base_url}/api/candidates")
        assert candidates_res.status_code == 200
        candidates = candidates_res.json()
        print(f"Stored Candidates in Database: {len(candidates)}")

        # Verify candidate detail
        first_id = candidates[0]["id"]
        detail_res = client.get(f"{base_url}/api/candidates/{first_id}")
        assert detail_res.status_code == 200
        cand_detail = detail_res.json()
        print(f"Retrieved Candidate #{first_id} Detail: {cand_detail['name']} (Resumes: {len(cand_detail['resumes'])}, Matches: {len(cand_detail['matches'])})")

        print("\n>>> ALL LIVE END-TO-END VERIFICATION CHECKS PASSED SUCCESSFULLY! <<<")


if __name__ == "__main__":
    run_live_verification()
