import uuid
import json
import logging
from dotenv import load_dotenv

from backend.src.graph.workflow import app
from backend.scripts.index_documents import index_docs

load_dotenv(override=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("brand-guardian-runner")


def run_cli_simulation():
    session_id = str(uuid.uuid4())
    logger.info(f"Starting the Session: {session_id}")

    initial_inputs = {
        "video_url": "https://www.youtube.com/watch?v=F77RBUBlZ80",
        "video_id": f"vid_{session_id[:8]}",
        "compliance_results": [],
        "errors": []
    }

    print("\n-------Initializing Workflow-------")
    print(f"Input Payload : {json.dumps(initial_inputs, indent=2)}")

    try:
        final_state = app.invoke(initial_inputs)

        print("\n-------Workflow Execution is Complete-------")
        print("\nCompliance Audit Report:")
        print(f"\nVideo ID : {final_state.get('video_id')}")
        print(f"Status : {final_state.get('final_status')}")

        print("\nViolations Detected")
        results = final_state.get("compliance_results", [])
        if results:
            for issue in results:
                print(
                    f"- [{issue.get('severity')}] "
                    f"[{issue.get('category')}] : {issue.get('description')}"
                )
        else:
            print("No Violations Detected")

        print("\nFinal Summary:")
        print(f"\n{final_state.get('final_report')}")

    except Exception as e:
        logger.error(f"Workflow Execution Failed: {str(e)}")
        raise


if __name__ == "__main__":
    print("\n-------Running Knowledge Base Indexing-------")
    index_docs()

    print("\n-------Running Compliance Audit-------")
    run_cli_simulation()