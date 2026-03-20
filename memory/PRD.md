# Product Builder - PRD

## Original Problem Statement
Multi-product management application with user authentication, admin panel, and role-based access control. Users can work on multiple products and toggle between them. Includes task/deadline management, calendar views, in-app notifications, and a global stakeholder directory.

## Architecture
- **Frontend**: React + TailwindCSS + Shadcn/UI (port 3000)
- **Backend**: FastAPI + Motor (async MongoDB) (port 8001)
- **Database**: MongoDB
- **Authentication**: JWT tokens (24-hour expiration)

## User Roles
1. **Admin** - Full access, user/product/stakeholder management, master calendar
2. **Product Manager** - Can manage assigned products
3. **Team Member (Business)** - Access to assigned products
4. **Team Member (IT)** - Access to assigned products

## What's Been Implemented

### Phase 1 - Core Platform (Completed)
- [x] JWT auth, admin auto-creation, Admin Panel (Users + Products tabs)
- [x] User/Product CRUD, user-product assignments, My Products page
- [x] Dynamic sidebar, role-based access, user emulation, drop-up menu

### Phase 2 - Task & Deadline System (Completed - March 20, 2026)
- [x] due_date + assigned_to fields on Requirements, UAT, PainPoints
- [x] /api/my-calendar (personal) and /api/master-calendar (admin) endpoints
- [x] Multi-select assignee + Shadcn date picker on Requirements/UAT forms
- [x] CalendarPanel with personal + master views, overdue alerts, upcoming deadlines

### Phase 3 - Header & Notifications + Sidebar Reorder (Completed - March 20, 2026)
- [x] App header bar with notification bell icon
- [x] Notification CRUD backend + auto-notify on task assignment
- [x] Notification dropdown with unread badge, mark read, delete
- [x] Sidebar: Calendar moved to main nav (pos 3), Communications (pos 4)

### Phase 4 - Global Stakeholder Directory (Completed - March 20, 2026)
- [x] GlobalStakeholder model (name, position, type: business/it, email)
- [x] Admin Panel: "Stakeholders" tab with Business/IT sections
- [x] Full CRUD for global stakeholders (admin-only)
- [x] "Import from Directory" button on product StakeholdersPanel (admin-only)
- [x] Import modal with selection, duplicate prevention (already-added greyed out)
- [x] Copy semantics (edits to global entry don't affect existing projects)

## API Endpoints
### Auth
- POST /api/auth/login, GET /api/auth/me

### Admin
- GET/POST /api/admin/users, PATCH/DELETE /api/admin/users/{id}
- GET/POST /api/admin/products, PATCH/DELETE /api/admin/products/{id}
- GET/POST/DELETE /api/admin/products/{id}/users
- POST /api/admin/emulate/{user_id}
- GET/POST /api/admin/stakeholders, PATCH/DELETE /api/admin/stakeholders/{id}

### Notifications
- GET /api/notifications, GET /api/notifications/unread-count
- PATCH /api/notifications/{id}/read, POST /api/notifications/mark-all-read
- DELETE /api/notifications/{id}

### Calendar
- GET /api/my-calendar, GET /api/master-calendar

### Data (product_id scoped)
- Stakeholders: GET/POST /api/stakeholders, POST /api/stakeholders/import-global
- Requirements, UAT, Pain Points, Milestones, Mappings, Go/No-Go, Feedback

## Key Files
- `/app/backend/server.py` - All backend logic
- `/app/frontend/src/components/AppHeader.js` - Header + notification bell
- `/app/frontend/src/components/AdminPanel.js` - Admin panel (Users, Products, Stakeholders)
- `/app/frontend/src/components/CalendarPanel.js` - Calendar views
- `/app/frontend/src/components/StakeholdersPanel.js` - Product stakeholders + import
- `/app/frontend/src/components/RequirementsPanel.js` - Requirements + assignees/dates
- `/app/frontend/src/components/UATPanel.js` - UAT + assignees/dates
- `/app/frontend/src/components/Sidebar.js` - Navigation
- `/app/frontend/src/contexts/AuthContext.js` - Auth state

## Backlog
- **P1**: "My Tasks" widget on DashboardPanel
- **P2**: Refactor monolithic server.py into modules
- **P2**: Deadline approaching notifications (24h auto-alerts)
- **P2**: Fix modal overlay z-index in Admin Panel user creation
- **P2**: Fix mapping table group_title for old rows
- **P3**: Cloudinary image upload, University logo branding

## Test Credentials
- Admin: admin / Password123!
- Product Manager: amcewen / Password123!
- Team Member: kdube / Password123!
- Team Member: testuser / Test123!
