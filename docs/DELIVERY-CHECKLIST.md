# Delivery checklist

This checklist separates code that exists from work that still requires implementation or external verification. A screen being present in the UI is not proof that its workflow is complete.

## Implemented foundations

- [x] React employee/HR workspace with responsive sidebar, capsule filters and simple forms.
- [x] Separate Super Admin React application and privileged sign-in.
- [x] FastAPI application with Pydantic validation and PostgreSQL/SQLAlchemy models.
- [x] Alembic baseline migration.
- [x] Argon2 password hashing and short-lived JWT access tokens.
- [x] Company onboarding creates a company, first company administrator and default leave types in one transaction.
- [x] Super Admin company listing and status updates.
- [x] Tenant-scoped employee directory and employee creation.
- [x] Attendance check-in, check-out, history and company-scoped team records.
- [x] Leave request, cancellation, approval and rejection flows.
- [x] Permission request and decision API and web UI.
- [x] Wellness metric entry and scoped goal APIs, with employee-specific goal visibility.
- [x] Award tier, rule and issuance APIs; personal award history and HR rule creation UI.
- [x] Flutter sign-in, attendance actions, attendance history and leave history.
- [x] CI checks for backend tests, web builds, Super Admin builds and Flutter analysis.

## Remaining before production

- [ ] Add refresh-token rotation, revocation and logout endpoint.
- [ ] Add authentication rate limiting, password reset/invitation delivery and account recovery.
- [x] Assign employees to managers and scope manager directory, attendance, leave and permission review to direct reports.
- [ ] Add leave balances, accruals, holidays and policy-based balance validation.
- [ ] Add company attendance policy and configurable timezone/shift rules.
- [ ] Add wellness analytics and challenge/participation/check-in modules.
- [ ] Add award tier management and manual award issuance UI; automatic award evaluation is not scheduled yet.
- [ ] Add departments/designations management, employee profile editing and access deactivation.
- [ ] Add announcements, notifications and report exports.
- [ ] Connect dashboard charts to persisted analytics rather than sample visual data.
- [ ] Add integration tests for every role and tenant boundary, plus frontend component/e2e tests.
- [ ] Configure deployment, HTTPS, production secrets, backups, monitoring and database migrations.
- [ ] Build and test Android APK on a physical device.
- [ ] Create the requested Figma file and shareable clickable prototype in a Figma workspace.

## Review notes

- The repository does not contain a default platform-admin password. Bootstrap one with `python -m scripts.create_super_admin` after database migrations.
- `flutter analyze --no-fatal-infos` allows informational Flutter SDK deprecation notices while still failing on errors and warnings.
- Do not use the demo/screenshot data in any section that has not yet been connected to an API as real business data.
