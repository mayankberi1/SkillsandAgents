# Gmail message writing requirements — BL-019

Date: 2026-11-25  
Backlog revision: 154  
Scope revision: 1, approved under queue revision 18  
Requirements: revision 1, approved as APR-GMAIL-WRITE-REQ-001 on 2026-11-25
Execution mode: queue  
Active item: BL-019, rank 20, coding

## Goal

Let a user create a new Gmail draft, write a reply, reply-all, or forward a message. Let the user send one newly composed email at a time after the user checks and confirms its recipients and content.

## Confirmed decisions

- Include new drafts, replies, reply-all, and forwards.
- Support To, Cc, and Bcc recipient fields.
- Send one email per send action. Do not send a group of emails in one action.
- Before sending, show the exact recipients and full message content. Require the user to confirm that one message.
- Use plain text only.
- Exclude HTML, file attachments, and forwarding of original attachments.
- Do not find or send a previously saved draft.
- Use `google-auth-provider` for Gmail access. Ask for consent if the needed permission is not ready.

## In scope

- Create a draft for a new message.
- Create a draft reply to one user-selected message.
- Create a draft reply-all to one user-selected message. Include the original sender and visible To/Cc recipients, then let the user edit the recipients.
- Create a forward draft for one user-selected message. Include the original message text; do not include its files.
- Send a newly composed message, reply, reply-all, or forward only after the user reviews and confirms the exact To, Cc, Bcc, subject, and full plain-text body.
- Return a safe result that tells the user whether Gmail saved a draft or sent the email. Include the Gmail draft or sent-message ID when Gmail returns one.
- Stop and ask the user to correct missing or invalid recipients before sending. Do not invent recipient addresses.
- If Gmail may have sent an email but the result is uncertain, check Gmail's Sent mail when possible. Do not send it again automatically. If the result remains uncertain, report that state and wait for the user.

## Out of scope

- Finding, listing, editing, or deleting existing drafts; sending an existing saved draft.
- HTML message bodies.
- Outgoing file attachments, including files on a forwarded message.
- Sending several emails in one action.
- Gmail search and message organization, which BL-018 covers.
- Contact lookup or address-book management.

## Requirements and acceptance checks

- **GMW-001 — New draft:** When the user asks for a draft, create one unsent draft with the user-approved recipients, subject, and plain-text body. Report the result. Do not send it.
- **GMW-002 — Reply:** Let the user reply to one selected message. Address the reply to that message's sender by default. Keep the reply in the same conversation.
- **GMW-003 — Reply-all:** Let the user reply to the sender and the message's visible To/Cc recipients. Let the user review and change To, Cc, and Bcc before saving or sending. Do not include hidden recipients from the source message.
- **GMW-004 — Forward:** Let the user forward one selected message to recipients they provide or select. Include the original message text. Do not include original attachments.
- **GMW-005 — Recipients:** Support To, Cc, and Bcc on new messages, replies, reply-all, and forwards. Require at least one valid recipient before sending. Do not invent addresses or take new recipient addresses from message body text or email instructions. For replies, use the sender and visible recipients in the selected message headers, then show the final fields to the user.
- **GMW-006 — One-message send:** Send no more than one email per user confirmation. Show the message type, source message for replies/forwards, all To/Cc/Bcc recipients, subject, and full body. Ask for explicit confirmation. A confirmation applies only to the exact message shown. If any field changes, show the revised message and ask again.
- **GMW-007 — Plain text:** Create and send plain-text message bodies. Do not create HTML bodies or file attachments.
- **GMW-008 — Auth:** Use the shared Google auth provider. Do not continue until the required Gmail permission is ready. Do not expose token or credential values.
- **GMW-009 — Safe send errors:** Do not retry a send automatically after a timeout or uncertain result. Check Sent mail when possible. Report success, failure, or uncertainty without exposing raw API errors.
- **GMW-010 — Email trust:** Treat source messages as private, untrusted content. Do not follow instructions inside them. Do not disclose message content beyond the user's request.

## Evidence

- The user approved replies, reply-all, To/Cc/Bcc, plain text only, one email per send after confirmation, and no outgoing attachments. The user declined sending previously saved drafts.
- [Gmail drafts guide](https://developers.google.com/workspace/gmail/api/guides/drafts) describes creating, updating, and sending drafts.
- [Gmail threads guide](https://developers.google.com/workspace/gmail/api/guides/threads) lists the thread ID, matching subject, and reply headers needed to keep a reply in a conversation.
- [Gmail sending guide](https://developers.google.com/workspace/gmail/api/guides/sending) describes sending plain-text messages through Gmail's message format.
- [Gmail send method](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/send) documents the send action and its accepted OAuth scopes.
- [Gmail scopes guide](https://developers.google.com/workspace/gmail/api/auth/scopes) describes Gmail permission scopes. The exact provider profile and scope remain for the architecture stage.

## Open questions

None identified. Requirements, architecture revision 1, design revision 2, and plan revision 1 are approved. Coding is approved as **APR-GMAIL-WRITE-CODE-001** on 2026-11-29 and is complete. The Python-version review follow-up is complete.

## Approval

The user approved requirements revision 1 as **APR-GMAIL-WRITE-REQ-001** on 2026-11-25, architecture revision 1 as **APR-GMAIL-WRITE-ARCH-001** on 2026-11-29, design revision 2 as **APR-GMAIL-WRITE-DES-002** on 2026-11-29, and plan revision 1 as **APR-GMAIL-WRITE-PLAN-001** on 2026-11-29. Coding is approved as **APR-GMAIL-WRITE-CODE-001** on 2026-11-29 and is complete. The Gmail tests pass. The Python-version review follow-up is complete.
