# Figma handoff specification

The source repository contains the implemented React and Flutter interfaces. A shareable Figma file/prototype still needs to be created in a Figma workspace; this document is the handoff so the visual system can be recreated consistently.

## Product direction

PeopleFlow should feel calm, human and operationally clear. Prefer generous whitespace, quiet borders, rounded cards, clear status labels and short action paths. Avoid dense HR tables, loud gradients and oversized dashboards.

## Design tokens

| Token | Value | Usage |
|---|---|---|
| Canvas | `#F6F8F6` | Employee web page background |
| Surface | `#FFFFFF` | Cards, dialogs and panels |
| Primary | `#236E50` | Primary actions and brand |
| Primary soft | `#E8F3EB` | Selected pills and subtle highlights |
| Text | `#233329` | Main text |
| Muted | `#829087` | Secondary labels |
| Border | `#E5ECE6` | Dividers and input outlines |
| Warning | `#B77936` | Pending state |
| Danger | `#B45140` | Rejected/error state |
| Mobile canvas | `#101714` | Flutter app background |
| Mobile surface | `#1B2922` | Mobile cards |

Use Manrope or a similar readable geometric sans-serif. Use a compact 10–12 px scale for labels and 14–16 px for normal content. Keep page titles around 24–30 px.

## Desktop frame set

Create a 1440 × 1000 desktop frame with a 236 px sidebar, a 72 px top bar and a flexible content region. Add responsive 1024 px and 390 px variants.

1. **Employee sign in** — centered card, work email, password, one primary action.
2. **Overview** — welcome line, compact KPI cards, attendance summary and pending requests.
3. **People** — searchable directory, department/role filters and Add Employee dialog.
4. **Attendance** — check-in card, attendance history table and team scope for managers/HR.
5. **Time off** — capsule status filters, request cards and a short request dialog.
6. **Permissions** — request type, date/time and reason; review actions for authorized managers.
7. **Wellness** — goal progress cards, metric logging and HR goal assignment.
8. **Recognition** — configured award rules, tiers and personal award history.

## Super Admin frame set

Use the same typography and neutral surfaces with a distinct platform-admin label.

1. Platform admin sign in.
2. Overview with live workspace totals.
3. Companies table with search and status filters.
4. Create company dialog, including the first company administrator.
5. Company status change confirmation.

## Mobile frame set

Create 390 × 844 frames for sign in, Home, Attendance, Requests, Wellness and Recognition. Use the dark palette, bottom navigation and large touch targets. Use compact cards and avoid desktop-style tables.

## Component library

- Primary, secondary and text buttons.
- Capsule filter with selected/unselected states.
- Status pill: pending, approved, rejected, active and suspended.
- Stat card, person row, request row and metric/goal card.
- Form field with label, hint and validation state.
- Modal/dialog with title, concise description, cancel and primary action.
- Empty, loading and error states.

## Prototype interactions

Connect sign in to Overview; sidebar and bottom navigation between sections; Add Employee to its dialog; Time Off/Permissions to request dialogs; manager request cards to approve/decline states; Wellness to metric logging and goal assignment; Super Admin Companies to onboarding and status update states.

Use realistic but clearly marked sample content in the prototype. Do not present prototype sample data as live company data.
