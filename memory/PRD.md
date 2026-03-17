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
- **Dashboard** — Live milestone metrics (Completed=blue, In Progress=green), project status cards
- **Milestones** — Gantt chart with up/down arrow reordering, color-coded status bars (Not Started=Gray, On Time=Green, At Risk=Yellow, Off Track=Red, Completed=Blue), actual date bars (Met Target=Green, Passed Target=Red), aligned TODAY marker with date label
- **Stakeholders** — Business/IT sections with drag-and-drop reordering
- **Pain Points** — CRUD panel
- **As-Is Process Flow** — Image upload with zoom/pan
- **To-Be Process Flow** — Image upload with zoom/pan
- **To-Be Field Mapping** — Program filter (PTCAS/OTCAS/CSDCAS), location tabs per program, enhancement status tracking, section/status filters, shared MappingTable component
- **Requirements** — CRUD panel
- **UAT** — Test tracking with tester name and timestamp
- **Go / No-Go** — Voting with edit/delete, clean stakeholder dropdown (no titles)
- **Stakeholder Feedback** — CRUD with reply/threading system
- **Stakeholder Communications** — Placeholder (not yet defined)
- **Export PRD** — PDF and Word document export
- **Collapsible Sidebar** — Toggle to expand/collapse navigation

### Program/Location Structure (To-Be Field Mapping)
- **PTCAS**: FLSA, FLMI, CASM, TXAU, TXDA
- **OTCAS**: FLSA, FLMI, CASM, TXAU, TXDA
- **CSDCAS**: FLSA, CASM, TXAU, TXDA
- FLMI auto-seeded from FLSA data

### Refactoring Completed
- Consolidated AsIsFieldMapping.js and ToBeFieldMapping.js into shared MappingTable.js
- Removed As-Is Field Mapping from sidebar

## Test Results (2026-03-17)
- Backend: 100% (24/24 tests passed)
- Frontend: 100% (30+ features verified)
- Full regression: PASSED

## Prioritized Backlog

### P1 (High)
- Define and implement "Stakeholder Communications" page functionality

### P3 (Low / Future)
- Additional UI/UX refinements

## Key Files
- `/app/backend/server.py` — All API endpoints
- `/app/frontend/src/App.js` — Main router and auth
- `/app/frontend/src/components/MappingTable.js` — Shared mapping table component
- `/app/frontend/src/components/MilestonesPanel.js` — Gantt chart with arrows
- `/app/frontend/src/components/Sidebar.js` — Collapsible navigation
- `/app/backend/tests/test_cas_api.py` — API test suite

## 3rd Party Libraries
- react-beautiful-dnd, draft-js, react-draft-wysiwyg, fpdf2, python-docx, react-zoom-pan-pinch
