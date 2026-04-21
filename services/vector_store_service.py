# 验证环境快照：
# Python 3.12.x
# chromadb 最新版

from typing import List

from config import (
    KNOWLEDGE_FILE,
    CHROMA_DIR,
    CHROMA_COLLECTION_NAME,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    TOP_K,
)

import chromadb
import logging

logger = logging.getLogger(__name__)

chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
collection = chroma_client.get_or_create_collection(name=CHROMA_COLLECTION_NAME)

def load_knowledge_text(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def split_text(text: str, chunk_size: int = 100, overlap: int = 20) -> List[str]:
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk and len(chunk) >= 10:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks

def build_vector_store():
    global collection

    logger.info("开始构建向量库")

    text = load_knowledge_text(str(KNOWLEDGE_FILE))
    chunks = split_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)

    logger.info(f"chunk 数量: {len(chunks)}")

    ids = [f"doc_{i}" for i in range(len(chunks))]
    metadatas = [{"source": "knowledge.txt", "chunk_index": i} for i in range(len(chunks))]

    collection.add(
        ids=ids,
        documents=chunks,
        metadatas=metadatas
    )

    logger.info("向量库构建完成")


def init_vector_store():
    existing = collection.count()
    if existing > 0:
        return

    build_vector_store()

def rebuild_vector_store():
    global collection

    logger.info("开始重建知识库")

    chroma_client.delete_collection(name=CHROMA_COLLECTION_NAME)
    collection = chroma_client.get_or_create_collection(name=CHROMA_COLLECTION_NAME)
    build_vector_store()

    logger.info("知识库重建完成")

def retrieve_context(query: str, top_k: int = TOP_K):
    logger.info(f"query={query}, top_k={top_k}")

    results = collection.query(
        query_texts=[query],
        n_results=top_k
    )

    docs = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    retrieved_docs = []
    for doc, metadata, distance in zip(docs, metadatas, distances):
        retrieved_docs.append({
            "content": doc,
            "metadata": metadata,
            "distance": distance
        })

    logger.info(f"实际返回文档数: {len(retrieved_docs)}")

    return retrieved_docs