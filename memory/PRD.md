# Product Builder - PRD

## Original Problem Statement
Multi-product management application with user authentication, admin panel, and role-based access control. Users can work on multiple products and toggle between them.

## Architecture
- **Frontend**: React + TailwindCSS + Shadcn/UI (port 3000)
- **Backend**: FastAPI + Motor (async MongoDB) (port 8001)
- **Database**: MongoDB
- **Authentication**: JWT tokens (24-hour expiration)

## User Roles
1. **Admin** - Full access to all products, can manage users and products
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

## Admin Credentials
- **Username**: admin
- **Password**: Password123!

## What's Been Implemented (March 20, 2026)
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
- [x] Removed old hardcoded login

## API Endpoints (New)
- POST /api/auth/login - User login
- GET /api/auth/me - Get current user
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
- GET /api/my-products - Get user's assigned products

## Key Files
- `/app/backend/server.py` - All backend API logic with auth
- `/app/frontend/src/contexts/AuthContext.js` - Auth state management
- `/app/frontend/src/components/AdminPanel.js` - Admin panel UI
- `/app/frontend/src/components/MyProductsPanel.js` - Product selection UI
- `/app/frontend/src/components/Sidebar.js` - Dynamic navigation

## Backlog
- **P1**: Connect product_id to all data (requirements, stakeholders, etc.)
- **P2**: Add role-based permissions per product
- **P3**: Activity logging and audit trail

## Next Tasks
- Scope existing data endpoints by product_id
- Add user invitation via email
- Dashboard per-product statistics
