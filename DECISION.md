Decision log: requirements
Decision: Build an AI support ticket system as version 1. Customers create tickets through POST /tickets; the API creates the ticket immediately and returns 201 Created with status: pending_analysis; Celery processes the AI analysis in the background.
Alternatives considered: FastAPI BackgroundTasks, ARQ, automatic AI replies, email ingestion.
Why I chose this solution: I want AI in the project, but I do not want a wrong AI answer to reach a customer directly. A human support agent reviews the AI draft and attachments before the final answer is sent. Celery with Redis is a realistic choice because AI analysis is slow and may fail, while the API should respond quickly.
Trade-off I accept: The project is more complex because it has an agent role, ticket statuses, retries, and human approval. I accept this because customer trust and controlled AI output are more important than the simplest possible implementation.


Ticket workflow
Decision: Use these ticket statuses: pending_analysis, analysis_failed, awaiting_agent_review, and answered.
Alternatives considered: Only pending and done; a full support workflow with new, in_progress, awaiting_customer, resolved, and closed; and adding a separate processing-job entity.
Why I chose this solution: These statuses show the real flow: AI is working, AI failed, an agent must review the draft, or the final answer was sent. A customer reply to an answered ticket reopens it as awaiting_agent_review.
Trade-off I accept: I do not add resolved and closed in version 1. The ticket can be reopened by a customer reply, but there is no separate closure process.


AI and cost control
Decision: AI analyzes only the ticket title and description. It does not analyze attachments. A customer reply triggers a new AI analysis, but each ticket has a maximum of 3 AI analyses.
Alternatives considered: AI analyzes attachments automatically; AI analyzes attachments only with customer consent; AI does not run again after a customer reply; and the agent edits the previous draft manually.
Why I chose this solution: Attachments may contain sensitive data, and analyzing them would increase privacy, security, and cost risks. After the third analysis, the customer can still reply, but the assigned agent handles the follow-up manually.
Trade-off I accept: The AI may miss useful evidence in attachments. I accept this because I want predictable costs and a smaller, safer MVP.


Access and attachments
Decision: Customers can access only attachments from their own tickets. Support agents can access attachments only for tickets assigned to them. Agents claim unassigned tickets using a conditional database update; if another agent claims the ticket first, the API returns 409 Conflict with TICKET_ALREADY_CLAIMED.
Alternatives considered: Only the uploading customer can access attachments; any agent can access all attachments; access based only on ticket status; 200 OK for a duplicate claim; and 404 Not Found for a claimed ticket.
Why I chose this solution: Assignment makes access more realistic and follows least privilege. A conditional update prevents two agents from claiming the same ticket, and 409 Conflict clearly tells the client why the claim failed.
Trade-off I accept: I need assignment logic and authorization rules for both ticket ownership and agent assignment. This is more work than allowing every agent to access every ticket.


Scale and limits
Decision: Version 1 supports up to 100 active users, about 500 tickets per day, and up to 10 concurrent AI analyses. The API creates each ticket synchronously, enqueues an AI task, and returns immediately. Each user can create a maximum of 10 tickets per minute.
Alternatives considered: Batch ticket creation, rejecting requests when the queue is too long, and allowing unlimited ticket creation.
Why I chose this solution: One ticket per request is simple and gives each customer an immediate response. Celery absorbs bursts of AI work, while rate limiting prevents one user from creating too many tickets.
Trade-off I accept: During a traffic burst, AI tasks may wait in the queue. I accept slower AI processing rather than rejecting normal customer requests.


Out of scope
Decision: Version 1 does not include email ingestion, automatic AI replies, AI analysis of attachments, real payments, multi-tenancy, Kubernetes, or advanced analytics.
Alternatives considered: Including attachments in AI analysis, automatic replies for simple questions, and a full enterprise support workflow.
Why I chose this solution: These features would increase scope without being necessary for the core value: create a ticket, analyze it with AI, review the draft, and send a controlled answer.
Trade-off I accept: The project is less complete than a production support platform. I accept this because a small, finished, well-explained project is better for a portfolio than a large unfinished one.


Authentication
Decision: Use a short-lived JWT access token (30 minutes) issued by POST /auth/login. Version 1 has no refresh token. Customers register themselves with POST /auth/register and always get the customer role; support agent accounts are not created through the public API.
Alternatives considered: Access token plus rotating refresh token stored in the database; server-side sessions with cookies; letting the client choose its role at registration.
Why I chose this solution: A safe refresh token needs server-side storage, rotation, and revocation (new table, migration, and endpoints). That is more scope than the core ticket flow needs for up to 100 users. Letting the client pick a role would let anyone become a support agent.
Trade-off I accept: Users must log in again after the token expires. The token cannot be revoked before it expires. The schema leaves room to add an optional refresh_token later without breaking clients.
