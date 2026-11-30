from app.core.settings import load_settings
from app.db.connection import Database
from app.db.repository import Repository
from app.rag.embeddings import E5
from app.rag.retriever import Retriever
from app.rag.reranker import Reranker
from app.rag.pipeline import RagPipeline
from app.core.models import make_model
from app.services.rag_service import RagService
from app.core.preflight import preflight
from app.agent import AgentService

class Runtime:
    def __init__(self, settings=None, repo=None, embedder=None,
                 reranker=None, model_factory=None):
        self.settings = settings or load_settings()
        self.db = None if repo is not None else Database(self.settings)
        self.repo = repo if repo is not None else Repository(self.db)
        self.embedder = embedder if embedder is not None else E5(self.settings)
        self.reranker = reranker if reranker is not None else Reranker(self.settings)
        self.model_factory = model_factory or (lambda: make_model(self.settings))
        # 기존 RAG 기능을 조립하고 신규 Service에 전달한다.
        self.pipeline = RagPipeline(
            self.settings, Retriever(self.repo, self.embedder),
            self.reranker, self.model_factory,
        )
        # Settings와 조립된 RagPipeline을 주입해 요청 단위 RAG 서비스를 생성
        self.rag_service = RagService(self.settings, self.pipeline)
        # Agent는 동일한 RagService와 Repository를 공유한다. 요청 처리 때 Agent를 구성한다.
        self.agent = AgentService(self.settings, self.repo, self.rag_service, self.model_factory)

    def health(self):
        # Settings와 Repository를 전달해 DB·CUDA·LLM 설정 준비 상태를 점검
        return preflight(self.settings, self.repo)

    def close(self):
        if self.db:
            self.db.close()

"""
[코드 요약]
- 애플리케이션 전역에서 1회 생성되어 재사용되는 Runtime 의존성 조립 컨테이너입니다.
- Settings, Database, Repository, E5, Reranker, RagPipeline, RagService, AgentService를 연결합니다.
- health()로 DB·CUDA·LLM 설정 상태를 점검하고, 종료 시 close()로 DB 연결을 정리합니다.
"""
