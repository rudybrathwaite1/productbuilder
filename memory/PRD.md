# Prospect Consent Project - PRD

## Original Problem Statement
A full-stack project management application for tracking the "Prospect Consent Project". Built with React (frontend), FastAPI (backend), and MongoDB. Features include stakeholder management, requirements tracking, UAT, field mappings, experience models, and more.

## Core Requirements (Completed)
- Rebranded app to "Prospect Consent Project"
- Updated login credentials (2026Consent / Consent2026USA)
- Removed all old "CAS" related seed data
- Fixed crash on Requirements page
- Requirements enhancements: Blocked status, blocked reason, collapsible comments, auto-numbering, rich text editing, file attachments (Cloudinary), drag-and-drop reordering
- Field Mapping: dynamic column management (add, rename, delete)
- Cloudinary integration for persistent file storage
- Performance optimization (MongoDB indexes, parallel dashboard queries)
- Renamed "Process Flow" to "Experience Model" in sidebar
- Removed "Made with Emergent" badge
- Updated browser tab title

## Latest Changes (March 18, 2026)
- Refactored Requirement Card UI: moved reorder arrows (up/down) to collapsed card view, removed chevron icons, entire card header is clickable to expand/collapse
- Added UAT card reorder functionality (up/down arrows on each card, new POST /api/uat/reorder endpoint)
- Changed "Assigned to" from free text to stakeholder picklist dropdown on both Requirements and UAT pages (add + edit forms)
- All tests passed (14/14 backend, all frontend verified)

## Architecture
- Frontend: React + TailwindCSS + Shadcn/UI (port 3000)
- Backend: FastAPI + Motor (async MongoDB) (port 8001)
- Database: MongoDB
- File Storage: Cloudinary (cloud_name: dsb6kfadi)

## Key Files
- `/app/backend/server.py` - All backend logic (1200+ lines)
- `/app/frontend/src/components/RequirementsPanel.js` - Requirements page (840 lines)
- `/app/frontend/src/components/MappingTable.js` - Field Mapping table
- `/app/frontend/src/components/UATPanel.js` - UAT page

## Backlog
- P2: Confirm with user about old "Military Affiliation" requirement data - delete or keep?
- P3: Refactor `server.py` into separate route files and models
- P3: Break down `RequirementsPanel.js` into smaller components (RequirementCard, CommentSection, etc.)
