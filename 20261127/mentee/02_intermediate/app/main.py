"""Intermediate: FastAPI 엔트리포인트 (API-00 /health, API-01 /agent/ask, API-02 /rag/debug)."""
from contextlib import asynccontextmanager
from threading import Lock
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.api.agent import router
from app.api.rag import router as rag_router
from app.services.errors import ServiceError


def create_app(runtime_factory=None):
    """Lazy DI 기반 FastAPI 앱을 생성한다."""
    if runtime_factory is None:
        def runtime_factory():
            from app.core.runtime import Runtime
            return Runtime()
    holder = {}
    lock = Lock()

    def get_runtime():
        with lock:
            if 'runtime' not in holder:
                holder['runtime'] = runtime_factory()
            return holder['runtime']

    @asynccontextmanager
    async def lifespan(app):
        yield
        if 'runtime' in holder:
            holder.pop('runtime').close()

    app = FastAPI(title='Day30 Technical Report Agent (Intermediate)', version='1.0', lifespan=lifespan)
    app.state.get_runtime = get_runtime

    @app.exception_handler(ServiceError)
    async def known(request, exc):
        return JSONResponse(status_code=exc.http_status, content=exc.envelope())

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return JSONResponse(status_code=422, content=ServiceError('VALIDATION_ERROR').envelope())

    @app.exception_handler(NotImplementedError)
    async def todo(request, exc):
        return JSONResponse(status_code=500, content=ServiceError('NOT_IMPLEMENTED').envelope())

    @app.exception_handler(Exception)
    async def unknown(request, exc):
        return JSONResponse(status_code=500, content=ServiceError('TOOL_CONTRACT_ERROR', 'internal_error').envelope())

    @app.get('/health')
    def health():
        return get_runtime().health()

    app.include_router(router)
    app.include_router(rag_router)
    return app


app = create_app()

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=8000, access_log=False)


"""
[코드 요약]
- create_app은 Lazy DI로 Runtime을 지연 초기화하고 /health, /api/v1/agent/ask, /api/v1/rag/debug 라우터를 등록한다.
- ServiceError, RequestValidationError(422), 일반 예외를 표준 오류 envelope로 일관되게 변환한다.
"""
