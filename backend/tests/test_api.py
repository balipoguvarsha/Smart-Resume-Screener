"""
Integration tests for FastAPI REST Endpoints.
"""
import os


def test_api_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "llm_provider_active" in data
    assert "weights" in data


def test_api_resume_extract_endpoint(client):
    pdf_path = os.path.join("samples", "candidate_1_alex_chen_senior_backend.pdf")
    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as f:
            response = client.post(
                "/api/resumes/extract",
                files={"file": ("resume.pdf", f, "application/pdf")},
            )
        assert response.status_code == 200
        data = response.json()
        assert data["is_valid"] is True
        assert data["character_count"] > 0
        assert "Alex Chen" in data["text"]


def test_api_resume_extract_invalid_file(client):
    response = client.post(
        "/api/resumes/extract",
        files={"file": ("notes.txt", b"plain text", "text/plain")},
    )
    assert response.status_code == 400
    assert "Only PDF files are supported" in response.json()["detail"]


def test_api_job_parse_endpoint(client):
    jd_payload = {
        "job_title": "Senior Python Backend Engineer",
        "raw_text": "Required: Python, FastAPI, PostgreSQL, Docker. Preferred: AWS, Redis.",
    }
    response = client.post("/api/jobs/parse", json=jd_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["job_title"] == "Senior Python Backend Engineer"
    assert len(data["required_skills"]) > 0


def test_api_screen_workflow_endpoint(client):
    pdf_path = os.path.join("samples", "candidate_1_alex_chen_senior_backend.pdf")
    assert os.path.exists(pdf_path)

    with open(pdf_path, "rb") as f:
        file_bytes = f.read()

    files = [
        ("files", ("alex_chen.pdf", file_bytes, "application/pdf")),
    ]
    data = {
        "job_title": "Python Developer",
        "job_text": "We need a Python developer with FastAPI and PostgreSQL experience. Docker is preferred.",
    }

    response = client.post("/api/screen", files=files, data=data)
    assert response.status_code == 200
    res_json = response.json()
    
    assert res_json["total_candidates"] == 1
    assert len(res_json["rankings"]) == 1
    candidate_res = res_json["rankings"][0]
    assert candidate_res["candidate_name"] is not None
    assert 0.0 <= candidate_res["final_score"] <= 100.0
    assert candidate_res["recommendation"] in ["SHORTLIST", "REVIEW", "REJECT"]
    assert candidate_res["rank"] == 1


def test_api_candidates_list(client):
    response = client.get("/api/candidates")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
