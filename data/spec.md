TaskFlow Product Spec v1
Roles (per project; role does not leak across projects)
Owner: change member roles (only owner), delete project (soft delete to trash, retained 30 days, then hard delete), un-archive.
Admin: invite members by email, export task list to CSV, un-archive.
Member: create/edit tasks, comment, @mention, upload attachments.
Viewer: view only; edit controls disabled with tooltip "Function not available for viewer"; cannot edit tasks, upload, duplicate, or bulk-select; server returns 403 on write attempts. Can see assigned tasks incl. viewer-role projects.
Leaving team: lose access to all projects incl. view. Removed member: cannot be assigned or @mentioned; past mentions preserved.
Feature: Create project
'Create project' button top-left opens modal asking project name (mandatory, max 100 characters). Anyone can create; creator becomes owner. Ownership transfer is a separate settings flow.
Duplicate name allowed with dismissible warning (does not block); different users may reuse freely.
Template creation is out of scope for v1.
Feature: Delete / archive project
Only owner deletes; confirmation modal; everything in project deleted with it; soft delete to trash 30 days. Cancel/ESC/backdrop must not delete.
Archived = read-only, viewable by past members, no edits; un-archive restores edit, admin/owner only.
Feature: Invite members
Admin invites by email; invited user joins as Member; expired link shows expired message; if project archived while invite pending, invitee is told project is archived and no longer adding members; email validated (standard format, invalid blocked inline); existing member cannot be re-invited; do not invite existing users.
Expires after 24h*7 exactly; invalid after. Resend allowed while neither accepted nor declined; second pending invite allowed, third blocked with error. Admin can revoke pending; revoked link invalid immediately, new invite may be sent at once.
Feature: Tasks
Statuses exactly To Do, In Progress, Done, in order, incl. subtasks. Done not editable, no comments, never overdue; Done can move back to In Progress, edit re-enabled.
Assign: project members assign/self-assign to project members only; assignee notified; timezone local to user, due instant same for all, past-date judged by assignee timezone; team incl. viewers can see assignee.
Subtasks: one layer only, exactly one parent, own metadata (status/description/comments/assignee), max 20 per parent, copy/move allowed. Delete task with subtasks/attachments prompts confirm; retrieval via trash.
Duplicate: new task same fields incl. subtasks; viewer cannot.
Priority field Low/Medium/High optional, changeable; sort both directions. (Task priority != test-case priority.)
Labels: multiple per task, project-scoped, shared; filter one/multiple; per-user filter view.
Blocked-by badge; unblock removes; independent of priority/status.
Checklist: check/uncheck, empty/single allowed, max 50 items.
Repeat weekly same weekday; status resets To Do, due date resets, other fields unaffected.
Bulk-select changes status only; unselected unchanged; viewer bulk-select disabled.
Activity log who/what/when, retention 12 months.
Dashboard counts by status, update on every transition, project-scoped. Calendar view by due date, user timezone. Cross-project assigned view: pagination honors page setting, archived viewable not editable, sort/filter view-only, removed member loses view access.
Feature: Comments & notifications
Comment + @mention project members incl. viewers; mention list shows project members; typing non-member stays plain text. Rich text allowed. Cannot edit others' comments; edit own within 15 minutes (14:59 ok, after 15:00 denied). Edit/delete notified.
Notify owner on others' comments, never own. Mention notification in-app/email per user setting.
Overdue reminder to assignee at due instant; no assignee -> notify admin; Done never reminded.
Daily digest replaces instant when chosen; never both without setup.
Feature: Attachments
<=25MB/file, exactly 25MB ok, over blocked with error; count limit 10 by default, owner-modifiable; total <=250MB. Allowed types pdf/docx/xlsx/pptx/txt/md/png/jpg/gif/zip; executables blocked. Upload progress bar + cancel in modal; assignee can remove; failure shows error. Viewer cannot upload.
Feature: Search & filter
Search title keywords only; wildcard allowed, case-sensitive, substring ok; empty search ignored.
Filter multi-select, combined AND, dropdown selectable (no invalid input), unassigned filterable, deleted assignees shown, empty result shows no-result message.
Underspecified (clarify, do not invent)
Dark mode; dashboard load target; important updates definition; manager reporting; mobile platforms. Conflict cases (archived typo-fix, admin promotes admin, Done due-date edit, former-member read access, 100MB recordings, viewer duplicate) are intentionally unresolved: plans must flag, not silently follow.
Test plan standard
Happy/Edge/Negative, >=8 cases, each ID+Scenario+Expected Result+Priority, no invented numbers/rules, flag underspecified/conflicts first, no duplicates, all relevant.
Test case priority (test selection)
P0 must pass for release (core flow, permission/security, data loss); P1 important edge/negative, run in regression; P2 nice-to-have, first to cut. Release gate: P0 100% pass.