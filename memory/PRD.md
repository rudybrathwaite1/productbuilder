# Product Builder - PRD

## Original Problem Statement
Multi-product management application (PLM tool) for University of St. Augustine for Health Sciences. Features user authentication, admin panel, role-based access control, task/deadline management, calendar views, in-app notifications, and a global stakeholder directory.

## Architecture
- **Frontend**: React + TailwindCSS + Shadcn/UI (port 3000)
- **Backend**: FastAPI + Motor (async MongoDB) (port 8001) - **MODULAR STRUCTURE**
- **Database**: MongoDB
- **Authentication**: JWT tokens (24-hour expiration)

### Backend Module Structure (Refactored March 20, 2026)
```
/app/backend/
├── server.py              # Main entry point
├── core/
│   ├── config.py          # App configuration, constants
│   ├── database.py        # MongoDB connection
│   ├── auth.py            # JWT auth helpers, dependencies
│   └── cloudinary_config.py
├── models/
│   ├── user.py, product.py, stakeholder.py
│   ├── requirement.py, uat.py, milestone.py, painpoint.py
│   ├── feedback.py, gonogo.py, mapping.py, notification.py
│   └── common.py          # Shared models (ReorderRequest)
├── routes/
│   ├── auth.py, admin.py, dashboard.py
│   ├── requirements.py, uat.py, stakeholders.py
│   ├── milestones.py, painpoints.py, feedback.py
│   ├── gonogo.py, mappings.py, notifications.py
│   ├── calendar.py, exports.py, cloudinary.py
│   ├── process_flow.py, quadchart.py
│   └── __init__.py        # Route aggregation
└── services/
    └── notification_service.py
```

## User Roles
1. **Admin** - Full access, user/product/stakeholder management, master calendar
2. **Product Manager** - Can manage assigned products
3. **Team Member (Business)** - Access to assigned products, sees business milestones
4. **Team Member (IT)** - Access to assigned products, sees IT milestones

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

### Phase 3 - Header & Notifications (Completed - March 20, 2026)
- [x] App header bar with notification bell icon
- [x] Notification CRUD backend + auto-notify on task assignment
- [x] Notification dropdown with unread badge, mark read, delete
- [x] Sidebar: Calendar moved to main nav (pos 3), Communications (pos 4)

### Phase 4 - Global Stakeholder Directory (Completed - March 20, 2026)
- [x] GlobalStakeholder model (name, position, type: business/it, email)
- [x] Admin Panel: "Stakeholders" tab with Business/IT sections
- [x] Full CRUD for global stakeholders (admin-only)
- [x] "Import from Directory" button on product StakeholdersPanel (admin-only)

### Phase 5 - UI Polish & Features (Completed - March 20, 2026)
- [x] University of St. Augustine logo on login page, sidebar, and header
- [x] Mobile-friendly responsive design with slide-out drawer navigation
- [x] Dummy data populated across all 3 products
- [x] Milestone types (business, it, both) for role-based calendar filtering
- [x] Reordering bug fix (duplicate numbers on move up/down)

### Phase 6 - Dashboard & Pagination (Completed - March 20, 2026)
- [x] "My Tasks" widget on Dashboard showing upcoming/overdue tasks
- [x] Pagination component (10 items per page) on Requirements, UAT, Milestones, Pain Points
- [x] Backend modular refactoring (2470 lines → organized modules)
- [x] Fix group_title data migration for old mapping records

### Phase 7 - UI Modernization & User Settings (Completed - March 21, 2026)
- [x] Full dark/light mode toggle in header (glassmorphism dark theme)
- [x] User profile section in header (avatar, name, email, logout dropdown)
- [x] Profile Settings page with profile update, password change, and preferences
- [x] Theme preferences (light/dark/system) with persistence
- [x] Notification preferences (in-app, email, compact view)
- [x] ThemeContext for global theme state management
- [x] Dark mode CSS variables for Shadcn popover/select/accent components
- [x] Dark mode fix for MappingTable.js dropdowns (native select + Radix Select)
- [x] Dark mode fix for MappingTable.js "New Section" card
- [x] Dark mode fix for Go/No-Go panel (summary card, vote form, vote cards, dropdown)
- [x] Fixed Switch/toggle component — clear ON (teal) vs OFF (grey) states in dark mode
- [x] Theme preference persistence — dark/light mode restored from backend on login
- [x] Quad Chart Owner field changed from text input to IT stakeholder dropdown picklist
- [x] Cloudinary integration configured and working (image uploads enabled)
- [x] Comprehensive dark mode audit — all panels consistent (Requirements, UAT, Overview, As-Is, To-Be, Dashboard, Quad Chart, Pagination)
- [x] User data persistence hardened — last-admin protection, cascade cleanup, duplicate handling, logging

