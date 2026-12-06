"""
용도: Qdrant에 PDF를 인덱싱(캐싱)하고, dense + BM25 검색 결과를 RRF로 합쳐 검색한다.
의존성: langchain-core>=1.0, langchain-openai>=1.0, langchain-qdrant>=1.0,
        langchain-text-splitters>=1.0, qdrant-client>=1.10, fastembed>=0.6, pypdf>=4.0
    - 환경변수 OPENAI_API_KEY가 필요하다 (임베딩).
    - BM25 sparse 모델(Qdrant/bm25)은 처음 실행할 때 fastembed가 내려받는다.
사용 예:
    store = get_vector_store()
    index_documents(store, load_pdf("manual.pdf"))   # 이미 넣은 청크는 건너뛴다
    docs = search_rrf(store, "환불 규정이 어떻게 돼?")   # 결과가 없으면 []
출처: https://qdrant.tech/documentation/concepts/hybrid-queries/
"""
import hashlib
import re
import uuid
from pathlib import Path

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import FastEmbedSparse, QdrantVectorStore, RetrievalMode
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader
from qdrant_client import QdrantClient, models

QDRANT_PATH = "./qdrant_data"  # 로컬 파일 모드. 서버를 쓰면 QdrantClient(url=...)로 바꾼다.
COLLECTION_NAME = "documents"
EMBEDDING_MODEL = "text-embedding-3-small"
SPARSE_MODEL = "Qdrant/bm25"
DENSE_VECTOR_NAME = "dense"
SPARSE_VECTOR_NAME = "sparse"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100

CANDIDATES_PER_RETRIEVER = 20  # dense, sparse 각각에서 가져올 후보 수
TOP_K = 5  # RRF로 합친 뒤 최종 반환 수
RRF_K = 60  # RRF 상수. 클수록 순위 차이의 영향이 줄어든다.
DENSE_SCORE_THRESHOLD = 0.3  # 코사인 유사도 하한. 이보다 낮은 dense 결과는 버린다.

# 페이지 첫머리에서 챕터 제목을 찾는 패턴. 문서 형식에 맞게 고친다.
CHAPTER_PATTERN = re.compile(
    r"^\s*((?:제\s*\d+\s*장|chapter\s+\d+)\b.*)$", re.IGNORECASE | re.MULTILINE
)


def get_vector_store(
    path: str = QDRANT_PATH, collection_name: str = COLLECTION_NAME
) -> QdrantVectorStore:
    """dense + sparse 벡터를 함께 저장하는 Qdrant 벡터 스토어를 연다.

    컬렉션이 없으면 만든다. 로컬 파일 모드라 다시 실행해도 인덱스가 남아 있다.

    Args:
        path: Qdrant 로컬 저장 경로.
        collection_name: 컬렉션 이름.

    Returns:
        하이브리드 모드의 QdrantVectorStore.
    """
    client = QdrantClient(path=path)
    embedding = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    sparse_embedding = FastEmbedSparse(model_name=SPARSE_MODEL)

    if not client.collection_exists(collection_name):
        dim = len(embedding.embed_query("dimension probe"))
        client.create_collection(
            collection_name,
            vectors_config={
                DENSE_VECTOR_NAME: models.VectorParams(
                    size=dim, distance=models.Distance.COSINE
                )
            },
            # BM25의 IDF는 Qdrant가 계산한다.
            sparse_vectors_config={
                SPARSE_VECTOR_NAME: models.SparseVectorParams(
                    modifier=models.Modifier.IDF
                )
            },
        )

    return QdrantVectorStore(
        client=client,
        collection_name=collection_name,
        embedding=embedding,
        sparse_embedding=sparse_embedding,
        retrieval_mode=RetrievalMode.HYBRID,
        vector_name=DENSE_VECTOR_NAME,
        sparse_vector_name=SPARSE_VECTOR_NAME,
    )


def load_pdf(path: str | Path) -> list[Document]:
    """PDF를 페이지별 Document로 읽는다. 메타데이터는 source, page, chapter.

    챕터는 CHAPTER_PATTERN에 맞는 줄을 찾아 다음 챕터가 나올 때까지 이어 붙인다.

    Args:
        path: PDF 파일 경로.

    Returns:
        페이지마다 하나씩 만든 Document 목록 (빈 페이지는 제외).
    """
    path = Path(path)
    docs = []
    chapter = ""
    for page_no, page in enumerate(PdfReader(path).pages, start=1):
        text = page.extract_text() or ""
        if match := CHAPTER_PATTERN.search(text):
            chapter = match.group(1).strip()
        if text.strip():
            docs.append(
                Document(
                    page_content=text,
                    metadata={"source": path.name, "page": page_no, "chapter": chapter},
                )
            )
    return docs


