import uuid
import logging
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

load_dotenv(override=False)

from backend.src.api.telemetry import setup_telemetry
setup_telemetry()

from backend.src.graph.workflow import app as compliance_graph

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api-server")

app = FastAPI(
    title="Video-Compliance",
    description="API for auditing video content against brand compliance rules",
    version="1.0.0",
)

allowed_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://localhost:5500",
    "https://videocompliancefrontend.z13.web.core.windows.net",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AuditRequest(BaseModel):
    video_url: str = Field(..., min_length=1, description="YouTube video URL")


class ComplianceIssue(BaseModel):
    category: str
    severity: str
    description: str


class ProcessingSummary(BaseModel):
    transcript_length: int
    transcript_segments: int
    ocr_segments: int
    documents_retrieved: int


class TimelineItem(BaseModel):
    timestamp: str
    label: str
    severity: str
    excerpt: str


class AuditResponse(BaseModel):
    session_id: str
    video_id: str
    status: str
    final_report: str
    compliance_results: List[ComplianceIssue]
    transcript_preview: Optional[str] = None
    ocr_text: List[str] = []
    retrieved_sources: List[str] = []
    processing_summary: ProcessingSummary
    violation_timeline: List[TimelineItem] = []


@app.on_event("startup")
async def startup_event():
    logger.info("Video Compliance API started successfully.")


def build_violation_timeline(
    compliance_results: List[dict],
    transcript: str,
) -> List[TimelineItem]:
    """
    Lightweight timeline builder.
    For now, it creates mock timestamps based on detected issues.
    Later, this can be upgraded to use actual Video Indexer segment timestamps.
    """
    timeline = []

    if not compliance_results:
        return timeline

    lines = transcript.split(". ")
    for idx, issue in enumerate(compliance_results):
        excerpt = lines[idx] if idx < len(lines) else transcript[:120]
        minutes = idx // 2
        seconds = (idx * 18) % 60
        timestamp = f"{minutes:02d}:{seconds:02d}"

        timeline.append(
            TimelineItem(
                timestamp=timestamp,
                label=issue.get("category", "Potential Issue"),
                severity=issue.get("severity", "Medium"),
                excerpt=excerpt[:180] + ("..." if len(excerpt) > 180 else ""),
            )
        )

    return timeline


@app.post("/audit", response_model=AuditResponse)
async def audit_video(request: AuditRequest):
    video_url = request.video_url.strip()

    if not video_url:
        raise HTTPException(status_code=400, detail="video_url is required.")

    if "youtube.com" not in video_url and "youtu.be" not in video_url:
        raise HTTPException(
            status_code=400,
            detail="Invalid YouTube URL. Please provide a valid YouTube video link.",
        )

    session_id = str(uuid.uuid4())
    video_id_short = f"vid_{session_id[:8]}"

    logger.info(f"Received audit request: {video_url} (Session: {session_id})")

    initial_inputs = {
        "video_url": video_url,
        "video_id": video_id_short,
        "compliance_results": [],
        "errors": [],
    }

    try:
        final_state = compliance_graph.invoke(initial_inputs)

        errors = final_state.get("errors", [])
        transcript = final_state.get("transcript", "") or ""
        ocr_text = final_state.get("ocr_text", []) or []
        compliance_results = final_state.get("compliance_results", []) or []

        if errors:
            raise HTTPException(
                status_code=500,
                detail=f"Audit workflow failed: {' | '.join(map(str, errors))}",
            )

        if not transcript:
            raise HTTPException(
                status_code=500,
                detail="Audit workflow failed: transcript could not be generated.",
            )

        retrieved_docs = final_state.get("retrieved_docs", []) or final_state.get("retrieved_documents", []) or []
        retrieved_sources = []

        for doc in retrieved_docs:
            source = None
            if isinstance(doc, dict):
                source = (
                    doc.get("source")
                    or doc.get("metadata", {}).get("source")
                    or doc.get("file_name")
                )
            else:
                metadata = getattr(doc, "metadata", {}) or {}
                source = metadata.get("source")

            if source and source not in retrieved_sources:
                retrieved_sources.append(source)

        transcript_preview = transcript[:800] + "..." if len(transcript) > 800 else transcript

        processing_summary = ProcessingSummary(
            transcript_length=len(transcript),
            transcript_segments=final_state.get("transcript_segments_count", 0),
            ocr_segments=final_state.get("ocr_segments_count", len(ocr_text)),
            documents_retrieved=len(retrieved_sources) if retrieved_sources else final_state.get("documents_retrieved_count", 0),
        )

        violation_timeline = build_violation_timeline(compliance_results, transcript)

        return AuditResponse(
            session_id=session_id,
            video_id=final_state.get("video_id", video_id_short),
            status=final_state.get("final_status", "UNKNOWN"),
            final_report=final_state.get("final_report", "No Report Generated"),
            compliance_results=compliance_results,
            transcript_preview=transcript_preview,
            ocr_text=ocr_text,
            retrieved_sources=retrieved_sources,
            processing_summary=processing_summary,
            violation_timeline=violation_timeline,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Audit failed during workflow execution.")
        raise HTTPException(
            status_code=500,
            detail=f"Workflow execution failed: {str(e)}",
        )


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Video Compliance AI",
    }