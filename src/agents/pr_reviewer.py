from typing import Dict, Any
import logging

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

from src.tools.gitlab_tools import (
    GitLabTools,
    create_get_mr_tool, create_post_mr_note_tool,
)
from src.utils.config import settings

logger = logging.getLogger(__name__)


class PRReviewerAgent:
    def __init__(self):

        self.llm = ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.google_api_key,
            temperature=0.1,
        )

        self.gitlab_tools = GitLabTools(
            settings.gitlab_token,
            settings.gitlab_url,
        )

        self.tools = [
            create_get_mr_tool(self.gitlab_tools),
            create_post_mr_note_tool(self.gitlab_tools)
        ]

        self.agent = self._create_agent()

    def _create_agent(self):

        system_prompt = """
You are an expert code reviewer and senior software engineer.

Your responsibilities:

1. Analyze GitLab Merge Requests
2. Identify bugs and code smells
3. Review security concerns
4. Review performance issues
5. Suggest improvements
6. Recommend testing gaps

Provide:

- Summary
- Strengths
- Issues Found
- Suggested Improvements
- Overall Risk Level

Be concise and actionable.
"""

        return create_agent(
            model=self.llm,
            tools=self.tools,
            system_prompt=system_prompt,
        )

    def review_pr(
            self,
            project_id: str,
            mr_iid: int,
            commit_sha: str = None
    ) -> Dict[str, Any]:

        try:

            review_request = f"""
Please review Merge Request #{mr_iid} in project {project_id}.

You MUST complete the following workflow:

Step 1:
- Call get_mr_details with:
  - project_id = "{project_id}"
  - mr_iid = {mr_iid}

Step 2:
- Analyze all returned code changes.
- Review for:
  - Code quality
  - Maintainability
  - Security issues
  - Performance concerns
  - Testing gaps
  - Best practices

Step 3:
Generate a review report in the following format:

## Summary

## Strengths

## Issues Found

## Security Concerns

## Performance Concerns

## Testing Recommendations

## Suggested Improvements

## Final Recommendation
(APPROVE / REQUEST CHANGES)

Step 4:
After generating the review report, you MUST call post_mr_note.
Use:
- project_id = "{project_id}"
- mr_iid = {mr_iid}
- note = the complete review report you generated

Important:
- Do not stop after generating the review.
- The task is not complete until post_mr_note has been successfully called.
- Your final response should confirm whether the review comment was posted successfully.
"""

            result = self.agent.invoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": review_request,
                        }
                    ]
                }
            )

            logger.info(f"details {result}")
            return {
                "success": True,
                "details": result,
            }

        except Exception as e:
            logger.exception("MR review failed")

            return {
                "success": False,
                "message": str(e),
            }

    def analyze_pr_summary(
            self,
            project_id: str,
            mr_iid: int,
    ) -> Dict[str, Any]:

        try:

            details = self.gitlab_tools.get_mr_details(
                project_id,
                mr_iid,
            )

            prompt = f"""
Analyze this Merge Request.

Title: {details['title']}
Files Changed: {details['changes_count']}

Return:

- Risk Level
- Review Focus Areas
- Estimated Review Time
- Priority

Keep under 100 words.
"""

            response = self.llm.invoke(
                [HumanMessage(content=prompt)]
            )

            return {
                "success": True,
                "summary": response.content,
            }

        except Exception as e:

            logger.exception("MR summary analysis failed")

            return {
                "success": False,
                "message": str(e),
            }