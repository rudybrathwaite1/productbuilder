# Product Builder - PRD

## Original Problem Statement
Multi-product management application with user authentication, admin panel, and role-based access control. Users can work on multiple products and toggle between them. Includes a comprehensive task and deadline management system with calendar views.

## Architecture
- **Frontend**: React + TailwindCSS + Shadcn/UI (port 3000)
- **Backend**: FastAPI + Motor (async MongoDB) (port 8001)
- **Database**: MongoDB
- **Authentication**: JWT tokens (24-hour expiration)

## User Roles
1. **Admin** - Full access to all products, can manage users and products, master calendar access
2. **Product Manager** - Can manage assigned products
3. **Team Member (Business)** - Access to assigned products
4. **Team Member (IT)** - Access to assigned products

## Core Features
- **JWT Authentication** - Secure login with token-based auth
- **Admin Panel** - Create/edit/delete users and products
- **User Assignment** - Assign users to specific products
- **My Products** - View and select assigned products
- **Product Context** - All data scoped to selected product
- **Full Product Lifecycle** - Dashboard, Milestones, Stakeholders, Requirements, UAT, etc.
- **Task & Deadline System** - Due dates and multi-assignee support on Requirements, UAT, and Pain Points
- **Calendar Views** - Personal calendar (My Calendar) for all users, Master Calendar for admins
- **User Emulation** - Admins can view the app as another user

## Admin Credentials
- **Username**: admin
- **Password**: Password123!

## What's Been Implemented

### Phase 1 - Core Platform (Completed)
- [x] JWT-based authentication system
- [x] Admin user auto-creation on startup
- [x] Admin Panel with Users and Products tabs
- [x] User CRUD operations (create, edit, delete)
- [x] Product CRUD operations (create, edit, delete)
- [x] User-product assignment management
- [x] My Products page with product cards
- [x] Product selection and context management
- [x] Dynamic sidebar (shows product menu when product selected)
- [x] Role-based access control (admin sees all products)
- [x] Sign out functionality
- [x] User emulation for admins
- [x] Drop-up menu for user/admin actions
- [x] Dynamic overview titles per product

### Phase 2 - Task & Deadline System (Completed - March 20, 2026)
- [x] Backend: `due_date` and `assigned_to` (List[str]) fields on Requirements, UAT, PainPoint models
- [x] Backend: `GET /api/my-calendar` - personal tasks assigned to current user
- [x] Backend: `GET /api/master-calendar` - admin-only, all tasks across products (filterable by product)
- [x] Frontend: Multi-select assignee dropdown with chips on Requirements add/edit forms
- [x] Frontend: Shadcn Calendar date picker on Requirements add/edit forms
- [x] Frontend: Multi-select assignee dropdown with chips on UAT add/edit forms
- [x] Frontend: Shadcn Calendar date picker on UAT add/edit forms
- [x] Frontend: CalendarPanel.js - personal + master calendar views
- [x] Frontend: Calendar widget with task indicators on dates
- [x] Frontend: Overdue tasks section, upcoming deadlines list
- [x] Frontend: Calendar accessible via sidebar drop-up menu for all users
- [x] Frontend: Master Calendar accessible via admin section in drop-up menu

## API Endpoints
### Auth
- POST /api/auth/login - User login
- GET /api/auth/me - Get current user

### Admin
- GET /api/admin/users - List all users (admin only)
- POST /api/admin/users - Create user
- PATCH /api/admin/users/{id} - Update user
- DELETE /api/admin/users/{id} - Delete user
- GET /api/admin/products - List all products (admin only)
- POST /api/admin/products - Create product
- PATCH /api/admin/products/{id} - Update product
- DELETE /api/admin/products/{id} - Delete product
- GET /api/admin/products/{id}/users - Get assigned users
- POST /api/admin/products/{id}/users - Assign user
- DELETE /api/admin/products/{id}/users/{user_id} - Remove user
- POST /api/admin/emulate/{user_id} - Emulate user
- GET /api/my-products - Get user's assigned products

### Calendar
- GET /api/my-calendar - Personal calendar tasks (requires auth)
- GET /api/master-calendar - Admin-only master calendar (optional product_id filter)

### Data (all require product_id param)
- Requirements: GET/POST /api/requirements, PATCH/DELETE /api/requirements/{id}
- UAT: GET/POST /api/uat, PATCH/DELETE /api/uat/{id}
- Stakeholders, Pain Points, Milestones, Mappings, Go/No-Go, Feedback, etc.

## Key Files
- `/app/backend/server.py` - All backend API logic
- `/app/frontend/src/contexts/AuthContext.js` - Auth state management
- `/app/frontend/src/components/CalendarPanel.js` - Calendar views (personal + master)
- `/app/frontend/src/components/RequirementsPanel.js` - Requirements with assignees & dates
- `/app/frontend/src/components/UATPanel.js` - UAT with assignees & dates
- `/app/frontend/src/components/AdminPanel.js` - Admin panel UI
- `/app/frontend/src/components/MyProductsPanel.js` - Product selection UI
- `/app/frontend/src/components/Sidebar.js` - Dynamic navigation with calendar link

## Backlog
- **P1**: Add "My Tasks" widget to DashboardPanel showing upcoming deadlines
- **P2**: Refactor monolithic server.py into separate route/model modules
- **P2**: User notifications for task assignments and approaching deadlines
- **P2**: Fix modal overlay z-index in Admin Panel user creation
- **P2**: Fix mapping table group_title for old rows
- **P3**: Cloudinary image upload configuration (needs user credentials)
- **P3**: University logo branding

## Test Credentials
- Admin: admin / Password123!
- Product Manager: amcewen / Password123!
- Team Member: kdube / Password123!
- Team Member: testuser / Test123!
