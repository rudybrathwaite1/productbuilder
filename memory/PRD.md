# CAS Enhancements PRD

## Original Problem Statement
Build a single-page web app called "CAS Enhancements PRD" — a full-featured project management tool for CAS (Centralized Application Service) to Salesforce integration.

## Architecture
- **Frontend:** React (CRA), TailwindCSS, Shadcn/UI
- **Backend:** FastAPI, Motor (async MongoDB)
- **Database:** MongoDB
- **Auth:** Client-side session (username: 2026CAS, password: CAS2026USA)

## What's Been Implemented

### Core Pages & Features
- **Login Page** — Password-protected entry with sessionStorage persistence
- **Overview** — Rich text editor (draft-js) for project goal with formatting controls
- **Dashboard** — Live milestone metrics, project status cards
- **Milestones** — Gantt chart with CRUD for tracking launch dates
- **Stakeholders** — Business/IT sections with drag-and-drop reordering (react-beautiful-dnd)
- **Pain Points** — CRUD panel
- **As-Is Process Flow** — Image upload with zoom/pan (react-zoom-pan-pinch)
- **As-Is Field Mapping** — Tabbed mapping table (FLSA/CASM/TXAU/TXDA) with section management
- **To-Be Process Flow** — Image upload with zoom/pan
- **To-Be Field Mapping** — Tabbed mapping table with Enhancement Status tracking
- **Requirements** — CRUD panel
- **UAT** — Test tracking with tester name and timestamp
- **Go / No-Go** — Voting with edit/delete
- **Stakeholder Feedback** — CRUD with reply/threading system
- **Stakeholder Communications** — Placeholder (not yet defined)
- **Export PRD** — PDF and Word document export
- **Collapsible Sidebar** — Toggle to expand/collapse navigation

### Refactoring Completed (2026-03-17)
- Consolidated `AsIsFieldMapping.js` and `ToBeFieldMapping.js` into shared `MappingTable.js` component
- Both files are now thin wrappers passing configuration props
- 100% test pass rate after refactoring

## Prioritized Backlog

### P0 (Critical)
- None

### P1 (High)
- Define and implement "Stakeholder Communications" page functionality

### P2 (Medium)
- Full regression test of all 14+ pages/modules
- Investigate recurring test failure (95% pass rate from earlier sessions)

### P3 (Low / Future)
- Additional UI/UX refinements
- Verify all navigation items lead to functional pages

## Key Files
- `/app/backend/server.py` — All API endpoints
- `/app/frontend/src/App.js` — Main router and auth
- `/app/frontend/src/components/MappingTable.js` — Shared mapping table component
- `/app/frontend/src/components/Sidebar.js` — Collapsible navigation

## 3rd Party Libraries
- react-beautiful-dnd, draft-js, react-draft-wysiwyg, fpdf2, python-docx, react-zoom-pan-pinch
