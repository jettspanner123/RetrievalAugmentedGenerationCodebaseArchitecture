"""
Dependency-free coverage for the new batch upload endpoint's request-level
validation path (no live Postgres/Ollama required - see this project's own
`uv run pytest` output and specs/002-knowledge-base-manager/tasks.md T025 for
why the success/duplicate/failure paths are NOT covered here: they need a
live Postgres + Ollama, which this test suite does not stand up).
"""

import httpx
import pytest

from main import App


@pytest.mark.asyncio
async def test_upload_documents_batch_stream_rejects_empty_file_list() -> None:
    """
    A batch upload request with no files attached must return the project's
    normal ``APIResponse`` failure envelope rather than an unhandled server
    error - the gap this session's repo audit found in the pre-existing
    ``AskQuestionStreamAsynchronous`` endpoint, which this new endpoint
    deliberately guards against (see
    Features/DocumentIngestion/DocumentIngestionController.py's
    ``UploadDocumentsBatchStreamAsynchronous``).
    """
    transport = httpx.ASGITransport(app=App)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/Api/V1/DocumentIngestion/UploadDocumentsBatchStream")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")

    body = response.json()
    assert body["Status"] is False
    assert body["Data"] is None
    assert "file" in body["Message"].lower()
