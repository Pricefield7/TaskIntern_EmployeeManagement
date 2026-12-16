# Architecture

## System boundaries
- Employee/HR React application: company-scoped workspace with employee, manager, HR and company-admin capabilities.
- Super Admin React application: separate privileged interface for platform-level company and plan administration.
- Flutter employee app: employee-facing attendance, requests, wellness and recognition.
- FastAPI: single API boundary enforcing authentication, authorization, validation and tenant scope.
- PostgreSQL: persistent storage for tenant-owned records and platform-level records.

## Backend layering
API router → Pydantic schema validation → service (business rules) → repository (database access) → SQLAlchemy model.
Routers must not contain business logic. Services must not issue ad-hoc database queries; repositories own persistence.

## Tenant isolation
Every tenant-owned table includes company_id directly or through a parent relation. Authenticated company membership determines tenant scope. Repository queries must always include the authenticated company scope. Client-provided company_id is never sufficient authorization. Super Admin endpoints are separate and explicitly authorized. Tests must attempt cross-company reads and writes.

## Roles
- employee: own profile, attendance, requests, wellness and awards.
- manager: team visibility and assigned approvals.
- hr: company-wide people operations, approvals, reports and policy configuration.
- company_admin: company configuration, user access and HR capabilities.
- super_admin: platform-wide company, plan, feature and global-template administration.

## Security baseline
- Argon2id password hashing.
- Short-lived JWT access tokens and rotating refresh tokens.
- Refresh-token revocation on logout and credential/security events.
- Pydantic request validation and consistent error responses.
- Rate limiting for authentication and sensitive endpoints.
- Audit records for sensitive administrative actions.
- Secrets only in environment variables / deployment secret stores.
- CORS allowlist and HTTPS in production.

## Data domains
Companies, company memberships, users, departments, designations, attendance records, leave types/balances/requests, holidays, permission requests and decisions, wellness metric definitions, goal assignments, metric entries, challenges, challenge participation, award tiers/rules/issuances, announcements, notifications, subscription plans, feature flags and audit events.

## Core invariants
- One open attendance session per employee per work date (subject to company attendance policy).
- A check-out requires an open check-in.
- Leave balances cannot be silently overdrawn; policy determines eligibility.
- Approval decisions record actor, role, timestamp and decision note.
- Wellness records store source as manual or integration and preserve recorded time.
- Goal definitions and assignments are versioned/effective-dated so historical progress remains interpretable.
- Award issuance has a uniqueness key for employee + rule + evaluation period.
- Company-owned data is inaccessible across tenants, including through nested resources and exports.

## Suggested API groups
/auth, /companies, /users, /departments, /attendance, /leave, /permissions, /wellness/goals, /wellness/entries, /wellness/challenges, /awards, /reports, /announcements, /notifications, /admin/companies, /admin/plans, /admin/features, /admin/audit.

## Delivery note
Deployment, Android APK signing, production database backups, wearable integrations and physical-device verification require external accounts/devices and must be completed and verified separately. They must not be marked complete based only on local code.