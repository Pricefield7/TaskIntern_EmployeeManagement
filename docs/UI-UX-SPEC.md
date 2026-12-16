# UI/UX Specification

## Design principles
- Calm, uncluttered enterprise SaaS visual language.
- Light management portal with warm off-white canvas, white surfaces, dark ink text and one restrained teal/indigo accent.
- Wellness mobile experience may use a dark theme inspired by the supplied reference screenshots (assignment PDF pages 9–10).
- Capsule tabs for status filters, date ranges and secondary navigation; do not use capsules for every control.
- Use a persistent left navigation on desktop, compact drawer on tablet and bottom navigation for employee mobile.
- Prioritize one obvious primary action per screen.
- Use consistent spacing, typography, icon sizing, card radii and focus states.

## Applications and screen inventory

### Employee mobile app
1. Sign in / invitation acceptance / password reset.
2. Home dashboard: today's attendance, check-in/out action, leave balance, wellness summary, announcements.
3. Attendance: current shift state, check-in/out, daily and historical records, working-hour totals.
4. Leave: balance by leave type, policy summary, apply form, request history, cancellation for eligible pending requests.
5. Permissions: late arrival, early departure and short absence request form; status and approval history.
6. Wellness: steps, sleep, water, meals, workouts, completion rings, score and manual/automatic source labels.
7. Goals: daily/weekly targets, progress and history.
8. Challenges: challenge detail, day-by-day tasks, participation and leaderboard.
9. Awards: Silver, Gold, Diamond and custom tiers; points, streaks, award history and shareable card.
10. Notifications, profile, company details and settings.

### Employee / Manager / HR web portal
1. Authentication and role-aware landing page.
2. Overview dashboard with attendance, pending requests, headcount and wellness summaries.
3. People directory with search, filters, employee profile, department, designation, manager and access controls.
4. Attendance records with date/department/status filters, missing attendance, working hours and monthly report.
5. Time off: request queue, request detail, approve/reject with reason, leave balances, holidays and policy configuration.
6. Permissions: request queue, approval history and manager/HR decision flow.
7. Wellness goals: company, department and individual assignment; metric, target, period and effective dates.
8. Wellness analytics: participation, trends, challenge results and aggregated team performance.
9. Recognition: award tiers, eligibility/scoring rules, evaluation period, auto/manual distribution and award history.
10. Reports: attendance, leave, wellness and awards with export controls.
11. Announcements and notifications.
12. Settings: company profile, departments, designations, roles and policies.

### Super Admin portal
1. Separate secure sign-in.
2. Platform overview: company count, employee count, plan distribution and platform activity.
3. Company directory: search, filters, status, plan, employee count and onboarding date.
4. Company onboarding wizard: company details, initial company admin, default policies and invitation.
5. Company detail: status, plan, employee count, feature access and activity.
6. Subscription plan and feature access management.
7. Global wellness and award templates.
8. Support/account status.
9. Audit log with actor, action, target, timestamp and metadata.

## Core user flows

### Attendance
Employee opens Home → taps Check in → API validates today's attendance state → success confirmation and active-shift timer. At end of shift, employee taps Check out → API records time → working hours are calculated. Duplicate check-ins and check-outs without an active check-in are rejected.

### Leave
Employee opens Time off → selects leave type and date range → enters reason → submits. Manager/HR sees request in queue → opens detail → approves or rejects with optional/required decision note → employee sees updated status and balance. Pending requests may be cancelled by the employee.

### Permission
Employee selects late arrival, early departure or short absence → selects date/time and reason → submits → manager/HR reviews → decision and approval history are visible to employee.

### Wellness goals
Authorized HR/admin opens Wellness Goals → selects metric → defines target and period → assigns to company, department or employee → saves. Mobile app fetches active definitions from API and renders targets without requiring an app update.

### Awards
Admin configures tier, eligibility, score threshold and evaluation period → scheduled evaluator finds eligible employees → unique award issuance is created with source/rule reference → employee sees award and history. Manual awards use the same duplicate checks and history.

### Company onboarding
Super Admin opens Companies → Add company → enters company and admin details → selects plan/features → configures default attendance, leave and wellness policies → creates company and initial admin → sends invitation → company becomes active.

## Reusable components
- App shell, sidebar, mobile bottom navigation, page header and breadcrumbs.
- Capsule tabs, segmented filters, date range picker and search field.
- Stat card, progress ring, chart card, data table and pagination.
- Status badge, avatar, employee row, empty state and skeleton loader.
- Form field, select, date picker, time picker, textarea and confirmation dialog.
- Toast, inline validation, error panel and permission-denied state.

## Interaction states
Every important form and data view must support loading, empty, success, error and disabled states. Destructive actions require confirmation. Mutations show a success or failure message. Tables provide useful empty states and preserve filters while paging.

## Responsive behavior
- Desktop: full sidebar and multi-column dashboards.
- Tablet: collapsible sidebar and reduced card columns.
- Mobile web: drawer navigation, stacked cards, horizontally scrollable capsule filters and responsive tables that become compact lists.
- Employee mobile: touch-friendly controls, bottom navigation and accessible tap targets.

## Accessibility
Use semantic headings and labels, keyboard-operable controls, visible focus states, sufficient contrast, descriptive icon labels and form errors associated with their fields.

## Reference alignment
The supplied assignment PDF's page 9 shows a dark wellness dashboard, challenge progress, metrics, rankings and goals. Page 10 shows a multi-day challenge calendar with a daily task and reward. The wellness mobile design should retain these concepts while simplifying density and clearly labeling manual versus automatically measured metrics.

## Figma deliverable
The assignment requests a shareable Figma file and clickable prototype. This repository specification defines the screen inventory, visual system and flows; a Figma link must be created in a Figma workspace and cannot be truthfully claimed from repository code alone.