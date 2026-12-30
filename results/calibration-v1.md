## case-041 (normal)
**Req:** Users can set a task to repeat every week on the same weekday.

**Expected:** ['repeat field weekly weekday, date format', 'no repeat allowed', 'status resets to To Do and due date resets each repeat', 'other fields unaffected']
**Must not:** ['no repeated task created', 'wrong repeat date']

### **QA Test Plan: Weekly Task Repetition**

#### **1. Requirement Analysis & Flagged Clarifications**
Before proceeding with testing, the following ambiguities in the requirement (**"Users can set a task to repeat every week on the same weekday"**) must be flagged for product/engineering clarification:
1. **Timezone Changes / Daylight Saving Time (DST):** If a user sets a task for 9:00 AM every Monday, does it stay 9:00 AM local time when DST ends/begins, or does it shift relative to UTC?
2. **Task Completion State:** If a weekly task is *not* completed by the user on its due day, does the system roll it over, mark it overdue, or skip it and generate the next week's instance?
3. **Past Dates:** Can a user set a weekly repeating task to start on a date in the past?
4. **End Date / Occurrence Limit:** Does this requirement include an "End Date" or "Number of Occurrences" limit, or does it repeat indefinitely until deleted? (Assumed infinite for baseline testing).

---

#### **2. Test Scenarios & Test Cases**

##### **Category 1: Happy Path (Standard Functionality)**
*   **TC-HP-001: Set weekly repetition on the current day**
    *   *Precondition:* User is creating a new task. Today is Wednesday.
    *   *Action:* Set task for today and enable "Repeat every week on Wednesday". Save the task.
    *   *Expected Result:* Task is created successfully with a weekly recurrence indicator for Wednesdays.
*   **TC-HP-002: Set weekly repetition on a future day of the current week**
    *   *Precondition:* User is creating a task. Today is Monday.
    *   *Action:* Select Friday as the task date and enable "Repeat every week on Friday". Save.
    *   *Expected Result:* Task appears on this Friday and is scheduled to repeat every subsequent Friday.
*   **TC-HP-003: Task regeneration after completion**
    *   *Precondition:* A weekly task is set to repeat every Tuesday. Today is Tuesday (Instance 1).
    *   *Action:* Mark Instance 1 as "Complete".
    *   *Expected Result:* Instance 1 is marked completed, and a new instance of the task is automatically generated for the following Tuesday.

##### **Category 2: Edge Cases**
*   **TC-EC-001: Leap Year / February 29th boundary**
    *   *Precondition:* Task is set to repeat weekly on Thursdays. One of the occurrences falls on Feb 29th in a leap year.
    *   *Action:* Observe task generation across the leap year transition.
    *   *Expected Result:* Task successfully generates on Feb 29th and the following Thursday (March 6th).
*   **TC-EC-002: Year boundary transition**
    *   *Precondition:* Task is set to repeat weekly on Tuesdays. 
    *   *Action:* Observe task generation when the occurrence falls on December 31st of year $X$ and January 7th of year $X+1$.
    *   *Expected Result:* Next instance correctly calculates the year increment.
*   **TC-EC-003: Editing a single instance vs. all future instances**
    *   *Precondition:* A task repeats every Monday.
    *   *Action:* Edit *only* the upcoming Monday's time/title, leaving the rest of the series intact.
    *   *Expected Result:* Only the selected instance changes; subsequent Mondays retain the original configuration.
*   **TC-EC-004: Editing the recurrence weekday**
    *   *Precondition:* Task repeats every Wednesday.
    *   *Action:* Edit the task series to repeat every Thursday instead. Save.
    *   *Expected Result:* Future occurrences shift from Wednesday to Thursday.

##### **Category 3: Negative Cases**
*   **TC-NEG-001: Selecting conflicting or zero weekdays**
    *   *Precondition:* User is configuring task recurrence.
    *   *Action:* Attempt to save a weekly repeating task without selecting a weekday (if the UI allows unchecking).
    *   *Expected Result:* System prevents saving and displays a validation error (e.g., "Please select a weekday for weekly repetition").
*   **TC-NEG-002: Deleting the master series vs. deleting a single instance**
    *   *Precondition:* Task repeats weekly.
    *   *Action:* Select "Delete this instance only" and verify the state of the series.
    *   *Expected Result:* The current instance is removed, but the next week's instance is still generated as scheduled.
    *   *Action (Part 2):* Select "Delete entire series".
    *   *Expected Result:* All future instances are completely removed from the system.
*   **TC-NEG-003: Timezone mismatch creation**
    *   *Precondition:* User changes device/account timezone after setting a weekly task.
    *   *Action:* Check the trigger time of the weekly task.
    *   *Expected Result:* Task triggers correctly according to the defined business logic (either adjusted to the new local time or remaining anchored to the original timezone—pending clarification from Section 1).

**My scores (1-5):** coverage=4 correctness=5 priority=1 expected_results=5 relevance=5 executability=4

---

## case-008 (normal)
**Req:** Deleting a project should require confirmation.

**Expected:** ['confirmation prompt on delete', 'only clicking delete deletes', 'only admin can delete']
**Must not:** ['delete without prompt', 'delete after cancel', 'non-admin deletes']

### **QA Analysis & Test Plan**

#### **1. Requirement Flagging (Ambiguities & Underspecification)**
Before drafting the test cases, the following ambiguities in the requirement *“Deleting a project should require confirmation”* must be flagged:
* **Confirmation Mechanism:** What form does the confirmation take? (e.g., A modal pop-up with a "Confirm" button, a browser native `window.confirm()` alert, typing the project name to confirm, or entering a password?) *Assumption for this test plan: A standard modal dialog with "Cancel" and "Delete" buttons.*
* **Reversibility:** Is there a "Soft Delete" (trash/recycle bin with a recovery period) or is it a "Hard Delete" (permanent immediate erasure)? *Assumption: Hard delete or immediate removal from the active project list.*
* **Cascading Effects:** Does deleting a project delete all associated tasks, files, and user permissions within it? 

---

### **2. Test Plan**

#### **Test Suite Overview**
* **Happy Path:** Verify that the confirmation flow works successfully under normal user operations.
* **Edge Cases:** Verify behavior under rapid interactions, UI state changes, or boundary conditions.
* **Negative Cases:** Verify that projects are *not* deleted when confirmation is bypassed, cancelled, or interrupted.

---

### **3. Test Cases**

| Test Case ID | Scenario / Description | Expected Result | Type |
| :--- | :--- | :--- | :--- |
| **TC-HP-01** | Click "Delete" on a project, then click "Confirm/Delete" in the confirmation modal. | The project is permanently deleted and removed from the project list/dashboard. A success toast/notification appears. | Happy Path |
| **TC-HP-02** | Click "Delete" on a project, then click "Cancel" (or the 'X' close button) in the confirmation modal. | The modal closes. The project remains intact and is *not* deleted. | Happy Path |
| **TC-NC-01** | Attempt to trigger project deletion via API directly without passing the required confirmation flag/payload. | The API returns a `400 Bad Request` (or equivalent) error. The project is not deleted in the database. | Negative |
| **TC-NC-02** | Press the `ESC` key while the confirmation modal is open. | The modal closes without deleting the project. (Standard accessibility behavior). | Negative |
| **TC-NC-03** | Click outside the confirmation modal (backdrop click) while it is open. | Depending on design specs, either the modal closes safely without deleting, or requires an explicit action. Project must *not* be deleted. | Negative |
| **TC-EC-01** | Rapidly double-click the "Delete" button on the project card. | Only one confirmation modal appears. The app does not crash or send duplicate delete requests. | Edge Case |
| **TC-EC-02** | Rapidly double-click the "Confirm" button inside the deletion modal. | The system handles the race condition gracefully (e.g., disables the button on first click), deleting the project once without throwing a `404 Not Found` or server error on the second click. | Edge Case |
| **TC-EC-03** | Delete a project while another user/tab updates or modifies the same project simultaneously. | The system handles the concurrency gracefully (e.g., shows an error like "Project has already been deleted" or proceeds with confirmation), maintaining data integrity without crashing. | Edge Case |

**My scores (1-5):** coverage=3 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-002 (normal)
**Req:** Admins can invite members to a project by email. Invitations expire after 7 days.

**Expected:** ['invite functionality exists', 'existing member cannot be re-invited', 'invitation email generated and sent', 'link valid 7 days, invalid from day 8', 'email address validated']
**Must not:** ['invite with invalid email', 'link usable after 7 days']

As a QA engineer, I have reviewed the requirement: *"Admins can invite members to a project by email. Invitations expire after 7 days."*

### ⚠️ Requirements Gaps & Underspecified Areas
Before proceeding with the test cases, I must flag the following ambiguities in the requirement that need product/engineering clarification:
1. **Idempotency:** What happens if an Admin invites the same email address twice before the 7 days expire? (Does it resend, extend the expiration, or throw an error?)
2. **User Existence:** What happens when the invited email belongs to an *existing* system user versus a *new* user? (Does the existing user get added directly, or do they still get an email invite?)
3. **Revocation:** Can Admins cancel/revoke a pending invitation before the 7 days are up?
4. **Timezone/Exact Expiration:** Does the 7-day expiration happen at the exact minute it was sent, or at the end of the 7th calendar day (e.g., 23:59:59)?

---

# Test Plan: Project Member Invitations

## 1. Scope
* **In Scope:** Admin invite functionality, email delivery, expiration logic (7 days), role validation, and member onboarding via invite link.
* **Out of Scope:** Project permissions management post-joining, email service provider (SMTP) downtime handling.

## 2. Test Cases

