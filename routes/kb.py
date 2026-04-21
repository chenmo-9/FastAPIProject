# 验证环境快照：
# Python 3.12.x
# fastapi 0.115.x+

from fastapi import APIRouter, HTTPException, UploadFile, File

import services.vector_store_service as vs

from fastapi import APIRouter, HTTPException, UploadFile, File

from exceptions.custom_exceptions import BusinessException
import logging
logger = logging.getLogger(__name__)
from core.response import success_response

router = APIRouter(
    prefix="/api/kb",
    tags=["knowledge_base"]
)


@router.post("/rebuild")
async def rebuild_kb():
    try:
        print("[rebuild_kb] 开始重建知识库")

        vs.rebuild_vector_store()

        print("[rebuild_kb] 重建完成")

        return success_response(
            data={
                "collection_name": "rag_demo",
                "doc_count": vs.collection.count()
            },
            message="知识库重建成功"
        )

    except Exception as e:
        print(f"[rebuild_kb] 发生错误: {e}")
        raise HTTPException(status_code=500, detail=f"知识库重建失败：{str(e)}")


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        logger.info(f"收到文件: {file.filename}")


        if not file.filename.endswith(".txt"):
            raise BusinessException("目前只支持上传 .txt 文件", code=400)

        content = await file.read()

        with open("knowledge.txt", "wb") as f:
            f.write(content)

        logger.info("文件保存成功，开始重建知识库")

        vs.rebuild_vector_store()

        logger.info("知识库重建完成")

        return success_response(
            data={
                "filename": file.filename,
                "doc_count": vs.collection.count()
            },
            message="文件上传成功，知识库已自动重建"
        )

    except BusinessException:
        raise
    except Exception as e:
        logger.error(f"文件上传失败: {e}")
        raise e