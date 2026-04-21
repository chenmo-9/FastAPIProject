# 验证环境快照：
# Python 3.12.x
# pytest 最新版
# fastapi 0.115.x+

import sys
from pathlib import Path

from fastapi.testclient import TestClient

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from main import app

client = TestClient(app)


def test_rebuild_kb():
    response = client.post("/api/kb/rebuild")

    assert response.status_code == 200

    data = response.json()

    assert "message" in data
    assert "doc_count" in data


def test_upload_wrong_file_type():
    files = {
        "file": ("test.pdf", b"fake pdf content", "application/pdf")
    }

    response = client.post("/api/kb/upload", files=files)

    assert response.status_code == 400

    data = response.json()

    assert data["error_type"] == "business_error"
    assert data["message"] == "目前只支持上传 .txt 文件"