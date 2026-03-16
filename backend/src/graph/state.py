import operator
from typing import Annotated, Dict, List, Optional, Any, TypedDict

# Define the schema for single compliance result

class ComplianceIssue(TypedDict):
    category: str
    description: str # specific details of violation
    severity: str # Critical | Warning
    timestamp: Optional[str] # timestamp of when the issue was detected

# Define global graph state
class VideoAuditState(TypedDict):
    ''' Defines the data schema for langgraph execution content
        Main Container: holds all the info about the audit right from the initial url to final report    
    '''

    # Input Parameters
    video_url: str 
    video_id: str
    
    # Ingestion and Extraction Data
    local_file_path: Optional[str] # path to the downloaded video file
    video_metadata: Dict[str, Any] # {duraition: 10, "resolution: 2080p"}
    transcript: Optional[str] # full video transcript text
    ocr_text: List[str] # list of OCR extracted text snippets from video frames

    # Compliance Analysis Results

    compliance_results: Annotated[List[ComplianceIssue], operator.add] # List of compliance issues detected in the video

    # Final Deliverables
    final_status: str # Pass or Fail
    final_report: str # Markdown report

    # System Observability
    errors: Annotated[List[str], operator.add]


