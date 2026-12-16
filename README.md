# PeopleFlow — Employee Management & Wellness Platform

A multi-company employee management and wellness platform built for the internship assignment.

## Product goals
- Simple employee experience for attendance, leave, permissions and wellness.
- Responsive HR / manager portal for people operations and approvals.
- Separate Super Admin experience for multi-company platform administration.
- Strict tenant isolation and role-based access control.
- Configurable wellness goals and award rules without mobile-app releases.

## Required technology
| Layer | Technology |
| --- | --- |
| Employee & HR web portal | React |
| Super Admin web portal | React |
| Employee mobile app | Flutter |
| API | Python FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy 2.0 |
| Migrations | Alembic |
| Validation | Pydantic |
| Authentication | JWT access and refresh tokens |

## Planned repository structure
apps/web/ — React employee, manager and HR portal
apps/super-admin/ — React platform administration portal
apps/mobile/ — Flutter employee app
backend/app/api/ — API routers
backend/app/core/ — Settings, security and tenant context
backend/app/models/ — SQLAlchemy models
backend/app/schemas/ — Pydantic schemas
backend/app/services/ — Business logic
backend/app/repositories/ — Database access
backend/alembic/ — Database migrations
backend/tests/ — Automated tests
docs/ — UI/UX specification, architecture, API and test plan

## Product navigation
Employee / HR portal: Overview, People, Attendance, Time off, Permissions, Wellness, Recognition, Reports, Announcements, Settings.
Super Admin: Overview, Companies, Onboarding, Plans, Feature access, Global templates, Audit log, Support.
Employee mobile: Home, Attendance, Requests, Wellness, Awards, Profile.

## Core rules
- Every company-owned record is scoped by company_id.
- Tenant scope is derived from the authenticated identity, never trusted from an arbitrary client-supplied company ID.
- Super Admin access is separate from company roles.
- Business logic belongs in services; database operations belong in repositories.
- Attendance check-in/out must be idempotent and reject invalid state transitions.
- Leave and permission decisions must record the approver and decision history.
- Wellness metrics must record whether data was manually entered or automatically measured.
- Award issuance must be duplicate-safe and preserve distribution history.
- Secrets and production credentials must never be committed.

## Development status
This repository was empty when implementation began. The design and architecture are being established before feature implementation, following the assignment's mandatory design-first requirement.

## Local development
Setup instructions will be added alongside the application and backend scaffolding. Copy environment templates and provide your own local credentials; do not commit real secrets.