### A. Happy Path (Positive Cases)
| ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **HP-01** | Admin invites a valid, non-registered email address to a project. | Invitation is successfully sent. A pending invitation record is created in the database with an expiration date set to exactly 7 days from creation. |
| **HP-02** | Invited user clicks the invitation link within the 7-day window. | User is directed to the registration/login page, and upon authentication, is successfully added to the project. |
| **HP-03** | Admin invites an existing system user by email. | Invitation is sent, and upon clicking the link (or logging in), the user is added to the project. *(Assuming standard flow based on gap #2)*. |

### B. Edge Cases
| ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **EC-01** | User accepts the invitation on the **7th day** (e.g., at 6 days, 23 hours). | The invitation is still valid, and the user successfully joins the project. |
| **EC-02** | Admin enters an email with leading/trailing spaces or mixed casing (e.g., `Test.User@Email.com `). | System trims/normalizes the email, sends the invite successfully, and treats it as case-insensitive. |
| **EC-03** | Admin sends multiple invites to the same email for the same project sequentially. | *Depends on clarification:* System either updates the existing invite expiration or successfully handles duplicate pending states without crashing. |

### C. Negative Cases
| ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **NC-01** | Non-admin user (e.g., standard project member, guest) attempts to send an invite. | Action is blocked. UI shows an error/unauthorized message, and no invite is sent. |
| **NC-02** | Admin attempts to invite using an invalid email format (e.g., `plainstring`, `missing@domain`, `@domain.com`). | Form validation fails. The "Send Invite" button remains disabled or an inline error prompts the user to enter a valid email. |
| **NC-03** | User attempts to use the invitation link on the **8th day** (e.g., after 7 days and 1 minute). | Link is invalid/expired. User sees an informative error page (e.g., "This invitation has expired. Please ask your admin for a new one.") and is not added to the project. |
| **NC-04** | User attempts to reuse an invitation link that has already been successfully accepted. | Link is invalid. User is informed that the invitation has already been used. |
| **NC-05** | Admin attempts to invite an email address that is already an active member of the project. | System prevents the invite and displays a message stating the user is already a member. |

**My scores (1-5):** coverage=5 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-018 (normal)
**Req:** Archived projects are read-only.

**Expected:** ['no edit access when archived', 'un-archive restores edit', 'only admin/owner un-archives']
**Must not:** ['edit archived project']

As a QA Engineer, I have reviewed the requirement: **"Archived projects are read-only."**

### 1. Clarifications & Flags (Underspecified Requirements)
Before testing, the following ambiguities should be clarified with the Product Manager/UX:
*   **Definition of "Read-Only":** Does this mean UI elements (buttons, inputs) are hidden, disabled, or does the backend strictly reject mutations? (Ideally, *both*).
*   **Definition of "Project":** What entities are nested under a project? (e.g., tasks, comments, attachments, members). Are sub-items also read-only?
*   **Exceptions:** Can users still *export* data, *delete* the project, or *unarchive* the project? (Usually, unarchiving is allowed, but needs definition).
*   **Visibility:** Do archived projects still appear in search results, dashboards, and shared links?

---

### 2. Test Cases

#### A. Happy Path (Positive Tests)
*   **TC-HP-01: Viewing an Archived Project**
    *   *Steps:* Navigate to an archived project.
    *   *Expected Result:* Project details, metadata, and associated lists (tasks/files) are successfully loaded and visible to the user.
*   **TC-HP-02: Unarchiving a Project (if applicable)**
    *   *Steps:* Locate an archived project, click "Unarchive", and confirm.
    *   *Expected Result:* The project is restored to active status, and write operations become available again.

#### B. Edge Cases
*   **TC-EC-01: Concurrent Modification**
    *   *Steps:* User A has an active project open in their browser. User B archives the project. User A attempts to save a pending edit on a task within that project.
    *   *Expected Result:* The action is blocked by the system, and a clear error message is displayed (e.g., "This project has been archived and can no longer be edited").
*   **TC-EC-02: API Direct Mutation (Bypassing UI)**
    *   *Steps:* Send a `PUT`, `POST`, or `DELETE` request via Postman/cURL to modify a resource (e.g., add a task or edit the project title) inside an archived project.
    *   *Expected Result:* The backend returns an HTTP error code (e.g., `403 Forbidden` or `422 Unprocessable Entity`).
*   **TC-EC-03: Bulk Operations**
    *   *Steps:* Select a mix of active and archived projects and attempt a bulk operation (e.g., "Change Owner" or "Tag").
    *   *Expected Result:* The system either excludes the archived project from the bulk action successfully or rejects the entire batch with an explanatory message.

#### C. Negative Tests (Write Operations that MUST be blocked)
*   **TC-NEG-01: Edit Project Metadata**
    *   *Steps:* Open an archived project, attempt to edit the project name, description, or settings.
    *   *Expected Result:* Edit fields are disabled in the UI, or saving changes results in a validation/error message.
*   **TC-NEG-02: Create Child Resources (Tasks/Milestones)**
    *   *Steps:* Open an archived project and attempt to create a new task, milestone, or upload a file.
    *   *Expected Result:* The "Create Task" / "Upload" buttons are hidden/disabled, or the action fails with an error if triggered via API.
*   **TC-NEG-03: Edit Child Resources (Tasks/Comments)**
    *   *Steps:* Open an existing task within an archived project. Attempt to edit the task description, change its status, or post a new comment.
    *   *Expected Result:* All modification actions are blocked/disabled.
*   **TC-NEG-04: Delete Child Resources**
    *   *Steps:* Attempt to delete a task or file located inside an archived project.
    *   *Expected Result:* The delete action is disabled or rejected by the system.

**My scores (1-5):** coverage=4 correctness=5 priority=1 expected_results=5 relevance=5 executability=4

---

## case-016 (normal)
**Req:** The project dashboard shows task counts by status.

**Expected:** ['dashboard widget counts by status', 'counts update on every status transition']
**Must not:** ["counts include other projects' tasks"]

**QA Engineer Test Plan**

### 1. Requirement Analysis & Flagging (Underspecification Check)
*Status: **FLAGGED FOR UNDERSPECIFICATION***

Before proceeding with testing, the following ambiguities in the requirement ("*The project dashboard shows task counts by status*") must be clarified by the Product/Design team:
1. **Status Definitions:** What are the exact valid task statuses (e.g., *To Do, In Progress, Done, Blocked*)? Are these hardcoded or dynamic per project?
2. **Scoping:** Do the counts represent *all* tasks in the project, or are they filtered by the currently logged-in user, date range, or assignee?
3. **Zero-Count Handling:** If a status has zero tasks (e.g., 0 tasks in "Blocked"), should that status still appear with a "0", or be hidden entirely?
4. **Interactivity:** Are these count badges/widgets clickable to drill down into a filtered task list view, or are they static read-only numbers?
5. **Real-time Updates:** If a task status is updated elsewhere in the app, does the dashboard count update instantly (via WebSockets/polling) or upon manual page refresh?

*Assumption for the test cases below:* Standard statuses exist (*To Do, In Progress, Done*), counts are project-wide, zero counts are displayed, and data updates on page load.

---

### 2. Test Cases

#### A. Happy Path Test Cases
Verify that the dashboard accurately calculates and displays task counts under normal operating conditions.

| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **HP-01** | View dashboard for a project with tasks distributed across all standard statuses. | The dashboard displays correct numerical counts for each status category (e.g., To Do: 5, In Progress: 3, Done: 10). |
| **HP-02** | Add a new task to the project and refresh the dashboard. | The count for the corresponding initial status increases by 1. |
| **HP-03** | Change the status of an existing task (e.g., from *To Do* to *In Progress*). | The count for *To Do* decreases by 1, and the count for *In Progress* increases by 1. |
| **HP-04** | Delete a task from the project. | The count for the status of the deleted task decreases by 1. |

#### B. Edge Case Test Cases
Verify system behavior at boundaries, extremes, or unusual states.

| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **ED-01** | View dashboard for a brand new project with **zero** tasks created. | All status counts display `0` (or the empty states render correctly without crashing). |
| **ED-02** | View dashboard for a project with an extremely high number of tasks (e.g., 10,000+ tasks). | Counts aggregate correctly without performance degradation or UI layout breaking (numbers formatted correctly, e.g., 10k+ if applicable). |
| **ED-03** | Task statuses containing special characters or very long names (if custom statuses are allowed). | Status labels wrap correctly and do not overlap with the numerical counts. |
| **ED-04** | Rapidly change a task's status multiple times in succession, then check the dashboard. | The final counts accurately reflect the final state of the task without race conditions. |

#### C. Negative Test Cases
Verify system robustness when handling invalid states, missing data, or unauthorized access.

| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **NC-01** | Database query failure or API timeout when fetching task counts. | The dashboard displays a graceful error message (e.g., "Failed to load task counts") instead of infinite loading spinners or crashing the UI. |
| **NC-02** | User attempts to view the dashboard for a project ID that does not exist or has been deleted. | The system returns a 404 error or redirects appropriately without showing incorrect data. |
| **NC-03** | User with "Guest" or restricted permissions views the dashboard where projects have restricted tasks. | Counts only reflect tasks the user has permission to view (or access is appropriately denied). |

**My scores (1-5):** coverage=5 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-015 (normal)
**Req:** Users get notified when someone comments on their task.

**Expected:** ["notify owner on others' comments"]
**Must not:** ['notify on own comment', "commenter notified for own comment on others' task"]

As a QA engineer, I have analyzed the requirement: *"Users get notified when someone comments on their task."*

### 1. Requirements Analysis & Flagging (Underspecified Areas)
Before proceeding with the test plan, I must flag that this requirement is **heavily underspecified**. To ensure comprehensive test coverage and prevent bugs, the following questions need clarification from Product/Design:
*   **Notification Channel:** Are these in-app notifications, email notifications, push notifications (mobile), or a combination?
*   **Opt-in/Opt-out:** Can users disable these notifications? Is there a preference center?
*   **Self-Commenting:** Do users get notified if they comment on *their own* task? (Usually, no).
*   **Task Assignment:** Does "their task" mean tasks they created, tasks assigned to them, or both?
*   **Batching/Throttling:** If 10 comments are made in 1 minute, does the user get 10 separate notifications, or one digested notification?
*   **Permissions:** What happens if a user is removed from a task and *then* a comment is added? Do they still get notified?

*Assumption for this test plan:* We are testing standard **In-App and Email notifications** where "their task" means a task assigned to the user, triggered immediately upon a comment made by *another* user.

---

### 2. Test Plan Scope
*   **In-Scope:** Triggering conditions, notification delivery (In-app & Email), content accuracy, basic permission checks.
*   **Out-of-Scope:** Load/stress testing of the notification service, third-party email provider uptime.

---

### 3. Test Cases

#### Category 1: Happy Path
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **HP-01** | User A comments on a task assigned to User B. | User B receives an in-app notification immediately. |
| **HP-02** | User A comments on a task assigned to User B. | User B receives an email notification containing the commenter's name, task name, and comment snippet. |
| **HP-03** | User clicks on the in-app notification. | User is redirected directly to the specific task and the newly added comment. |
| **HP-04** | User clicks the CTA link in the email notification. | User is directed to the specific task (after authentication, if applicable). |

#### Category 2: Edge Cases
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **ED-01** | User A comments on a task assigned to *themselves*. | User A **does not** receive a notification. |
| **ED-02** | User A leaves a very long comment (e.g., 1000+ characters) on User B's task. | Notification content handles text truncation gracefully (e.g., ellipses "...") without breaking the UI or email layout. |
| **ED-03** | Multiple users (User A and User C) comment on User B's task simultaneously. | User B receives two distinct notifications (or as per defined batching rules). |
| **ED-04** | A comment is edited by the author after posting. | *Flag:* Are notification edits supported? Assuming no—notification remains tied to the initial comment or does not update. |
| **ED-05** | A comment is deleted by the author shortly after posting. | *Flag:* Does the notification persist? Clicking it should ideally show a "Comment no longer exists" state rather than a 404 error. |

#### Category 3: Negative Cases
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **NEG-01** | An unauthenticated system process or API bot adds a comment to User B's task. | Notification is suppressed (unless system notifications are explicitly required). |
| **NEG-02** | User A comments on a task where User B has **no access permissions** (e.g., private task). | User B does not receive a notification and cannot see the task. |
| **NEG-03** | User B has explicitly disabled "Task Comment Notifications" in their settings. | User A comments on User B's task; User B receives **no** notification. |
| **NEG-04** | Email server is down/fails when User A comments on User B's task. | In-app notification still triggers successfully; email failure is logged gracefully without crashing the commenting feature. |

**My scores (1-5):** coverage=5 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-009 (edge)
**Req:** Users can upload attachments to a task, up to 25 MB per file.

**Expected:** ['upload button associated with task', '24MB file uploads', 'attachment count limit', 'remove attachment']
**Must not:** ['25.1MB file uploads', 'upload failure without error message', 'viewer uploads']

As a QA Engineer, I have reviewed the requirement: *"Users can upload attachments to a task, up to 25 MB per file."*

### 1. Requirements Analysis & Flagged Clarifications
Before writing the test plan, the following ambiguities and underspecified areas must be flagged for the Product/Dev team:
* **Allowed File Types:** Are there restrictions on extensions (e.g., blocking `.exe`, `.bat`), or are all file types permitted?
* **Total Task Limit:** Is there a cap on the *total* size of all attachments combined per task, or just a 25 MB limit per individual file?
* **Storage/Cloud Limits:** How should the UI behave during upload (e.g., progress bar, cancel button)? What is the expected timeout duration for a 25 MB upload on slow networks?
* **Error Messaging:** Are there specific error messages required when a file exceeds the limit or fails to upload?

---

### 2. Test Plan: Task Attachments (25 MB Limit)

#### A. Happy Path Test Cases (Standard functionality)
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **HP-01** | Upload a valid file well under the limit (e.g., 2 MB PDF) to a task. | File uploads successfully, appears in the task attachment list with the correct name and size, and can be downloaded/previewed. |
| **HP-02** | Upload multiple files simultaneously (all under 25 MB). | All selected files upload successfully and are attached to the task. |
| **HP-03** | Upload a file exactly at the boundary limit (e.g., 25.0 MB). | File uploads successfully. |
| **HP-04** | Delete an attached file from a task. | File is successfully removed from the task UI and storage. |

#### B. Edge Case Test Cases (Boundaries and limitations)
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **EC-01** | Upload a file that is just slightly over the limit (e.g., 25.01 MB or 25,000,001 bytes). | Upload is blocked. A clear error message is displayed stating the file exceeds the 25 MB limit. |
| **EC-02** | Upload a file with a very long filename and/or special characters/spaces (e.g., `test@file#name (1).pdf`) under 25 MB. | File uploads successfully without breaking the UI or failing storage naming conventions. |
| **EC-03** | Upload a file with a 0 KB size (empty file). | System handles it gracefully (either allows it with 0 KB displayed or blocks it with an appropriate message depending on business logic). |
| **EC-04** | Network interruption (e.g., disconnect Wi-Fi) mid-upload for a 20 MB file. | Upload fails gracefully, displays a network error message, and provides a "Retry" option. Leaves no corrupted partial files in the task. |

#### C. Negative Case Test Cases (Error handling and security)
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **NC-01** | Attempt to upload a massive file (e.g., 100 MB video). | Upload is immediately blocked (client-side validation preferred) or fails server-side with a clear error message. |
| **NC-02** | Attempt to upload an unsupported/malicious file type (e.g., `.exe`, `.scr`)—*assuming file type restrictions exist*. | Upload is blocked with a security/file-type error message. |
| **NC-03** | Attempt to upload an attachment to a task where the user lacks permissions (e.g., read-only access). | The upload option/button is either hidden/disabled, or the upload action fails with a "Permission Denied" error. |
| **NC-04** | Concurrent uploads: Two users attempt to upload attachments to the same task at the exact same time. | Both uploads process successfully without race conditions or database locks. |

**My scores (1-5):** coverage=4 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-007 (normal)
**Req:** The task list should support filtering by status and assignee.

**Expected:** ['filter views by status and assignee', 'empty result when none match', 'status/assignee selectable, not typed', 'list updates when filter applied']
**Must not:** ['incorrect tasks shown with filter', 'filtered view when no filter applied']

As a QA Engineer, I have reviewed the requirement: *"The task list should support filtering by status and assignee."*

### 1. Requirements Analysis & Flagging (Ambiguities & Underspecification)
Before testing, the following ambiguities should be clarified with the Product Manager/UX designer, as they impact test design:
*   **Multi-select vs. Single-select:** Can a user select multiple statuses/assignees at once (e.g., Status: *In Progress* AND *Review*), or only one at a time?
*   **Combination Logic:** When both Status and Assignee filters are applied, is it an **AND** operation (Tasks matching *both* criteria) or an **OR** operation? *(Assumed AND for this plan).*
*   **Default State:** What is the default view? (e.g., "All Tasks", excluding archived ones?).
*   **Assignee Edge Cases:** How are unassigned tasks represented? Is there a "Unassigned" filter option? What about deleted users who still have tasks assigned to them?
*   **URL Persistence:** Do the filters persist in the URL parameters so users can share filtered views?
*   **Empty States:** What UI is displayed when no tasks match the filter criteria?

---

### 2. Test Plan Scope

*   **Happy Path:** Standard filtering operations using valid inputs (single and combined).
*   **Edge Cases:** Special characters, long names, empty states, pagination behavior, and extreme data loads.
*   **Negative Cases:** Invalid inputs, unauthorized access, and conflicting/non-existent filter combinations.

---

### 3. Test Cases

#### Category A: Happy Path (Functional)

| Test ID | Test Scenario | Expected Result |
| :--- | :--- | :--- |
| **HP-01** | Filter by a single Status (e.g., "Open"). | The task list updates to show *only* tasks with the "Open" status. |
| **HP-02** | Filter by a single Assignee (e.g., "John Doe"). | The task list updates to show *only* tasks assigned to John Doe. |
| **HP-03** | Filter by both Status ("In Progress") AND Assignee ("Jane Smith") simultaneously. | The task list updates to show *only* tasks that are both "In Progress" AND assigned to Jane Smith. |
| **HP-04** | Clear an individual filter (e.g., clear Assignee while keeping Status). | The Assignee filter resets to "All", but the Status filter remains active, updating the list accordingly. |
| **HP-05** | Clear all applied filters at once (using a "Clear Filters" button). | All filters reset to default ("All"), and the complete, unfiltered task list is displayed. |

#### Category B: Edge Cases

| Test ID | Test Scenario | Expected Result |
| :--- | :--- | :--- |
| **ED-01** | Apply a filter that results in zero matching tasks. | An appropriate empty state message is displayed (e.g., "No tasks found matching these filters"), with a prompt to clear filters. |
| **ED-02** | Filter by an Assignee with a very long name or special characters (e.g., "José María-O'Connor"). | The filter applies successfully, UI handles the text wrapping correctly, and matching tasks are shown. |
| **ED-03** | Filter for tasks that are "Unassigned" (if supported). | The list displays only tasks where the assignee field is blank/null. |
| **ED-04** | Apply filters, then paginate through the results (e.g., go to Page 2). | The applied filters persist across pagination pages; page 2 only shows items matching the active filters. |
| **ED-05** | Apply filters, then refresh the browser page. | Filters persist (either via UI state retention or URL query params, depending on design specs), and the filtered list reloads. |
| **ED-06** | A new task is created that matches currently active filters while the user is viewing the list. | *(If real-time/WebSockets are supported)* The new task automatically appears in the filtered list. Otherwise, verified upon manual refresh. |

#### Category C: Negative Cases

| Test ID | Test Scenario | Expected Result |
| :--- | :--- | :--- |
| **NE-01** | Attempt to apply a filter using a manipulated URL parameter for a non-existent status (e.g., `?status=InvalidStatus`). | The system gracefully handles the invalid input, ignores the invalid filter (or shows an empty state), and does not crash. |
| **NE-02** | Attempt to filter by an Assignee ID that the user does not have permission to view. | The system restricts access, returns zero results, or shows an appropriate permission error without exposing unauthorized data. |
| **NE-03** | Rapidly toggle/spam click multiple filter dropdowns in quick succession. | The UI handles race conditions gracefully, cancelling stale requests, and ultimately displays the correct final selected filter state without UI freezing. |

**My scores (1-5):** coverage=5 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-035 (underspecified)
**Req:** The dashboard should load faster.

**Expected:** ['clarify target load time (e.g. within 10s)']
**Must not:** ['useless constraint like within 10 minutes']

As a QA Engineer, I must first flag that this requirement is **severely underspecified**. 

### 🚩 Requirement Flag & Clarification
* **The Issue:** "The dashboard should load faster" is a qualitative, subjective statement. It lacks a measurable Acceptance Criterion (e.g., "Load time must be under 2 seconds" or "Load time must improve by 50% compared to the current baseline"). 
* **Assumption for this Test Plan:** To write actionable test cases, I will assume a non-functional performance requirement of **< 2.0 seconds** for the dashboard’s Time to Interactive (TTI) under standard network conditions, and that "faster" implies an improvement over the current baseline.

---

# Test Plan: Dashboard Performance Optimization

## 1. Objective
To verify that the dashboard load time meets the performance threshold without sacrificing functionality, data accuracy, or visual integrity across supported environments.

## 2. Test Scope
* **In-Scope:** Page load times, API response times, caching behavior, database query performance (indirectly via UI), rendering performance under varying network speeds and data loads.
* **Out-of-Scope:** Deep backend infrastructure load testing (unless specified), third-party widget performance outside our control.

---

## 3. Test Cases

### A. Happy Path / Performance Tests (Meeting the SLA)
*These test cases verify that under normal, expected conditions, the dashboard meets the desired speed threshold.*

| Test ID | Scenario | Test Steps | Expected Result |
| :--- | :--- | :--- | :--- |
| **HP-01** | Standard Desktop Load | 1. Clear browser cache/cookies.<br>2. Navigate to the dashboard URL on a standard broadband connection.<br>3. Measure time from navigation start to fully rendered widgets (TTI). | Dashboard fully loads and is interactive in **< 2.0 seconds**. |
| **HP-02** | Repeat Visit (Caching) | 1. Load the dashboard once.<br>2. Navigate away.<br>3. Return to the dashboard.<br>4. Measure load time. | Dashboard loads in **< 1.0 second** utilizing browser/local caching. |
| **HP-03** | API Payload Optimization | 1. Open browser Developer Tools (Network tab).<br>2. Load the dashboard.<br>3. Inspect the size of the initial payload/API calls. | Payload size is reduced compared to the baseline (e.g., pagination applied, unneeded fields removed). |

---

### B. Edge Cases
*These test cases verify performance behavior at the boundaries of system capacity and varying network states.*

| Test ID | Scenario | Test Steps | Expected Result |
| :--- | :--- | :--- | :--- |
| **EC-01** | Slow Network (3G Simulation) | 1. Set DevTools network throttling to "Slow 3G".<br>2. Load the dashboard. | Dashboard implements progressive loading (e.g., skeletons/spinners) and loads critical content within an acceptable threshold (**< 5.0 seconds** for throttled networks). |
| **EC-02** | Maximum Data Volume | 1. Populate the user account with the maximum expected volume of data (e.g., 5 years of historical data, max widgets enabled).<br>2. Load the dashboard. | Dashboard loads within the threshold (**< 2.5 seconds**) or gracefully handles pagination/lazy loading without freezing the UI thread. |
| **EC-03** | Concurrent Users (Load Test) | 1. Simulate $X$ concurrent users accessing the dashboard simultaneously via a performance testing tool (e.g., JMeter/k6). | Dashboard average response time remains within acceptable limits ($< 2.0$s) with 0% error rates. |

---

### C. Negative & Regression Tests
*These test cases ensure that "making it faster" did not break functionality, data integrity, or cause errors when things go wrong.*

| Test ID | Scenario | Test Steps | Expected Result |
| :--- | :--- | :--- | :--- |
| **NEG-01** | API Failure During Fast Load | 1. Simulate a failed/timed-out response for one of the dashboard's background APIs.<br>2. Load the dashboard. | The dashboard loads the core shell and successful widgets immediately; failed widgets display a graceful error state (e.g., "Failed to load widget") rather than hanging the entire page. |
| **NEG-02** | Aggressive Caching Stale Data | 1. Update a metric on the backend.<br>2. Immediately navigate to the dashboard (relying on cache). | The dashboard displays the updated data (cache invalidation works correctly), preventing stale data from being served in the pursuit of speed. |
| **NEG-03** | Layout Shift (CLS) Check | 1. Run a Lighthouse performance audit on dashboard load. | Cumulative Layout Shift (CLS) score is close to 0 (< 0.1), ensuring elements don't jump around violently as they load faster. |

**My scores (1-5):** coverage=5 correctness=5 priority=1 expected_results=5 relevance=5 executability=3

---

## case-006 (normal)
**Req:** Users can comment on tasks and @mention teammates.

**Expected:** ['comment on task', '@mention teammate', 'comments belong to task, visible to all users', 'comment history viewable like conversation']
**Must not:** ['mention non-member', "edit others' comments", 'comment over max length not truncated/rejected']

As a QA Engineer, I have reviewed the requirement: **"Users can comment on tasks and @mention teammates."**

### 1. Requirements Flaggings (Ambiguities & Underspecified Areas)
Before proceeding with the test plan, the following gaps and edge cases must be clarified by Product/Design:
1. **Mention Mechanism:** How are mentions triggered? (e.g., typing '@' brings up an auto-complete dropdown, or free-typing a username/email?)
2. **Notification Behavior:** Where do mentioned users receive notifications? (e.g., in-app, email, push notifications, Slack integration?)
3. **Permissions:** Who can be @mentioned? (e.g., only project members, workspace members, or anyone with a valid email?)
4. **Rich Text & Formatting:** Do comments support markdown, hyperlinks, attachments, or emojis?
5. **Editing/Deleting:** Can users edit or delete comments containing mentions? Do mentions trigger a *new* notification if edited?
6. **Task Access:** What happens if a user is @mentioned on a task they do not have permission to view? (Does access get granted, or is an error shown?)

---

### 2. Test Plan

#### A. Happy Path Test Cases
1. **TC-HP-01: Post a standard comment**
   * *Action:* Navigate to a task, type plain text in the comment box, and click "Send/Post".
   * *Expected Result:* Comment is successfully posted with the correct timestamp and author avatar.
2. **TC-HP-02: @Mention a teammate successfully (Dropdown)**
   * *Action:* Type '@' in the comment box, select a teammate from the resulting auto-complete dropdown, add text, and post.
   * *Expected Result:* Comment is posted, and the mentioned user's name is highlighted/styled differently (e.g., as a chip or link).
3. **TC-HP-03: Mention multiple teammates**
   * *Action:* Type multiple '@' mentions for different users in a single comment and post.
   * *Expected Result:* All mentioned users are successfully tagged and highlighted.
4. **TC-HP-04: Notification trigger for mentioned user**
   * *Action:* User A @mentions User B in a task comment. Log in as User B.
   * *Expected Result:* User B receives a notification indicating they were mentioned in that specific task. Clicking the notification routes them directly to the task.

#### B. Edge Case Test Cases
1. **TC-EC-01: Mention a user with a common name**
   * *Action:* Type '@John' when multiple users named John exist in the workspace.
   * *Expected Result:* Dropdown displays all matching users with distinguishing details (e.g., email or avatar) so the correct one can be selected.
2. **TC-EC-02: Typing '@' without selecting from the dropdown**
   * *Action:* Type "@NonExistentUser" manually and post the comment without clicking an auto-complete option.
   * *Expected Result:* The text remains plain text, no mention is registered, and no notification is sent.
3. **TC-EC-03: Maximum character limit for comments**
   * *Action:* Paste an extremely long string of text (e.g., > 5,000 characters) including mentions into the comment box.
   * *Expected Result:* System either enforces a character limit with a clear error message or successfully handles/truncates the long comment without crashing.
4. **TC-EC-04: Mentioning a deactivated or deleted user**
   * *Action:* Attempt to @mention a user account that has been deactivated in the workspace.
   * *Expected Result:* The user does not appear in the mention dropdown, or if typed manually, shows an error or treats it as plain text.
5. **TC-EC-05: Rapid clicking/spamming the post button**
   * *Action:* Click the "Post" button multiple times rapidly.
   * *Expected Result:* Only one comment is posted (button is disabled during submission to prevent duplicates).

#### C. Negative Test Cases
1. **TC-NEG-01: Posting an empty comment**
   * *Action:* Leave the comment box completely blank (or containing only whitespace) and click "Post".
   * *Expected Result:* The "Post" button is disabled, or an error/validation message appears stating comments cannot be empty.
2. **TC-NEG-02: Mentioning a user outside the project/workspace**
   * *Action:* Try to @mention a valid user email who is not a member of the current project or workspace (assuming restrictions apply).
   * *Expected Result:* User does not appear in the mention list, or a permission error is displayed upon posting.
3. **TC-NEG-03: Unauthorized task commenting**
   * *Action:* Attempt to comment on a restricted/private task where the user lacks commenting permissions (via API manipulation or UI bypass if applicable).
   * *Expected Result:* The backend rejects the request with a 403 Forbidden error, and no comment is posted.

**My scores (1-5):** coverage=3 correctness=5 priority=1 expected_results=5 relevance=4 executability=5

---

## case-038 (underspecified)
**Req:** The app should work well on mobile.

**Expected:** ['clarify work well, mobile support, iOS/Android']
**Must not:** ['do nothing']

### Requirement Analysis & Flagging

**Requirement:** "The app should work well on mobile."

**Flagged Issues (Underspecified & Ambiguous):**
1. **Lack of Specificity:** "Work well" is entirely subjective. It lacks measurable criteria (e.g., performance thresholds, responsiveness metrics, supported operating systems, or specific screen resolutions).
2. **Platform Ambiguity:** "Mobile" does not specify whether this includes iOS, Android, or mobile web browsers (and which versions/browsers).
3. **Hardware Ambiguity:** It does not define target hardware tiers (e.g., high-end flagships vs. budget/low-end devices).

*Assumption for this test plan:* "Mobile" implies native apps (iOS 15+ / Android 10+) and responsive mobile web (Safari/Chrome) across standard smartphone and tablet form factors.

---

# Test Plan: Mobile Compatibility & Performance

## 1. Objectives
To verify that the application provides a functional, visually appealing, and performant user experience across a variety of mobile devices, operating systems, and network conditions.

## 2. Test Scope
*   **In-Scope:** UI responsiveness, touch interactions, device orientations, performance (load times), OS compatibility, and offline/poor network behavior.
*   **Out-of-Scope:** Desktop web browsers and smartwatches (unless specified later).

---

## 3. Test Cases

### A. Happy Path (Core Functionality & Responsiveness)
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **HP-01** | Open the app on a standard iOS device (e.g., iPhone 14) via Safari/Native App. | App loads successfully, layout aligns with screen boundaries, no horizontal scrolling. |
| **HP-02** | Open the app on a standard Android device (e.g., Samsung Galaxy S23) via Chrome/Native App. | App loads successfully, layout aligns with screen boundaries, no horizontal scrolling. |
| **HP-03** | Perform standard touch interactions (tap, swipe, pinch-to-zoom where applicable) on interactive elements (buttons, carousels). | Elements respond immediately to touch without delay or misfires. |
| **HP-04** | Rotate the device from Portrait to Landscape, and back to Portrait. | UI smoothly rearranges to fit the new orientation without breaking elements or losing state. |

### B. Edge Cases (Boundaries & Variations)
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **ED-01** | Test the app on a small-screen mobile device (e.g., iPhone SE) and a large tablet (e.g., iPad Pro). | UI scales appropriately (responsive design); text remains readable, and buttons are easily tappable (min 44x44px). |
| **ED-02** | Use the app under low-battery mode or device thermal throttling conditions. | App remains functional, though minor performance drops are acceptable. |
| **ED-03** | Receive an incoming phone call or push notification while using the app, then return to the app. | App resumes seamlessly from the exact state it was left in without crashing. |
| **ED-04** | Toggle device system settings between Light Mode and Dark Mode. | App themes adjust correctly according to system preferences (if supported). |

### C. Negative Cases (Poor Conditions & Failures)
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **NC-01** | Use the app on a degraded network connection (Simulated 3G / High Latency). | App displays appropriate loading spinners/skeletons and does not freeze or time out abruptly. |
| **NC-02** | Disconnect internet entirely (Offline mode) while attempting to perform an action requiring data. | App displays a clear, user-friendly offline error message rather than a generic crash screen. |
| **NC-03** | Run the app on an outdated OS version (e.g., iOS 12 or Android 8—if unsupported by requirements). | App either gracefully prevents installation/access with an upgrade prompt or functions without critical layout breaks. |
| **NC-04** | Rapidly tap a submission/action button multiple times in succession. | The app prevents duplicate submissions (e.g., disables button on first tap, shows loading state). |

**My scores (1-5):** coverage=5 correctness=5 priority=1 expected_results=5 relevance=5 executability=3

---

## case-028 (edge)
**Req:** Users can upload an attachment of exactly 25 MB.

**Expected:** ['exactly 25MB uploads without error']
**Must not:** ['error or failure at exactly 25MB']

### 1. Requirements Analysis & Flagging (Underspecification Check)

As a QA Engineer, before writing the test cases, I must flag that the requirement **"Users can upload an attachment of exactly 25 MB"** is **heavily underspecified** and lacks necessary technical clarity. 

**Flags & Questions for Product/Engineering:**
1. **Ambiguity of "MB" (Megabytes vs. Mebibytes):** Does "25 MB" mean $25 \times 10^6$ bytes ($25,000,000$ bytes) or $25 \times 2^{20}$ bytes ($26,214,400$ bytes / ~25 MiB)? This distinction causes frequent upload failures.
2. **Strictness of the constraint:** Does "exactly" mean the system *only* accepts 25 MB files and rejects everything else (including 24.9 MB and 25.1 MB), or does it mean "up to 25 MB" (a maximum limit of 25 MB)? *Assuming standard software behavior, this test plan treats it as a **maximum limit of 25 MB**, but notes the literal interpretation.*
3. **File Types:** Are there format restrictions (e.g., PDF, JPEG, PNG)? 
4. **Error Handling:** What specific error message should be displayed if the limit is exceeded?

---

### 2. Test Plan Overview

* **Objective:** Verify that the file attachment upload functionality correctly enforces the 25 MB file size limit.
* **Scope:** Frontend validation, backend validation, API response handling, and UI error messaging.
* **Test Types:** Functional, Boundary Value Analysis, Negative Testing.

---

### 3. Test Cases

#### **Category 1: Happy Path**
| Test ID | Test Scenario | Expected Result |
| :--- | :--- | :--- |
| **HP-01** | Upload a file that is **exactly 25 MB** (using decimal definition: $25,000,000$ bytes). | File uploads successfully. A success indicator/preview is displayed. |
| **HP-02** | Upload a file that is **exactly 25 MiB** (using binary definition: $26,214,400$ bytes — *assuming binary is the system standard*). | File uploads successfully. |
| **HP-03** | Upload a standard small file (e.g., 2 MB text file / PDF). | File uploads successfully. *(Validates that 25 MB is treated as a ceiling, assuming standard behavior).* |

#### **Category 2: Edge Cases (Boundary Value Analysis)**
| Test ID | Test Scenario | Expected Result |
| :--- | :--- | :--- |
| **ED-01** | Upload a file sized **25 MB + 1 byte** (e.g., $25,000,001$ bytes). | Upload fails. Appropriate error message is displayed (e.g., "File size exceeds the 25 MB limit"). |
| **ED-02** | Upload a file sized **25 MB - 1 byte** (e.g., $24,999,999$ bytes). | File uploads successfully. |
| **ED-03** | Upload a file of **0 KB** (empty file). | System handles gracefully (either accepts or shows a specific "File is empty" validation error). |

#### **Category 3: Negative Cases**
| Test ID | Test Scenario | Expected Result |
| :--- | :--- | :--- |
| **NC-01** | Upload a file significantly larger than the limit (e.g., 50 MB video file). | Upload fails immediately with a clear error message. The UI does not freeze or crash. |
| **NC-02** | Attempt to bypass frontend validation by intercepting the network request (via proxy/DevTools) and uploading a 30 MB file. | Backend validation rejects the file with an appropriate API error response (e.g., `400 Bad Request` or `413 Payload Too Large`). |
| **NC-03** | Upload multiple files simultaneously where each is 25 MB (if multi-file upload is supported). | System correctly applies limits per file or cumulative limits, depending on system design, without crashing. |

**My scores (1-5):** coverage=4 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-003 (normal)
**Req:** A viewer should not be able to edit tasks.

**Expected:** ['viewer can view tasks']
**Must not:** ['viewer enters edit mode', 'viewer changes own access', 'role leaks across projects (viewer here can be admin elsewhere)']

### QA Test Plan: Viewer Task Editing Restriction

**Requirement:** A viewer should not be able to edit tasks.

---

### 1. Flags & Clarifications (Underspecified Requirements)
Before testing, the following ambiguities should be clarified with the Product/UX team, as they impact test implementation:
1. **UI Behavior vs. API Security:** How should the UI reflect this restriction? (e.g., Are edit buttons/icons completely hidden for viewers, or are they visible but disabled/greyed out?)
2. **Error Handling:** If a viewer attempts to bypass the UI and send a direct API request to edit a task, what is the expected response? (e.g., HTTP `403 Forbidden` vs. `401 Unauthorized`).
3. **Partial Edits:** Does "editing" include sub-actions like checking off a task, changing status, adding comments, or only modifying core task details (title, description, due date)? *Assumption for this plan: "Edit" covers any modification to task metadata (title, description, due date, assignee).*

---

### 2. Test Cases

#### **Happy Path / Negative Test Cases (UI)**
*These test cases verify that the standard user interface correctly prevents viewers from initiating edits.*

| Test ID | Scenario | Steps | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-UI-01** | Verify absence of edit controls in task view | 1. Log in as a user with the **Viewer** role.<br>2. Navigate to a project containing tasks.<br>3. Click on a task to open its details/modal. | Edit buttons, pencil icons, and form inputs for task details are either completely hidden or rendered as non-interactive/disabled. |
| **TC-UI-02** | Verify inability to modify task title/description inline | 1. Log in as a **Viewer**.<br>2. Open a task.<br>3. Attempt to click into the task title or description field to type changes. | The fields are not editable (read-only); no cursor appears, or typing has no effect. |
| **TC-UI-03** | Verify drag-and-drop restriction on Kanban board | 1. Log in as a **Viewer**.<br>2. Navigate to a Kanban board view.<br>3. Attempt to drag a task card from one column (e.g., "To Do") to another (e.g., "In Progress"). | The task card cannot be dragged, or snaps back to its original position upon release. An error tooltip may appear. |

#### **Edge Cases**
*These test cases check boundary conditions, role transitions, and UI state consistency.*

| Test ID | Scenario | Steps | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-EDGE-01** | Role downgrade while viewing an active task | 1. Log in as an **Editor** and open a task edit modal.<br>2. In a separate admin session, downgrade this user's role to **Viewer**.<br>3. Attempt to save the changes in the original session. | The backend rejects the save action with a permission error. The UI displays an error message indicating loss of permissions. |
| **TC-EDGE-02** | Simultaneous multi-tab access | 1. Log in as a **Viewer** with a task open in Tab A.<br>2. Use browser developer tools or URL manipulation to try and force a hidden edit mode in Tab B. | Edits are blocked across all sessions/tabs for the Viewer role. |
| **TC-EDGE-03** | Keyboard accessibility shortcuts | 1. Log in as a **Viewer**.<br>2. Navigate to a task using keyboard shortcuts (Tab, Enter).<br>3. Attempt to trigger inline editing using keys like `Enter` or `F2`. | Keyboard navigation skips editable states or treats fields as read-only. |

#### **Negative Test Cases (API / Security)**
*These test cases ensure that security is enforced at the backend level, preventing malicious actors or modified clients from bypassing UI restrictions.*

| Test ID | Scenario | Steps | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-API-01** | Direct PUT/PATCH request to update task | 1. Authenticate as a **Viewer** to obtain a valid auth token.<br>2. Send a `PUT` or `PATCH` request to `/api/tasks/{task_id}` with a modified payload (e.g., changing the task title). | The server responds with an HTTP `403 Forbidden` (or equivalent) status code. The task remains unchanged in the database. |
| **TC-API-02** | Direct POST request to alter task state | 1. Authenticate as a **Viewer**.<br>2. Send an API request meant for editors (e.g., marking complete, changing priority). | The server rejects the request with an HTTP `403 Forbidden` status code. |

**My scores (1-5):** coverage=5 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-048 (normal)
**Req:** Users can choose to receive a daily email digest of notifications instead of instant emails.

**Expected:** ['option daily digest replacing instant, all users']
**Must not:** ['both digest and instant without setup', 'digest without setup']

### QA Test Plan: Daily Email Digest vs. Instant Emails

#### 1. Requirements Analysis & Clarifications (Flags & Underspecified Areas)
Before testing, the following ambiguities in the requirement should be flagged to the Product/Engineering team:
* **Time of Delivery:** *Underspecified.* At what specific time of day will the daily digest be sent? (e.g., midnight UTC, user's local time, 9:00 AM?).
* **Timezone Handling:** *Underspecified.* If based on user local time, how do we handle timezone changes or users who haven't set a timezone?
* **Empty Digests:** *Underspecified.* If a user receives zero notifications in a 24-hour period, do they receive an empty digest email, or is the email suppressed?
* **Batching Window:** *Underspecified.* Exactly what constitutes a "day"? (e.g., rolling 24 hours, or calendar day?).
* **Notification Types:** *Underspecified.* Does "notifications" include all system emails (security alerts, billing, marketing), or strictly in-app notification events? (Usually, critical security/billing emails bypass digests).

---

#### 2. Test Cases

##### A. Happy Path Test Cases
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **HP-01** | User navigates to notification settings and toggles from "Instant" to "Daily Digest". | Setting is successfully saved in the database; UI reflects the current preference. |
| **HP-02** | User with "Daily Digest" enabled triggers multiple notification events throughout the day. | No instant emails are received during the day. |
| **HP-03** | Reaching the scheduled digest time for a user with accumulated notifications. | An email is sent containing a consolidated list of all notifications received since the last digest. |
| **HP-04** | User switches back from "Daily Digest" to "Instant" emails. | Subsequent notifications immediately trigger instant emails. |

---

##### B. Edge Case Test Cases
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **ED-01** | User with "Daily Digest" receives **zero** notifications during the 24-hour window. | *Assuming policy is suppression:* No email is sent. (Adjust if empty emails are required). |
| **ED-02** | User changes preference from "Instant" to "Digest" *while* a notification is actively being triggered. | The system correctly routes the notification to the batching queue rather than sending instantly. |
| **ED-03** | User receives a high volume of notifications (e.g., 100+ in a day) while on "Daily Digest". | The digest email successfully compiles all items without crashing, timing out, or getting clipped by email clients (like Gmail's message clipping limit). |
| **ED-04** | A notification contains rich media or HTML (e.g., avatars, links, markdown). | The digest correctly renders the content for each individual notification item within the email template. |
| **ED-05** | User deletes their account while notifications are pending in their daily digest queue. | Pending notifications are cleared/anonymized; no digest email is sent to the deleted address. |

---

##### C. Negative Test Cases
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **NE-01** | User attempts to select "Daily Digest" while unauthenticated or logged into an unauthorized session. | Action is rejected with a 401/403 error; setting is not changed. |
| **NE-02** | Database connection drops during the cron job execution that sends out the daily digests. | The job fails gracefully, logs the error, and retries without dropping or duplicating notification data. |
| **NE-03** | A notification event occurs for a user whose email address has bounced or is marked as invalid. | The system attempts to queue the digest, but handles the SMTP bounce-back gracefully without causing infinite retry loops. |
| **NE-04** | An API request is sent to update the preference with an invalid payload (e.g., frequency: "hourly" instead of "digest" or "instant"). | The API rejects the request with a 400 Bad Request; database state remains unchanged. |

**My scores (1-5):** coverage=5 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-050 (normal)
**Req:** Users can bulk-select tasks and change their status at once.

**Expected:** ['multi-select and change status of all selected']
**Must not:** ['change other fields via bulk', 'unselected tasks status changed']

As a QA Engineer, I have reviewed the requirement: *"Users can bulk-select tasks and change their status at once."*

### 1. Requirements Clarification & Flags (Underspecified Areas)
Before testing, the following ambiguities should be clarified with Product and UX, as they directly impact test design:
*   **Permissions:** Can any user bulk-update any task, or are there role-based restrictions (e.g., assignees only, project admins)?
*   **Status Transitions:** Are there workflow rules (e.g., you can't jump from "To Do" directly to "Closed" without hitting "In Progress")? Does the bulk action bypass these, or should invalid transitions be blocked/skipped?
*   **Pagination/Cross-Page Selection:** If a user selects 20 tasks on Page 1, can they select "Select all 150 tasks in this view"? 
*   **Error Handling (Partial Success):** If a user selects 10 tasks, but 2 of them encounter an error (e.g., deleted concurrently by another user), does the entire batch fail, or do 8 update while 2 fail?
*   **Notifications & Activity Logs:** Does changing 50 statuses trigger 50 individual emails/notifications, one batch notification, or none?

*Assumption for this test plan:* Standard permissions apply, workflow rules are bypassed for authorized users, selection is limited to the current view/page unless a "Select All" global toggle exists, and partial failures report specific errors per task.

---

### 2. Test Plan Scope

*   **In Scope:** UI selection mechanisms, status dropdown/modal triggers, batch API requests, database updates, UI state refresh, pagination handling, and basic error handling.
*   **Out of Scope:** Performance/load testing under millions of tasks (unless specified), third-party integrations (e.g., Jira webhooks).

---

### 3. Test Cases

#### A. Happy Path Test Cases
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **HP-01** | Select multiple individual tasks using checkboxes and change status to a valid new status. | All selected tasks update to the new status simultaneously. UI reflects the change immediately without a full page reload. |
| **HP-02** | Use the "Select All" master checkbox at the top of the task list and change status. | All tasks currently visible on the page are selected and successfully updated to the new status. |
| **HP-03** | Perform a bulk status change using keyboard shortcuts/accessibility controls. | Tasks are successfully selected and status is updated via keyboard navigation. |
| **HP-04** | Verify success notification banner after a successful bulk update. | A toast/banner appears stating the exact number of tasks updated (e.g., "Successfully updated 5 tasks"). |

#### B. Edge Case Test Cases
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **ED-01** | Select tasks across multiple pages (if cross-page selection is supported) and apply a status change. | All selected tasks across pagination boundaries are updated correctly. |
| **ED-02** | Bulk-update tasks to their *current* status (e.g., changing tasks already marked "In Progress" to "In Progress"). | Action completes successfully without throwing errors; timestamps/history remain logical. |
| **ED-03** | Select the maximum allowed limit of tasks for a single bulk action (e.g., max 100 tasks). | Action processes successfully. (If >100, verify that the UI restricts selection or warns the user). |
| **ED-04** | Perform a bulk status change while filters/sorting are actively applied to the task list. | Only the filtered/visible selected tasks are updated, not hidden tasks matching the criteria (unless global "select all" is intended). |

#### C. Negative / Failure Test Cases
| Test ID | Scenario | Expected Result |
| :--- | :--- | :--- |
| **NE-01** | Attempt a bulk status change with **zero** tasks selected. | The bulk status action menu/button is either disabled, hidden, or clicking it shows a warning ("Please select at least one task"). |
| **NE-02** | User attempts to bulk-update tasks they do not have permission to edit. | The action is blocked, and an appropriate error message is displayed (e.g., "You do not have permission to update one or more selected tasks"). |
| **NE-03** | Network failure occurs midway through submitting the bulk status change request. | The system handles the drop gracefully, shows a network error message, and rolls back or clearly indicates which tasks failed vs. succeeded. |
| **NE-04** | Concurrency conflict: One of the selected tasks is deleted or locked by another user just before the bulk update is executed. | The system handles the conflict gracefully (e.g., updates $N-1$ tasks and displays a warning: "1 task could not be updated because it was modified or deleted"). |

**My scores (1-5):** coverage=5 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-014 (normal)
**Req:** Tasks move through statuses: To Do, In Progress, Done. Done tasks cannot be edited.

**Expected:** ['only 3 statuses in order, applies to subtasks', 'Done not editable, no comments', 'Done can move back to In Progress, edit re-enabled']
**Must not:** ['other statuses exist', 'Done editable']

### 1. Requirements Analysis & Clarification (Flags)

Before defining the test cases, the following ambiguities and potential edge cases in the requirement must be flagged for product/engineering clarification:

*   **Underspecified - Reopening Tasks:** Can a task move backward (e.g., from *Done* to *In Progress* or *To Do*)? If a task is reopened, does it become editable again?
*   **Underspecified - Partial Edits:** What constitutes "editing"? Does this apply to all fields (title, description, attachments, comments), or just core task details? Can a user still add a comment to a *Done* task?
*   **Underspecified - User Roles:** Do all users (e.g., standard users vs. admins/managers) face the restriction of not editing *Done* tasks, or do admins have override capabilities?
*   **Underspecified - Bulk Actions:** What happens if a user selects a mix of *In Progress* and *Done* tasks and attempts a bulk edit or a bulk status change?

---

### 2. Test Plan

#### A. Scope
*   **In Scope:** 
    *   Forward status transitions (To Do $\rightarrow$ In Progress $\rightarrow$ Done).
    *   Restriction enforcement on editing tasks in the *Done* status.
*   **Out of Scope:** 
    *   Backward status transitions (unless clarified).
    *   Performance and load testing of the status change workflow.

#### B. Test Categories
1.  **Happy Path:** Standard forward movement through the workflow and successful edits in editable states.
2.  **Edge Cases:** Boundary conditions regarding UI states, permissions, and rapid transitions.
3.  **Negative Cases:** Unauthorized attempts to edit *Done* tasks or perform illegal actions.

---

### 3. Test Cases

| Test ID | Test Scenario / Description | Expected Result | Category |
| :--- | :--- | :--- | :--- |
| **TC-HP-01** | Create a new task. Verify initial status. | Task is created successfully with the status set to **To Do**. | Happy Path |
| **TC-HP-02** | Edit details (Title, Description) of a **To Do** task and save. | Edits are saved successfully. | Happy Path |
| **TC-HP-03** | Transition a task from **To Do** to **In Progress**. | Status updates successfully to **In Progress**. | Happy Path |
| **TC-HP-04** | Edit details of an **In Progress** task and save. | Edits are saved successfully. | Happy Path |
| **TC-HP-05** | Transition a task from **In Progress** to **Done**. | Status updates successfully to **Done**. | Happy Path |
| **TC-NEG-01** | Attempt to edit the Title/Description of a task in the **Done** status via the UI. | Edit controls (input fields, buttons) are either disabled, hidden, or saving is blocked with an error message (e.g., "Done tasks cannot be edited"). | Negative Case |
| **TC-NEG-02** | Attempt to bypass UI restrictions by sending a direct API request to update the text/fields of a **Done** task. | The API rejects the request with a `400 Bad Request` or `403 Forbidden` status code, and the database remains unchanged. | Negative Case |
| **TC-NEG-03** | Attempt to delete or remove required fields (e.g., attachments) from a **Done** task. | Action is blocked; system prevents modification of the *Done* task. | Negative Case |
| **TC-EDG-01** | Rapidly click the transition button from **In Progress** to **Done** multiple times. | The task transitions to **Done** exactly once without creating duplicate states or throwing unhandled exceptions. | Edge Case |
| **TC-EDG-02** | View a **Done** task while another user/tab attempts to edit it simultaneously. | The editing user is blocked from saving, and a notification is displayed indicating the task is now *Done* and uneditable. | Edge Case |
| **TC-EDG-03** | Check UI elements for a **Done** task (e.g., form fields, dropdowns). | All editable fields are rendered as read-only/disabled text. | Edge Case |

**My scores (1-5):** coverage=4 correctness=5 priority=4 expected_results=5 relevance=5 executability=4

---

## case-045 (normal)
**Req:** A task can be blocked by another task; blocked tasks show a badge.

**Expected:** ['blocked status with badge', 'unblock removes badge', 'blocked independent of priority/status']
**Must not:** ['cannot mark blocked/unblocked', 'blocked without badge', 'unblocked with badge']

As a QA Engineer, here is the Test Plan for the given requirement.

---

### 1. Flagging Underspecified Requirements & Ambiguities
Before diving into test cases, the following ambiguities in the requirement should be clarified with the Product Manager/UX:
1. **Recursion/Chaining:** Can a task be blocked by a task that is *itself* blocked? (e.g., Task A blocks Task B, and Task B blocks Task C). Is there a depth limit?
2. **Circular Dependencies:** What happens if a user tries to block Task A with Task B, when Task B is already blocked by Task A? (System should prevent circular blocking).
3. **Badge UI/UX:** What does the badge look like? Does it display text (e.g., "Blocked", "Blocked by Task #123"), or is it just an icon? Is it clickable?
4. **Permissions/Behavior:** Can a blocked task be marked as "Done"? Does blocking a task restrict its status changes, or is the badge purely informational? 
5. **Unblocking:** What happens to the badge when the blocking task is completed or deleted? Does the badge disappear instantly?

---

### 2. Test Scope
* **In Scope:** 
  * Establishing a "blocked-by" relationship between tasks.
  * Visual representation (badge) on blocked tasks across relevant views (e.g., List, Kanban, Detail view).
  * Real-time UI updates when blocking states change.
* **Out of Scope:** 
  * Notification systems (emails/push notifications triggered by blocking).
  * Third-party integrations (e.g., Jira/Asana dependency syncs unless specified).

---

### 3. Test Cases

#### A. Happy Path Test Cases
| ID | Test Scenario | Expected Result |
| :--- | :--- | :--- |
| **HP-01** | Block a task using another existing task. | The target task successfully registers the dependency, and a "Blocked" badge appears on it. |
| **HP-02** | View blocked tasks in the List/Board view. | The badge is clearly visible next to the title or within the card of all blocked tasks. |
| **HP-03** | Resolve/Complete the blocking task. | Once the blocker is marked as "Done", the badge on the dependent task is automatically removed. |
| **HP-04** | Remove the blocking relationship manually. | If the user unlinks the blocker, the badge disappears immediately. |

#### B. Edge Case Test Cases
| ID | Test Scenario | Expected Result |
| :--- | :--- | :--- |
| **ED-01** | A task is blocked by multiple tasks. | The badge reflects the status (e.g., "Blocked (2)" or generic badge), and hovering/clicking shows details of all blockers. *(Depends on UI spec)* |
| **ED-02** | Block a task with a task that is already completed. | *Clarification needed:* System should either prevent blocking with a completed task, or allow it but immediately unblock/show as resolved. |
| **ED-03** | Delete a blocking task entirely. | The dependent task loses its blocked status, and the badge disappears. |
| **ED-04** | Rapid toggling of task blocking status. | The UI handles rapid API requests gracefully without getting stuck in a loading state or showing desynced badges. |

#### C. Negative Test Cases
| ID | Test Scenario | Expected Result |
| :--- | :--- | :--- |
| **NC-01** | Attempt to create a circular dependency (Task A blocks Task B, try to make Task B block Task A). | The system prevents the action and displays an appropriate error message (e.g., "Circular dependencies are not allowed"). |
| **NC-02** | Attempt to block a task with itself (Task A blocks Task A). | The system prevents the action and displays an error message. |
| **NC-03** | Network failure while attempting to apply a block. | The UI rolls back the optimistic update, shows a toast error ("Failed to update task dependency"), and no badge is shown. |

**My scores (1-5):** coverage=4 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

## case-033 (edge)
**Req:** Two projects can have the same name.

**Expected:** ['different users can reuse name', 'prompt duplicate name for same user second project']
**Must not:** ['same user creates second project with duplicate name silently']

### 1. Constraint & Underspecification Flag

*   **Underspecification / Ambiguity Flag:** The requirement states that "Two projects can have the same name," but it fails to define the **scope of uniqueness**. 
    *   *Questions to clarify with Product/UX:* 
        *   Can the exact same user create two projects with the same name?
        *   Can two *different* users (in the same organization/workspace, or globally) have projects with the same name?
        *   How does the UI/system distinguish between them (e.g., Project IDs, creation dates, unique URLs, or workspace separation)?
    *   *Assumption for this test plan:* The system allows duplicate names within the same user's workspace, and distinction is handled via unique identifiers (e.g., ID or URL).

---

### 2. Test Plan Overview

*   **Objective:** Verify that the system successfully allows the creation, editing, and management of multiple projects with identical names without data corruption, overwrites, or UI confusion.
*   **Test Types:** Functional, UI/UX, Data Integrity, API Testing.

---

### 3. Test Cases

#### Happy Path
| Test ID | Scenario | Preconditions | Steps | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **HP-01** | Create two projects with the exact same name. | User is logged in and is on the Projects dashboard. | 1. Create a new project named "Website Redesign".<br>2. Save/Create.<br>3. Create another new project named "Website Redesign".<br>4. Save/Create. | Both projects are successfully created and appear in the project list with the name "Website Redesign". |
| **HP-02** | Perform actions on a specific project when duplicate names exist. | Two projects named "Alpha" exist. | 1. Open the first project "Alpha" and add a task.<br>2. Open the second project "Alpha" and verify tasks. | Actions only affect the targeted project. The first project has the new task; the second project remains unchanged. |
| **HP-03** | Delete one project when multiple projects share the same name. | Two projects named "Beta" exist. | 1. Delete the first project "Beta".<br>2. Check the project dashboard. | Only the targeted project is deleted. The second project "Beta" remains intact and accessible. |

#### Edge Cases
| Test ID | Scenario | Preconditions | Steps | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **ED-01** | Create multiple projects with names differing only by case (case-sensitivity check). | User is on the Projects dashboard. | 1. Create a project named "ProjectX".<br>2. Create a project named "projectx". | Both projects are created successfully (assuming the system is case-sensitive, or handled per product specs). |
| **ED-02** | Create multiple projects with identical names containing leading/trailing spaces. | User is on the Projects dashboard. | 1. Create a project named "Gamma".<br>2. Create a project named " Gamma " (with spaces). | System should either trim and flag as duplicate (if names must be strictly unique) or accept them as distinct based on strings. *Standard behavior:* Trim whitespace, but since duplicates are allowed, both should be accepted. |
| **ED-03** | Maximum limit of projects with the exact same name. | User is on the Projects dashboard. | 1. Create $N$ projects (e.g., 5 or 10) all named "Test". | All $N$ projects are created successfully without performance degradation or database constraint violations. |
| **ED-04** | Rename Project A to match the exact name of existing Project B. | Project "Delta" and Project "Epsilon" exist. | 1. Edit Project "Epsilon".<br>2. Change its name to "Delta".<br>3. Save. | The rename is successful. There are now two projects named "Delta". |

#### Negative Cases
| Test ID | Scenario | Preconditions | Steps | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **NEG-01** | Verify backend/API allows duplicate project names via direct payload. | API testing tool (e.g., Postman) is configured. | 1. Send a POST request to create Project A with name "Omega".<br>2. Send a second POST request to create Project B with name "Omega" under the same user/workspace. | API returns a `201 Created` (or `200 OK`) status code, confirming the backend supports duplicate names alongside unique IDs. |
| **NEG-02** | Ensure duplicate names do not cause database integrity or primary key violations. | Database access available. | 1. Create duplicate projects via UI.<br>2. Inspect the database table (`projects`). | Records have unique Primary Keys (UUID/Auto-increment ID) despite having identical values in the `name` column. No crash or 500 Internal Server Error occurs. |

**My scores (1-5):** coverage=5 correctness=3 priority=1 expected_results=5 relevance=5 executability=3

---

## case-037 (underspecified)
**Req:** Add reporting for managers.

**Expected:** ['clarify what reporting and manager role mean']
**Must not:** ['send dashboard snapshot daily to all members']

**Role:** QA Engineer  
**Subject:** Test Plan - Manager Reporting Requirement  

---

### 1. Requirements Analysis & Clarification (Flagging Underspecified Areas)
Before proceeding with test design, the following ambiguities and missing details in the requirement ("Add reporting for managers") must be flagged. In a real-world scenario, I would request clarification from the Product Manager:

*   **Definition of "Manager":** How is a "manager" role defined in the system? Is it based on organizational hierarchy (users who have direct reports), a specific RBAC (Role-Based Access Control) permission, or both?
*   **Scope of Data:** What data should managers be able to report on? (e.g., team performance, time tracking, expenses, project status, or all of the above?)
*   **Report Formats:** What formats are required? (e.g., UI dashboard, CSV export, PDF, scheduled email reports?)
*   **Data Restrictions:** Can a manager only see data for their *direct* reports, or does it include indirect reports (skip-level)? What if an employee changes managers mid-reporting cycle?
*   **Performance/Scale:** Are there limitations on date ranges or data volume to prevent performance degradation on large teams?

*Assumption for this test plan:* The requirement implies a web-based dashboard where managers can view aggregated and individual metrics for their direct reports, with an option to export data to CSV.

---

### 2. Test Plan Scope

*   **In-Scope:**
    *   Manager role-based access control (authentication & authorization).
    *   Data accuracy and aggregation in reports.
    *   UI/UX responsiveness and usability of the reporting interface.
    *   Export functionality (CSV).
    *   Edge cases regarding team structures and data boundaries.
    *   Negative security tests (unauthorized access attempts).

*   **Out-of-Scope:**
    *   Backend database migration scripts (assumed tested via DB unit tests).
    *   System performance under extreme load (unless specific SLAs are provided).

---

### 3. Test Cases

#### A. Happy Path Test Cases
1.  **TC-HP-01: Manager Access to Dashboard**
    *   **Description:** Verify that a user with the "Manager" role can successfully navigate to the new "Reports" section from the main navigation menu.
    *   **Expected Result:** The reporting dashboard loads successfully, displaying available report types.
2.  **TC-HP-02: View Direct Reports Data**
    *   **Description:** Log in as a manager who has 3 active direct reports. View the team performance report for the current month.
    *   **Expected Result:** Data for all 3 direct reports is accurately displayed, matching the database records.
3.  **TC-HP-03: Date Range Filtering**
    *   **Description:** Apply a custom date filter (e.g., Last Quarter) on the manager report dashboard.
    *   **Expected Result:** The report dynamically updates to display data strictly within the selected date range.
4.  **TC-HP-04: Export Report to CSV**
    *   **Description:** Click the "Export to CSV" button on a generated manager report.
    *   **Expected Result:** A CSV file is downloaded containing the exact data currently displayed on the screen, with correct column headers and formatting.

#### B. Edge Case Test Cases
1.  **TC-ED-01: Manager with No Direct Reports**
    *   **Description:** Log in as a user with the "Manager" role who currently has 0 direct reports assigned.
    *   **Expected Result:** The dashboard loads without errors and displays a user-friendly empty state message (e.g., "No team members assigned to report on").
2.  **TC-ED-02: Manager with Large Team (Pagination/Load)**
    *   **Description:** Log in as a manager with 100+ direct reports.
    *   **Expected Result:** The report loads within acceptable performance thresholds (e.g., < 3 seconds) using pagination or infinite scroll without UI freezing.
3.  **TC-ED-03: Employee Transfer Mid-Period**
    *   **Description:** Test a scenario where an employee was transferred from Manager A to Manager B on the 15th of the month. Generate a monthly report for Manager B.
    *   **Expected Result:** Clarify business logic—does Manager B see data from the 15th onward, or the whole month? (Verify system behaves as per defined business logic).
4.  **TC-ED-04: Special Characters in Employee Data**
    *   **Description:** Generate a report for a team containing employees with special characters in their names (e.g., accented characters, non-Latin scripts, or symbols).
    *   **Expected Result:** Names render correctly in the UI and do not break the CSV export encoding (UTF-8).

#### C. Negative Test Cases
1.  **TC-NEG-01: Unauthorized Access by Standard Employee**
    *   **Description:** Log in as a standard employee (non-manager) and attempt to access the manager reporting URL directly via the browser address bar.
    *   **Expected Result:** Access is denied (HTTP 403 Forbidden or redirected to a 404/Home page with an error message).
2.  **TC-NEG-02: Horizontal Privilege Escalation (Accessing Other Teams)**
    *   **Description:** Log in as Manager A and attempt to modify the API request URL or query parameter to access data belonging to Manager B’s team.
    *   **Expected Result:** The system blocks the request and returns an unauthorized error; no data for Manager B's team is exposed.
3.  **TC-NEG-03: Invalid Date Range Input**
    *   **Description:** Enter an "End Date" that occurs *before* the "Start Date" in the report filter.
    *   **Expected Result:** The system prevents the search, displays a clear validation error message, and does not execute a blank/erroneous query.
4.  **TC-NEG-04: API Request with Expired/Invalid Session**
    *   **Description:** Attempt to fetch report data via API while the user session has timed out or been revoked.
    *   **Expected Result:** The system returns an HTTP 401 Unauthorized response and prompts the user to log in again.

**My scores (1-5):** coverage=4 correctness=4 priority=1 expected_results=5 relevance=4 executability=3

---

## case-047 (normal)
**Req:** The calendar view shows tasks on their due dates.

**Expected:** ['calendar view by due date', 'based on user timezone']
**Must not:** []

### **QA Test Plan: Calendar View Task Display**

#### **1. Requirement Flag / Clarification**
*The requirement is currently **underspecified** regarding timezone handling, recurring tasks, and all-day vs. time-specific tasks. The following assumptions are made for this test plan: tasks have a specific date (and optionally a time), timezones default to the user's local system time, and tasks are displayed on the exact calendar date matching their due date.*

---

#### **2. Test Scope**
*   **Happy Path:** Verify that tasks appear correctly on their assigned due dates across different calendar views (Month, Week, Day).
*   **Edge Cases:** Verify behavior around date boundaries, leap years, timezone shifts, and long task titles.
*   **Negative Cases:** Verify that tasks do *not* appear on incorrect dates and that tasks without due dates are handled gracefully.

---

#### **3. Test Cases**

| Test ID | Type | Test Scenario / Description | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-HP-01** | Happy Path | View a task with a single due date (e.g., Nov 15, 2023) in the **Month** view. | The task is visible inside the box for November 15, 2023. |
| **TC-HP-02** | Happy Path | View a task with a single due date in the **Week** view. | The task is visible under the specific day column for the due date. |
| **TC-HP-03** | Happy Path | View a task with a single due date in the **Day** view. | The task is visible when navigating to that specific due date. |
| **TC-HP-04** | Happy Path | Complete a task that is displayed on the calendar. | The task updates its visual state (e.g., strikethrough, checkmark) on the calendar view immediately. |
| **TC-EC-01** | Edge Case | View a task due on the last day of a month with 30 days vs. 31 days (e.g., April 30 vs. May 1). | The task appears strictly on the correct date without spilling over. |
| **TC-EC-02** | Edge Case | View a task due on February 29th during a leap year vs. a non-leap year. | Leap year: Task appears on Feb 29. Non-leap year: Task defaults to Feb 28 or Mar 1 (per system logic) or shows an error. |
| **TC-EC-03** | Edge Case | View multiple tasks (e.g., 10+ tasks) due on the very same date in Month view. | All tasks are accessible, either via a "Show More" expandable link or a scrollable day cell. |
| **TC-EC-04** | Edge Case | Create a task with a due date near midnight (e.g., 23:59 vs. 00:01) in a timezone ahead of UTC. | The task maps to the correct calendar date based on the user's local timezone, not UTC. |
| **TC-EC-05** | Edge Case | View a task with an extremely long title on a specific calendar date. | The title wraps, truncates with ellipsis, or adjusts without breaking the calendar UI layout. |
| **TC-NC-01** | Negative | View the calendar for a date where **no** tasks are scheduled (e.g., tomorrow). | The date cell/column is empty; no phantom tasks appear. |
| **TC-NC-02** | Negative | Create a task with **no due date** assigned. | The task does *not* appear anywhere on the calendar view (or appears in an unscheduled backlog, if applicable). |
| **TC-NC-03** | Negative | Change a task's due date from Date A to Date B, then view Date A. | The task is removed from Date A and now exclusively appears on Date B. |
| **TC-NC-04** | Negative | Input an invalid date format (e.g., `2023-02-31`) via API or UI bypass, then open the calendar. | The system gracefully handles the invalid date (rejects creation or flags an error) and does not crash the calendar view. |

**My scores (1-5):** coverage=5 correctness=5 priority=1 expected_results=5 relevance=5 executability=5

---

