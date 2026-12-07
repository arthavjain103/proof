from dotenv import load_dotenv
load_dotenv()  

import pickle
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langsmith import traceable

from pro.semantic import SemanticSearch
from pro.hybrid import CombinedSearch
from llm.chat import generate_answer  # generate_answer(question, context) -> str


logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)


hybrid_search: CombinedSearch | None = None


def get_text(doc) -> str:
    """doc str ho ya dict, usme se text nikal do."""
    if isinstance(doc, str):
        return doc
    if isinstance(doc, dict):
        for key in ("text", "content", "page_content", "chunk", "document"):
            if key in doc:
                return str(doc[key])
        return str(doc)
    return str(doc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load heavy models once at startup; release on shutdown."""
    global hybrid_search

    logger.info("Loading BM25 model from data/bm25.pkl …")
    with open("data/bm25.pkl", "rb") as f:
        keyword_search = pickle.load(f)
    logger.info("BM25 loaded.")

    logger.info("Connecting to Pinecone (SemanticSearch) …")
    semantic_search = SemanticSearch()
    logger.info("Pinecone connected.")

    logger.info("Building CombinedSearch (Hybrid RAG) pipeline …")
    hybrid_search = CombinedSearch(
        keyword_search=keyword_search,
        vector_search=semantic_search,
    )
    logger.info("Pipeline ready — server is live.")

    yield  # application runs here

    logger.info("Shutting down — cleaning up resources.")
    hybrid_search = None


app = FastAPI(
    title="CarePal Hybrid RAG Chatbot",
    description="POST /search  →  hybrid BM25 + Pinecone retrieval + Groq answer",
    version="1.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SearchRequest(BaseModel):
    """Request body: { "query": "..." }"""
    query: str = ""

    def get_query(self) -> str:
        return self.query.strip()


class SearchResponse(BaseModel):
    answer: str
    chunks: list[dict] = []     # [{"text": "...", "score": 0.85}, ...]
    sources: list[str] = []


class HealthResponse(BaseModel):
    status: str
    
@traceable(name="hybrid_retrieval", run_type="retriever")
def retrieve(query: str, top_n: int = 5):
    # returns: list of (score, doc)
    return hybrid_search.search(query=query, top_n=top_n)


@traceable(name="CarePal RAG Pipeline", run_type="chain")
def run_pipeline(query: str, top_n: int = 5):
    results = retrieve(query, top_n)

    context = "\n\n---\n\n".join(get_text(doc) for score, doc in results)
    if not context.strip():
        return None, results

    answer = generate_answer(question=query, context=context)
    return answer, results

@app.get("/", include_in_schema=False)
async def root():
    return {"message": "CarePal RAG API is running. See /docs"}


@app.get("/health", response_model=HealthResponse, tags=["Utility"])
async def health_check():
    """Simple liveness probe."""
    return HealthResponse(status="ok")


@app.post("/search", response_model=SearchResponse, tags=["RAG"])
def search(request: SearchRequest):
    try:
        query = request.get_query()
        if not query:
            return SearchResponse(answer="Please provide a valid question.")

        logger.info("Received query: %s", query)

        if hybrid_search is None:
            return SearchResponse(answer="Search service is not ready.")

        answer, results = run_pipeline(query, top_n=5)

        if answer is None:
            logger.warning("No context retrieved for query: %s", query)
            return SearchResponse(answer="I couldn't find this information.")

        # Chunks for the UI (sidebar "Retrieved Chunks")
        chunks = [
            {"text": get_text(doc), "score": float(score)}
            for score, doc in results
        ]

        logger.info("Answer generated successfully.")
        return SearchResponse(answer=answer, chunks=chunks)

    except Exception as exc:
        logger.error("Error processing query '%s': %s", request.query, exc, exc_info=True)
        return SearchResponse(answer="Sorry, I couldn't retrieve the information right now.")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("fastapi_app:app", host="0.0.0.0", port=8000, reload=True)