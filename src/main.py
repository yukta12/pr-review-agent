from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import hmac
import json
import logging

from src.agents.pr_reviewer import PRReviewerAgent
from .utils.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="MR Reviewer Agent",
    description="AI-powered GitLab Merge Request reviewer using LangChain and Gemini",
    version="1.0.0"
)

# Initialize the GitLab + Gemini PR reviewer agent
pr_agent = PRReviewerAgent()

def verify_webhook_signature(signature: str) -> bool:

    if not signature:
        return False
    return hmac.compare_digest(signature, settings.gitlab_webhook_secret)

async def process_review(project_id: str, mr_iid: int, commit_sha: str = None):
    try:
        logger.info(f"Processing MR review for project {project_id}#{mr_iid}")

        result = pr_agent.review_pr(project_id, mr_iid, commit_sha)

        if result["success"]:
            logger.info(f"MR review completed successfully for project {project_id}#{mr_iid}")
        else:
            logger.error(f"MR review failed for project {project_id}#{mr_iid}: {result['message']}")

    except Exception as e:
        logger.error(f"Error in background MR review: {e}")


@app.post("/webhook/gitlab")
async def gitlab_webhook(request: Request, background_tasks: BackgroundTasks):

    try:
        payload = await request.body()
        signature = request.headers.get("X-Gitlab-Token")
        logger.info(f"Yukta printing {signature}")

        if not verify_webhook_signature(signature):
            raise HTTPException(status_code=403, detail="Invalid signature")

        data = json.loads(payload)
        logger.info(f"Received GitLab webhook: {data.get('object_kind')}")


        if data.get("object_kind") == "merge_request":
            action = data["object_attributes"].get("action")


            if action in ["open", "update", "opened", "reopened", "synchronized"]:
                mr_data = data["object_attributes"]
                project_id = data["project"]["id"]
                mr_iid = mr_data["iid"]
                commit_sha = mr_data["last_commit"]["id"]

                background_tasks.add_task(
                    process_review,
                    str(project_id),
                    mr_iid,
                    commit_sha
                )

                return JSONResponse({
                    "status": "success",
                    "message": f"MR review queued for project {project_id} MR #{mr_iid}"
                })

        return JSONResponse({"status": "ignored", "message": "Event not handled"})

    except Exception as e:
        logger.error(f"GitLab webhook error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/review/{project_id}/{mr_iid}")
async def manual_review(project_id: str, mr_iid: int, background_tasks: BackgroundTasks):

    try:
        pr_details = pr_agent.gitlab_tools.get_mr_details(project_id, mr_iid)
        commit_sha = pr_details.get("sha", None)

        background_tasks.add_task(process_review, project_id, mr_iid, commit_sha)

        return JSONResponse({
            "status": "success",
            "message": f"Manual review queued for project {project_id} MR #{mr_iid}"
        })

    except Exception as e:
        logger.error(f"Manual review error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/analyze/{project_id}/{mr_iid}")
async def analyze_pr(project_id: str, mr_iid: int):

    try:
        result = pr_agent.analyze_pr_summary(project_id, mr_iid)
        return JSONResponse(result)

    except Exception as e:
        logger.error(f"MR analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )