# Prospect Consent Project - PRD

## Original Problem Statement
A full-stack project management application for tracking the "Prospect Consent Project". Built with React (frontend), FastAPI (backend), and MongoDB. Features include stakeholder management, requirements tracking, UAT, field mappings, experience models, and more.

## Core Requirements (Completed)
- Rebranded app to "Prospect Consent Project"
- Updated login credentials (2026Consent / Consent2026USA)
- Removed all old "CAS" related seed data
- Requirements enhancements: Blocked status, blocked reason, collapsible comments, auto-numbering, rich text editing, file attachments (Cloudinary), drag-and-drop reordering, chevron arrows on left, stakeholder picklist for assigned_to
- UAT enhancements: Collapsible cards, reorder with chevrons, auto-numbering, 3-column layout (What You're Testing / How to Test It / What Should Happen), stakeholder picklist for assigned_to
- Field Mapping: dynamic column management (add, rename, delete)
- Cloudinary integration for persistent file storage
- Performance optimization (MongoDB indexes, parallel dashboard queries)
- Renamed "Process Flow" to "Experience Model" in sidebar
- "Needs Response" indicator for Stakeholder Communications (bell toggle, red badge on dashboard)
- Interactive Quad Chart with PowerPoint export

## Latest Changes (March 20, 2026)
- Built interactive Quad Chart page with 4-quadrant layout matching user's PowerPoint design
- All fields are editable: project name, owner, report date (date picker), overall status (G/Y/R/N/C dropdown)
- Milestones are selectable from existing milestones collection
- Highlights can be added manually or from completed requirements (one-click)
- Upcoming activities with add/remove
- Issues/Risks interactive table with impact (H/M/L) color coding and date pickers
- PowerPoint export via python-pptx with proper formatting, colors, tables, and legend

## Architecture
- Frontend: React + TailwindCSS + Shadcn/UI (port 3000)
- Backend: FastAPI + Motor (async MongoDB) (port 8001)
- Database: MongoDB
- File Storage: Cloudinary (cloud_name: dsb6kfadi)
- PowerPoint: python-pptx for Quad Chart export

## Key Files
- `/app/backend/server.py` - All backend logic
- `/app/frontend/src/components/QuadChartPanel.js` - Interactive Quad Chart
- `/app/frontend/src/components/RequirementsPanel.js` - Requirements page
- `/app/frontend/src/components/UATPanel.js` - UAT page with 3-column layout
- `/app/frontend/src/components/DashboardPanel.js` - Dashboard with feedback badge
- `/app/frontend/src/components/StakeholderFeedbackPanel.js` - Feedback with needs_response

## Backlog
- P3: Refactor `server.py` into separate route files and models
- P3: Break down large components into smaller pieces
