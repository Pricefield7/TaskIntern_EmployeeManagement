# PeopleFlow — Employee Management & Wellness Platform

A multi-company people operations and employee wellness platform built for the full-stack internship assignment.

## Applications
- Employee / HR web: React + Vite (apps/web)
- Platform administration: React + Vite (apps/super-admin)
- Employee mobile: Flutter (apps/mobile)
- API: FastAPI, SQLAlchemy 2.0, Pydantic and Alembic (backend)
- Database: PostgreSQL

## Design
The product uses a calm, light management interface, a compact left sidebar, simple capsule filters, responsive layouts and a dark employee wellness mobile experience. See docs/UI-UX-SPEC.md, docs/ARCHITECTURE.md, docs/FIGMA-HANDOFF.md and docs/DELIVERY-CHECKLIST.md for the screen inventory, system design and honest implementation status.

## Start locally
1. Create a PostgreSQL database.
2. Follow backend/README.md, configure backend/.env, apply migrations and start the API on port 8000.
3. In apps/web, run npm install, copy .env.example to .env, then run npm run dev.
4. In apps/super-admin, run npm install and npm run dev. Configure its API URL before using authenticated admin operations.
5. In apps/mobile, run flutter pub get and flutter run --dart-define=PEOPLEFLOW_API=http://10.0.2.2:8000/api/v1 for the Android emulator.

## Core security rules
- Tenant ownership is derived from the authenticated identity, not client-supplied company IDs.
- Super Admin endpoints require the separate super_admin role.
- Passwords are hashed with Argon2id and secrets are environment-only.
- Company onboarding and first-admin creation happen in one transaction.
- Production deployment, refresh-token rotation, rate limiting, audit coverage, Figma prototype sharing and device verification must be completed separately; they are not claimed complete by this source tree.

## Current implementation
Working API foundations include authentication, attendance, leave requests and decisions, permission requests and decisions, wellness entries/goals, award tiers/rules/issuance, tenant-scoped employee management and platform company onboarding/status. The employee web app connects sign-in, attendance, people, leave, permissions, wellness and recognition; the mobile app connects sign-in, attendance, leave history, wellness goals and award history. Some dashboard analytics, automatic award evaluation, challenge workflows and secondary admin sections remain incomplete; see docs/DELIVERY-CHECKLIST.md.
