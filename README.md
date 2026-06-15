# AI GitLab Merge Request Reviewer

An AI-powered GitLab Merge Request reviewer built using FastAPI, LangChain, and Google Gemini.

The application listens to GitLab Merge Request events, analyzes code changes using Gemini, and automatically posts structured review feedback back to the Merge Request.

## Features

* Automatic GitLab Merge Request reviews
* Code quality analysis
* Security review
* Performance review
* Testing recommendations
* Merge Request comment generation
* Webhook-based review triggering
* Manual review API endpoint
* Gemini-powered code analysis

## Architecture

```text
GitLab MR Event
        │
        ▼
GitLab Webhook
        │
        ▼
FastAPI Service
        │
        ▼
Fetch MR Details
        │
        ▼
Gemini Analysis
        │
        ▼
Generate Review
        │
        ▼
Post Review Comment
        │
        ▼
GitLab MR
```

## Tech Stack

* Python 3.11+
* FastAPI
* LangChain
* Google Gemini
* GitLab API
* Uvicorn

## Project Structure

```text
src/
├── agents/
│   └── pr_reviewer.py
├── tools/
│   └── gitlab_tools.py
├── utils/
│   └── config.py
├── main.py
└── requirements.txt
```

## Setup

### Clone Repository

```bash
git clone <repository-url>
cd ai-gitlab-mr-reviewer
```

### Create Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file:

```env
GOOGLE_API_KEY=
GITLAB_TOKEN=
GITLAB_URL=https://gitlab.com
GEMINI_MODEL=gemini-2.5-flash

API_HOST=0.0.0.0
API_PORT=8000

GITLAB_WEBHOOK_SECRET=
```

## Running the Application

```bash
uvicorn src.main:app --reload
```

Application will start at:

```text
http://localhost:8000
```

## API Endpoints



### Manual Merge Request Review

```http
POST /review/{project_id}/{mr_iid}
```

Example:

```http
POST /review/123456/12
```

### Analyze Merge Request

Returns a quick summary and risk assessment.

```http
GET /analyze/{project_id}/{mr_iid}
```

### GitLab Webhook

```http
POST /webhook/gitlab
```

Configure this endpoint in GitLab Webhooks.

## GitLab Webhook Configuration

Navigate to:

```text
Project Settings
→ Webhooks
→ Add New Webhook
```

Set:

```text
URL:
https://your-domain.com/webhook/gitlab

Secret Token:
<same value as GITLAB_WEBHOOK_SECRET>
```

Enable:

* Merge Request Events

## Example Review Output

```text
Summary
Strengths
Issues Found
Security Concerns
Performance Concerns
Testing Recommendations
Suggested Improvements
Final Recommendation


https://gitlab.com/yukta12/csvbatchprocesssor/-/merge_requests/2
Peswani Yukta
@yukta12
1 day ago
Author
Owner
Summary
This Merge Request addresses a critical bug related to the premature shutdown of services in CsvBatchProcessor.java. It removes a sequential processing step and adds comments highlighting the flushing/wait bug. While the MR identifies a significant issue, the proposed changes are incomplete and introduce new concerns.

Strengths
Identifies Critical Bug: The MR correctly identifies a severe bug where parallelService and singletonService are shut down immediately without waiting for background threads to finish, leading to potential data loss or incomplete processing.
Issues Found
Incomplete Fix: The MR only comments on the "FLUSHING/WAIT BUG" but does not provide a code fix. The services are still shut down immediately.
Removal of processInSequential: The line processInSequential(uniqueFile, singletonService); was removed without any explanation or replacement. If this step was crucial for data integrity or business logic, its removal could introduce new bugs.
Unclear Comment: The comment // This will print long b is vague and provides no useful information.
Security Concerns
No direct security concerns are introduced by this specific change. However, if the processInSequential method handled sensitive data or operations, its removal without proper replacement could indirectly impact data integrity or security, depending on the broader system context.
Performance Concerns
The immediate shutdown of services is a functional bug rather than a performance concern. However, if the processInSequential method was performance-critical, its removal might impact overall processing time, though this is speculative without further context.
Testing Recommendations
Add Unit/Integration Tests for Service Shutdown: Implement tests to ensure that parallelService and singletonService properly await termination of all tasks before shutting down. These tests should verify that no tasks are prematurely terminated.
Review Tests for processInSequential: If processInSequential was removed, existing tests that relied on its functionality should be updated or removed. New tests should be considered if its functionality was replaced by another mechanism.
End-to-End Testing: Conduct end-to-end tests to verify that the entire CSV batch processing workflow completes successfully and all data is processed correctly, especially considering the identified flushing/wait bug.
Suggested Improvements
Implement a Proper Shutdown Mechanism: Modify the code to ensure that parallelService and singletonService wait for all tasks to complete before shutting down. This typically involves using awaitTermination() after calling shutdown().
Clarify processInSequential Removal: Provide a clear explanation in the MR description or as a code comment why processInSequential(uniqueFile, singletonService); was removed and what, if anything, replaces its functionality. If it's no longer needed, state that explicitly.
Remove or Clarify Vague Comment: The comment // This will print long b should either be removed or clarified to provide meaningful context.
Final Recommendation
REQUEST CHANGES
```



