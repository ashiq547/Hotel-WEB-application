# Hotel-Management-System
HOTEL FRONTEND AND BACKEND PROJECT
# Hotel.com - Full-Stack Hotel Management & Guest Reservation System (Bangladesh Edition)

[![Tech Stack](https://img.shields.io/badge/Stack-React%20%7C%20TypeScript%20%7C%20Python%20%7C%20FastAPI%20%7C%20MySQL-blue)](https://github.com/)
[![License](https://img.shields.io/badge/License-MIT-orange)](#)
[![CSE-303 Database Project](https://img.shields.io/badge/CSE--303-Relational%20Database%20Project-green)](#)

A full-stack web application designed for hotel chains in Bangladesh. **Hotel.com** features a dual-interface architecture: an elegant consumer-facing **Guest Portal** for customers and a high-contrast **Staff Operations Control Panel** for hotel administrators, managers, and receptionists.

---

## 🗺️ Website Pages Overview

The application features **13 dedicated pages** categorized into Public Customer Pages, Dedicated Customer Portal Pages, and Staff Operations Control Panel Pages:

### 🌐 1. Public & Customer-Facing Pages

| Page Path | Component | Description & Key Features |
| :--- | :--- | :--- |
| **`/`** | [`HomePage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/HomePage.tsx) | **Landing & Search Portal**: Hero banner with destination selector (Dhaka, Cox's Bazar, Sylhet, Chittagong, Rangamati, Sreemangal), check-in date picker, featured hotel carousel, customer reviews, and hotel amenity highlights. |
| **`/register`** | [`RegisterPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/RegisterPage.tsx) | **Guest Self-Registration**: Customer signup form requiring Full Name, Username, Password (with live match validation), Phone Number, Email, Address, Nationality, and NID / Passport Number. Automatically logs in newly registered guests and routes to `/guest-dashboard`. |
| **`/guest-login`** | [`GuestLoginPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/GuestLoginPage.tsx) | **Customer Sign-In**: Dedicated guest portal sign-in page supporting authentication via Email / Username / Phone Number and password. |
| **`/login`** | [`LoginPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/LoginPage.tsx) | **Staff Portal Sign-In**: Operations login page for hotel staff using assigned staff username & password. |
| **`/hotels`** | [`HotelsPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/HotelsPage.tsx) | **Hotel Branch Directory**: Explore hotel branches across Bangladesh with city filters, star rating badges, image cards, and direct room booking triggers (`GuestBookingModal` for guests; staff are taken to Room Inventory). Admins and Managers can add/edit branches; Admins can delete a branch (its rooms are removed with it) unless it still has assigned employees or reservation history. |
| **`/rooms`** | [`RoomsPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/RoomsPage.tsx) | **Room Showcase & Inventory**: View available rooms with regular nightly rates, crossed-out discounted sale rates (BDT ৳), capacity badges, availability status indicators (`Available`, `Reserved`, `Occupied`, `Maintenance`), and admin room creation modal. |

---

### 👤 2. Dedicated Customer Portal Pages

| Page Path | Component | Description & Key Features |
| :--- | :--- | :--- |
| **`/guest-dashboard`** | [`GuestDashboardPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/GuestDashboardPage.tsx) | **My Guest Portal & Dashboard**: Dedicated customer control panel featuring a personalized welcome banner, 4 summary metric cards (Active Stays, Completed Stays, Total BDT Spent, Outstanding Bills), stay schedule manager, in-stay service request desk, and profile summary card. |

---

### 🛡️ 3. Staff Operations & Admin Panel Pages

| Page Path | Component | Description & Key Features |
| :--- | :--- | :--- |
| **`/dashboard`** | [`DashboardPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/DashboardPage.tsx) | **Operations Control Dashboard**: Real-time staff analytics dashboard displaying Total Hotels, Available Rooms, Occupied Rooms, Active Reservations, Today's & Monthly Revenue (BDT ৳), Occupancy Rate %, revenue trend charts, and room type distribution charts. |
| **`/services`** | [`ServicesPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/ServicesPage.tsx) | **Hotel Service Desk**: Catalog of hotel services (Express Laundry, Luxury Spa, Airport Transfer, Gourmet Room Service) with price management and a service assignment modal for ordering services to active guest stays. |
| **`/billing`** | [`BillingPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/BillingPage.tsx) | **Billing & Invoices**: Master billing ledger displaying invoice numbers, room charges, service charges, taxes, discounts, final BDT totals, payment status (`Paid`, `Pending`, `Cancelled`), and printable invoice view. |
| **`/employees`** | [`EmployeesPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/EmployeesPage.tsx) | **Employee HR Management**: Staff directory for managing hotel personnel with System Access Roles (`User`, `Admin`), username credentials, password setup, salary (BDT ৳), joining date, employment status (`Active`, `Inactive`, `On Leave`), and add/edit employee modals. |
| **`/reports`** | [`ReportsPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/ReportsPage.tsx) | **System Analytics & Reports**: Tabbed report suite providing data insights on Highest-Spending Guests, Upcoming Check-Ins, Hotel Occupancy %, and Employee Salary Expenses. |
| **`/settings`** | [`SettingsPage.tsx`](file:///f:/Repository/Hotel-Management-Database-System/client/src/pages/SettingsPage.tsx) | **System Settings**: Configuration page for tax rates, default currency (BDT ৳), stay policies, notification preferences, and database connectivity health status. |

---
### Core Schema Tables:
1. **`Hotel`**: `Hotel_ID` (PK), `Hotel_Name`, `Address`, `City`, `Contact_Number`, `Star_Rating`.
2. **`Guest`**: `Guest_ID` (PK AUTO_INCREMENT), `Full_Name`, `Phone_Number`, `Email`, `Address`, `Nationality`, `Identification_Number`, `Username`, `Password`.
3. **`Employee`**: `Employee_ID` (PK AUTO_INCREMENT), `Hotel_ID` (FK), `Full_Name`, `Role`, `Designation`, `Salary`, `Joining_Date`, `Employment_Status`, `Phone_Number`, `Email`, `Username`, `Password`.
4. **`Room`**: `Room_ID` (PK AUTO_INCREMENT), `Hotel_ID` (FK), `Room_Number`, `Room_Type`, `Floor_Number`, `Capacity`, `Nightly_Rate`, `Availability_Status`.
5. **`Reservation`**: `Reservation_ID` (PK AUTO_INCREMENT), `Guest_ID` (FK), `Room_ID` (FK), `Booking_Date`, `Check_In_Date`, `Check_Out_Date`, `Reservation_Status`, `Number_of_Guests`.
6. **`Service`**: `Service_ID` (PK AUTO_INCREMENT), `Service_Type`.
7. **`Bill`**: `Bill_ID` (PK AUTO_INCREMENT), `Reservation_ID` (FK UNIQUE), `Total_Amount`, `Taxes`, `Discounts`, `Payment_Method`, `Payment_Status`.
8. **`Service_Record`**: `Service_Record_ID` (PK AUTO_INCREMENT), `Guest_ID` (FK), `Service_ID` (FK), `Bill_ID` (FK), `Service_Date`, `Quantity`, `Charge`.

- **Database Views**: `Available_Rooms` view for instant available room lookups.

---

## 🛠️ Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, Phosphor Icons, Axios |
| **Backend** | Python 3.9+, FastAPI, Uvicorn, JWT Authentication, python-dotenv |
| **Database** | MySQL / MariaDB (via PyMySQL) |
| **Tooling** | Concurrently, Vite HMR, TypeScript Compiler (`tsc`) |

---

## 🚀 Quick Start Guide

### 1. Clone the Repository
```bash
git clone https://github.com/ashiq547/Hotel-WEB-application
cd Hotel-WEB-application
```

### 2. Install Project Dependencies
```bash
npm install
npm --prefix client install
python3 -m venv server/.venv
server/.venv/bin/python -m pip install -r server/requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file inside the `server/` directory:
```env
# Path: server/.env
PORT=5001
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=Hotel_Management_System
JWT_SECRET=replace_with_a_long_random_secret
PEPPER=replace_with_a_different_long_random_secret
PEPPER=replace_with_a_separate_random_secret
```

### 4. Initialize an Empty Database & Seed Sample Data
Ensure MySQL is running. Existing databases can be reused. Set persistent values for `JWT_SECRET` and `PEPPER`. Set `LEGACY_PEPPER` to the original pepper if it differs. Existing bcrypt credentials upgrade when the account signs in. Accounts with legacy plaintext credentials need a password reset before use. For a new, empty database, run:
```bash
npm run db:init
```

Initialization refuses a nonempty database to preserve existing data. It does not reset your database.

### 5. Start Development Server
```bash
npm run dev
```

Open **`http://localhost:3000`**. FastAPI runs on port 5001 with interactive API docs at **`http://localhost:5001/docs`**. The Vite `/api` proxy needs no changes.

On Windows, create the environment with `py -m venv server/.venv`, then install using `server\.venv\Scripts\python -m pip install -r server/requirements.txt`. The npm scripts select the appropriate virtual environment automatically.

---

## 🔑 Default Credentials & User Creation

### 👤 Customer Guest Account
- **Access Route**: `/guest-login`
- **Username / Phone / Email**: `tanvir` or `+8801700112233`
- **Password**: the value of `DEMO_GUEST_PASSWORD`

### 🛡️ Default Staff System Admin Account
- **Access Route**: `/login`
- **Admin Username**: `admin`
- **Admin Password**: the value of `DEMO_ADMIN_PASSWORD`

### 👥 Staff User Creation & Role Assignment
- System administrators can create additional staff accounts via the **Employee Directory (`/employees`)**.
- When creating a staff member, select a **System Access Role**:
  - **`Admin`**: Full System Control & System Administration.
  - **`Receptionist`**: Service Desk & Guest Billing.
  - **`Manager`**: Business Intelligence Reports, Audits & Branch Operations.
- Assign a **Username** and **Password** to allow the employee to log into the Staff Portal (`/login`).

---

## 📜 Available NPM Scripts

From the root project directory:
- `npm run dev`: Runs backend server and client concurrently in development mode.
- `npm run db:init`: Initializes and seeds an empty MySQL database according to CSE-303 ERD standard.
- `npm run build`: Compiles TypeScript and builds the production frontend bundle.

---

## FastAPI backend

`server/app.py` is the active API entry point. `npm run dev` starts Uvicorn with reload and the React client. To run only the backend, use `npm run start:server`; run its regression suite with `npm run test:server`. Python dependencies are in `server/requirements.txt`.

The API checks the current account and session on each protected request. Access JWTs expire within 15 minutes. Refresh cookies rotate, and logout, password changes, bans and session revocation invalidate the associated access tokens immediately.

`CORS_ORIGINS` accepts comma-separated frontend origins; `PORT` defaults to 5001. Production and Vercel previews require `JWT_SECRET` and `PEPPER` and enable secure refresh cookies. Keep the existing `PEPPER` when switching runtimes.

The server is Python-only: FastAPI routes, security helpers, MySQL access, initialization, and tests. Start it directly with `python3 server/run.py --reload`, initialize a new database with `python3 server/run.py --init-db`, or run tests with `python3 server/run.py --test`. No database reset or destructive schema migration is required.

Deploy the React frontend from the repository root (or from `client`) and FastAPI from `server` as separate Vercel projects. Both frontend configurations proxy `/api/*` to the backend, so the refresh cookie stays on the frontend domain. Update the rewrite destination if your backend uses a different URL. When deploying through the Vercel CLI from the repository root, select the matching project and pass `--local-config server/vercel.json` for FastAPI or `--local-config client/vercel.json` for the frontend.

Configure the backend's MySQL connection, `CORS_ORIGINS` (the exact frontend origin), and distinct random values of at least 32 characters for `JWT_SECRET` and `PEPPER`. The database account needs permission to create the security tables and add the account creation timestamp on first use. Use an empty demo database and set `DEMO_ADMIN_PASSWORD` and `DEMO_GUEST_PASSWORD` locally before running `python server/run.py --init-db`. Share the demo credentials privately with the instructor.

Sign in at `/login` for the admin account and `/guest-login` for the guest account. The `/users` admin area includes overview counts, account and content moderation, audit activity, security statistics, and CSV exports. Booking groups are at `/booking-groups`. Owners manage membership. Viewers can read shared reservations, creators can also book rooms, editors can also update reservations, and coordinators can also assign reservations to members. Deleting a group removes shared access and leaves the reservations with the guests who booked them.

On a legacy database, existing admins retain Admin access and the other login roles become User. Employee designations remain separate from login roles. Existing sessions must sign in again after deployment.
# test-p
