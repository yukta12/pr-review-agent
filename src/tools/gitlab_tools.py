from typing import Dict, Any
import gitlab
import logging

from langchain_core.tools import tool

logger = logging.getLogger(__name__)


class GitLabTools:
    def __init__(self, token: str, url: str = "https://gitlab.com"):
        self.gitlab = gitlab.Gitlab(url, private_token=token)

    def get_mr_details(self, project_id: str, mr_iid: int) -> Dict[str, Any]:
        try:
            project = self.gitlab.projects.get(project_id)
            mr = project.mergerequests.get(mr_iid)

            changes = mr.changes()

            files = []

            for change in changes.get("changes", []):
                if change.get("diff"):
                    files.append(
                        {
                            "filename": change.get("new_path")
                                        or change.get("old_path"),
                            "status": (
                                "modified"
                                if change.get("new_path")
                                   and change.get("old_path")
                                else "added"
                                if change.get("new_path")
                                else "deleted"
                            ),
                            "diff": change["diff"][:2000],
                        }
                    )

            return {
                "title": mr.title,
                "description": mr.description or "",
                "author": mr.author["username"],
                "state": mr.state,
                "source_branch": mr.source_branch,
                "target_branch": mr.target_branch,
                "files": files,
                "changes_count": len(files),
                "web_url": mr.web_url,
                "sha": mr.sha,
            }

        except Exception as e:
            logger.exception("Failed to fetch MR details")
            raise e
    def post_mr_note(self, project_id: str, mr_iid: int,note: str) -> bool:
        try:
            logger.info("posting Note")
            project = self.gitlab.projects.get(project_id)
            mr = project.mergerequests.get(mr_iid)

            mr.notes.create(
                {
                    "body": note
                }
            )

            return True

        except Exception as e:
            logger.exception("Failed to post MR note")
            return False


def create_get_mr_tool(gitlab_tools: GitLabTools):

    @tool
    def get_mr_details(project_id: str, mr_iid: int) -> str:
        """
        Get GitLab Merge Request details including changed files and diffs.
        """

        details = gitlab_tools.get_mr_details(project_id, mr_iid)

        output = f"""
MR Details

Title: {details['title']}
Author: {details['author']}
State: {details['state']}

Source Branch: {details['source_branch']}
Target Branch: {details['target_branch']}

Description:
{details['description']}

Files Changed: {details['changes_count']}
"""

        for file in details["files"][:10]:
            output += f"""

File: {file['filename']}
Status: {file['status']}

Diff:
{file['diff'][:500]}
"""

        return output

    return get_mr_details

def create_post_mr_note_tool(gitlab_tools: GitLabTools):

    @tool
    def post_mr_note(
            project_id: str,
            mr_iid: int,
            note: str,
    ) -> str:
        """
        Post a review comment on a GitLab Merge Request.
        """

        success = gitlab_tools.post_mr_note(
            project_id,
            mr_iid,
            note,
        )

        return (
            "MR note posted successfully."
            if success
            else "Failed to post MR note."
        )

    return post_mr_note