def _chunk_id(doc: Document) -> str:
    """출처, 페이지, 내용으로 고정 ID를 만든다. 같은 청크는 항상 같은 ID가 된다."""
    content_hash = hashlib.sha256(doc.page_content.encode("utf-8")).hexdigest()
    key = f"{doc.metadata['source']}|{doc.metadata['page']}|{content_hash}"
    return str(uuid.uuid5(uuid.NAMESPACE_URL, key))


def index_documents(store: QdrantVectorStore, docs: list[Document]) -> int:
    """문서를 청크로 나눠 인덱싱한다. 이미 들어 있는 청크는 다시 임베딩하지 않는다.

    Args:
        store: get_vector_store()로 연 벡터 스토어.
        docs: source, page, chapter 메타데이터가 있는 Document 목록.

    Returns:
        새로 추가한 청크 수.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    chunks = splitter.split_documents(docs)
    ids = [_chunk_id(c) for c in chunks]

    # 같은 내용의 청크가 한 번에 두 번 들어오는 경우를 막는다.
    unique = dict(zip(ids, chunks))
    existing = {
        str(p.id)
        for p in store.client.retrieve(
            store.collection_name, ids=list(unique), with_payload=False
        )
    }
    new = {i: c for i, c in unique.items() if i not in existing}
    if new:
        store.add_documents(list(new.values()), ids=list(new.keys()))
    return len(new)


def _to_document(point: models.ScoredPoint) -> Document:
    payload = point.payload or {}
    return Document(
        page_content=payload.get("page_content", ""),
        metadata=payload.get("metadata", {}),
    )


def search_rrf(store: QdrantVectorStore, query: str, top_k: int = TOP_K) -> list[Document]:
    """dense(의미)와 BM25(키워드) 검색 결과를 RRF로 합쳐 상위 문서를 반환한다.

    RRF 점수 = Σ 1 / (RRF_K + 순위). 두 검색에서 모두 상위인 문서가 위로 온다.
    dense 결과가 DENSE_SCORE_THRESHOLD를 하나도 넘지 못하면 관련 문서가 없다고 보고
    빈 리스트를 반환한다 (호출하는 쪽에서 사용자에게 되물으면 된다).

    Args:
        store: get_vector_store()로 연 벡터 스토어.
        query: 검색어.
        top_k: 반환할 문서 수.

    Returns:
        RRF 점수 순으로 정렬한 Document 목록. 메타데이터에 rrf_score가 추가된다.
    """
    dense = store.client.query_points(
        store.collection_name,
        query=store.embeddings.embed_query(query),
        using=DENSE_VECTOR_NAME,
        limit=CANDIDATES_PER_RETRIEVER,
        score_threshold=DENSE_SCORE_THRESHOLD,
        with_payload=True,
    ).points
    if not dense:
        return []

    sparse_vec = store.sparse_embeddings.embed_query(query)
    sparse = store.client.query_points(
        store.collection_name,
        query=models.SparseVector(indices=sparse_vec.indices, values=sparse_vec.values),
        using=SPARSE_VECTOR_NAME,
        limit=CANDIDATES_PER_RETRIEVER,
        with_payload=True,
    ).points

    scores: dict[str, float] = {}
    points: dict[str, models.ScoredPoint] = {}
    for results in (dense, sparse):
        for rank, point in enumerate(results, start=1):
            pid = str(point.id)
            scores[pid] = scores.get(pid, 0.0) + 1.0 / (RRF_K + rank)
            points[pid] = point

    ranked = sorted(scores, key=scores.get, reverse=True)[:top_k]
    docs = []
    for pid in ranked:
        doc = _to_document(points[pid])
        doc.metadata["rrf_score"] = round(scores[pid], 4)
        docs.append(doc)
    return docs


if __name__ == "__main__":
    vector_store = get_vector_store()
    added = index_documents(vector_store, load_pdf("/path/to/document.pdf"))
    print(f"새로 인덱싱한 청크: {added}개")
    for d in search_rrf(vector_store, "검색할 질문"):
        print(d.metadata, d.page_content[:80].replace("\n", " "))