### Phase 8 - Real-time Deadline Notifications (Completed - March 21, 2026)
- [x] WebSocket connection manager (core/ws_manager.py) for per-user real-time messaging
- [x] WebSocket endpoint (/api/ws/notifications) with JWT auth via query param
- [x] Background deadline scanner (every 15 min) scanning milestones, requirements, and UAT items
- [x] 7-day, 3-day, and 1-day deadline threshold reminders with dedup
- [x] Notifications sent to assigned users + product admins/managers
- [x] Real-time bell badge count updates via WebSocket (no polling required)
- [x] Frontend useNotificationWS hook with auto-reconnect and ping/pong keepalive

### Phase 9 - Shareable Quad Chart (Completed - March 21, 2026)
- [x] Public share link generation for Quad Chart (permanent, no auth required)
- [x] Standalone read-only Quad Chart view at /share/quadchart/:token
- [x] Share Link button on Quad Chart page with copy-to-clipboard
- [x] Backend endpoints: POST /api/quadchart/share, GET /api/quadchart/share/:token

## API Endpoints
### Auth
- POST /api/auth/login, GET /api/auth/me
- PATCH /api/auth/profile (update name/email)
- POST /api/auth/change-password (change password)
- GET/PUT /api/auth/preferences (user preferences)

### Admin
- GET/POST /api/admin/users, PATCH/DELETE /api/admin/users/{id}
- GET/POST /api/admin/products, PATCH/DELETE /api/admin/products/{id}
- GET/POST/DELETE /api/admin/products/{id}/users
- POST /api/admin/emulate/{user_id}
- GET/POST /api/admin/stakeholders, PATCH/DELETE /api/admin/stakeholders/{id}

### Notifications
- GET /api/notifications, GET /api/notifications/unread-count
- PATCH /api/notifications/{id}/read, POST /api/notifications/mark-all-read
- DELETE /api/notifications/{id}, POST /api/notifications/check-deadlines

### Calendar
- GET /api/my-calendar, GET /api/master-calendar

### Data (product_id scoped)
- Stakeholders: GET/POST /api/stakeholders, POST /api/stakeholders/import-global
- Requirements, UAT, Pain Points, Milestones, Mappings, Go/No-Go, Feedback

### Exports
- GET /api/export/pdf, GET /api/export/word
- GET /api/quadchart/export/pptx

## Key Files
- `/app/backend/server.py` - Main entry point (modular)
- `/app/backend/routes/` - All API route handlers
- `/app/backend/routes/auth.py` - Auth endpoints including profile/password/preferences
- `/app/backend/models/` - Pydantic models
- `/app/backend/core/` - Config, database, auth
- `/app/frontend/src/components/AppHeader.js` - Header + notification bell + user profile dropdown
- `/app/frontend/src/components/ProfileSettings.js` - Profile settings page
- `/app/frontend/src/components/AdminPanel.js` - Admin panel (Users, Products, Stakeholders)
- `/app/frontend/src/components/CalendarPanel.js` - Calendar views
- `/app/frontend/src/components/DashboardPanel.js` - Dashboard + My Tasks widget
- `/app/frontend/src/components/Pagination.js` - Reusable pagination component
- `/app/frontend/src/components/Sidebar.js` - Navigation (mobile responsive)
- `/app/frontend/src/contexts/AuthContext.js` - Auth state + refreshUser
- `/app/frontend/src/contexts/ThemeContext.js` - Dark/light mode state

### Phase 10 - PowerPoint Export Redesign (Completed - March 21, 2026)
- [x] Redesigned Quad Chart PPTX export with professional navy banner header
- [x] Title enlarged from Pt(12) to Pt(26), bold white on navy background
- [x] Overall status badge: Pt(28) bold letter inside colored circle (was Pt(14) in tiny rect)
- [x] Section headers: rounded rectangles with navy background, left-aligned text
- [x] Milestone table: colored header row, alternating row backgrounds, color-filled status cells
- [x] Issues/Risks table: matching styled header and alternating rows
- [x] Legend: colored dots with status letters instead of plain text
- [x] Slide background: off-white (#F8F9FA) instead of plain white
- [x] Body text increased to Pt(10)-Pt(11) (was Pt(8)-Pt(9))

## Backlog
- **P1**: Custom accent color picker in user settings
- **P2**: Skeleton loading states with shimmer effect
- **P3**: Email digest notifications for deadline reminders

## Test Credentials
- Admin: admin / Password123!
- Product Manager: amcewen / Password123!
- Team Member (Business): kdube / Password123!

## Testing Reports
- /app/test_reports/iteration_15.json - Latest (Profile Settings - all tests passed)
- /app/test_reports/iteration_14.json - Dashboard & Pagination
