# Hotel.com

Hotel.com is a hotel management and reservation application for hotel chains in Bangladesh. Guests can browse hotels, book rooms, and share reservations in booking groups. Admins manage hotel operations, user accounts, and security activity.

**Live** [Hotel.com](https://hotel-web-application-one.vercel.app) | [Admin dashboard](https://hotel-web-application-one.vercel.app/users) | [API health](https://hotel-api-pearl.vercel.app/api/health)

---

## 🗺️ Website Pages Overview

The main routes are grouped by who can access them.

### 🌐 1. Public & Customer-Facing Pages

| Page Path | Component | Description & Key Features |
| :--- | :--- | :--- |
| **`/`** | [`HomePage.tsx`](client/src/pages/HomePage.tsx) | **Landing & Search Portal**: Hero banner with destination selector (Dhaka, Cox's Bazar, Sylhet, Chittagong, Rangamati, Sreemangal), check-in date picker, featured hotel carousel, customer reviews, and hotel amenity highlights. |
| **`/register`** | [`RegisterPage.tsx`](client/src/pages/RegisterPage.tsx) | **Guest Self-Registration**: Customer signup form requiring Full Name, Username, Password (with live match validation), Phone Number, Email, Address, Nationality, and NID / Passport Number. Automatically logs in newly registered guests and routes to `/guest-dashboard`. |
| **`/guest-login`** | [`GuestLoginPage.tsx`](client/src/pages/GuestLoginPage.tsx) | **Customer Sign-In**: Dedicated guest portal sign-in page supporting authentication via Email / Username / Phone Number and password. |
| **`/login`** | [`LoginPage.tsx`](client/src/pages/LoginPage.tsx) | **Staff Portal Sign-In**: Operations login page for hotel staff using assigned staff username & password. |
| **`/hotels`** | [`HotelsPage.tsx`](client/src/pages/HotelsPage.tsx) | **Hotel Branch Directory**: Explore hotel branches across Bangladesh with city filters, star rating badges, image cards, and direct room booking triggers (`GuestBookingModal` for guests; staff are taken to Room Inventory). Admins can add, edit, or delete a branch (its rooms are removed with it) unless it still has assigned employees or reservation history. |
| **`/rooms`** | [`RoomsPage.tsx`](client/src/pages/RoomsPage.tsx) | **Room Showcase & Inventory**: View available rooms with regular nightly rates, crossed-out discounted sale rates (BDT ৳), capacity badges, availability status indicators (`Available`, `Reserved`, `Occupied`, `Maintenance`), and admin room creation modal. |

---

### 👤 2. Account and Guest Portal Pages

| Page Path | Component | Description & Key Features |
| :--- | :--- | :--- |
| **`/guest-dashboard`** | [`GuestDashboardPage.tsx`](client/src/pages/GuestDashboardPage.tsx) | **My Guest Portal & Dashboard**: Dedicated customer control panel featuring a personalized welcome banner, 4 summary metric cards (Active Stays, Completed Stays, Total BDT Spent, Outstanding Bills), stay schedule manager, in-stay service request desk, and profile summary card. |
| **`/booking-groups`** | [BookingGroupsPage.tsx](client/src/pages/BookingGroupsPage.tsx) | Create booking groups, share reservations, and manage group membership and assignments. |
| **`/profile`** | [ProfilePage.tsx](client/src/pages/ProfilePage.tsx) | Update your profile, change your password, and review or revoke sessions. |

---

### 🛡️ 3. Staff Operations & Admin Panel Pages

| Page Path | Component | Description & Key Features |
| :--- | :--- | :--- |
| **`/dashboard`** | [`DashboardPage.tsx`](client/src/pages/DashboardPage.tsx) | **Operations Control Dashboard**: Real-time staff analytics dashboard displaying Total Hotels, Available Rooms, Occupied Rooms, Active Reservations, Today's & Monthly Revenue (BDT ৳), Occupancy Rate %, revenue trend charts, and room type distribution charts. |
| **`/services`** | [`ServicesPage.tsx`](client/src/pages/ServicesPage.tsx) | **Hotel Service Desk**: Catalog of hotel services (Express Laundry, Luxury Spa, Airport Transfer, Gourmet Room Service) with price management and a service assignment modal for ordering services to active guest stays. |
| **`/billing`** | [`BillingPage.tsx`](client/src/pages/BillingPage.tsx) | **Billing & Invoices**: Master billing ledger displaying invoice numbers, room charges, service charges, taxes, discounts, final BDT totals, payment status (`Paid`, `Pending`, `Cancelled`), and printable invoice view. |
| **`/employees`** | [`EmployeesPage.tsx`](client/src/pages/EmployeesPage.tsx) | **Employee HR Management**: Staff directory for managing hotel personnel with System Access Roles (`User`, `Admin`), username credentials, password setup, salary (BDT ৳), joining date, employment status (`Active`, `Inactive`, `On Leave`), and add/edit employee modals. |
| **`/reports`** | [`ReportsPage.tsx`](client/src/pages/ReportsPage.tsx) | **System Analytics & Reports**: Tabbed report suite providing data insights on Highest-Spending Guests, Upcoming Check-Ins, Hotel Occupancy %, and Employee Salary Expenses. |
| **`/settings`** | [`SettingsPage.tsx`](client/src/pages/SettingsPage.tsx) | **System Settings**: Configuration page for tax rates, default currency (BDT ৳), stay policies, notification preferences, and database connectivity health status. |
| **`/users`** | [UserManagementPage.tsx](client/src/pages/UserManagementPage.tsx) | Search accounts, manage roles and bans, revoke sessions, moderate reservations and groups, review audit and security activity, and export CSVs. |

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
| **Backend** | Python 3.10+, FastAPI, Uvicorn, JWT Authentication, python-dotenv |
| **Database** | MySQL / MariaDB (via PyMySQL) |
| **Tooling** | Concurrently, Vite HMR, TypeScript Compiler (`tsc`) |

---

## 🚀 Quick Start Guide

Install Node.js, Python 3.10 or newer, and MySQL or MariaDB. Run the commands below from the project root.

### 1. Download the project

Clone the repository, or download and extract the ZIP from GitHub and open the extracted folder in VS Code.

```bash
git clone https://github.com/ashiq547/Hotel-WEB-application.git
cd Hotel-WEB-application
```

### 2. Install dependencies and copy the environment template

**Windows PowerShell**

```powershell
npm.cmd install
npm.cmd --prefix client install
python -m venv server/.venv
.\server\.venv\Scripts\python.exe -m pip install -r server/requirements.txt
Copy-Item server/.env.example server/.env
```

**macOS or Linux**

```bash
npm install
npm --prefix client install
python3 -m venv server/.venv
server/.venv/bin/python -m pip install -r server/requirements.txt
cp server/.env.example server/.env
```

### 3. Configure MySQL and seed an empty database

Start MySQL and edit `server/.env`. Set the database connection details and distinct, persistent random values for `JWT_SECRET` and `PEPPER`. Production requires at least 32 characters for each. Set `LEGACY_PEPPER` if the previous bcrypt hashes used a different pepper.

For a new database, set distinct `DEMO_ADMIN_PASSWORD` and `DEMO_GUEST_PASSWORD` values. Passwords must be 8 to 128 characters and contain at least one letter and one number. Run the initializer once.

```powershell
npm.cmd run db:init
```

On macOS or Linux use `npm run db:init`. The initializer stops if the chosen database already has tables. If you already have a database for this project, skip initialization and point `server/.env` to it.

### 4. Start React and FastAPI

```powershell
npm.cmd run dev
```

On macOS or Linux use `npm run dev`. Open the **Local** URL printed by Vite, usually `http://localhost:3000`. Keep the terminal and MySQL running. Press `Ctrl+C` to stop the app.

FastAPI defaults to port `5001`. If you set `PORT` in `server/.env`, Vite forwards `/api` requests to that port. The API docs are at `http://localhost:<PORT>/docs`.

---

## Demo accounts

Use the separately supplied credentials for the demo accounts. Keep passwords out of version control.

| Account ID | Username | Login role | Sign-in route |
| --- | --- | --- | --- |
| Employee 1 | `admin` | Admin | `/login` |
| Employee 3 | `admin2` | Admin | `/login` |
| Employee 2 | `receptionist` | User (Receptionist designation) | `/login` |
| Guest 1 | `tanvir` | User | `/guest-login` |
| Guest 2 | `nusrat` | User | `/guest-login` |
| Guest 3 | `arif` | User | `/guest-login` |

For a fresh local database, put your chosen passwords in `server/.env` before running the initializer. The following values are examples for a disposable local database.

```dotenv
DEMO_ADMIN_PASSWORD=LocalAdmin2026
DEMO_GUEST_PASSWORD=LocalGuest2026
```

Sign in as `admin` with the value of `DEMO_ADMIN_PASSWORD` or as `tanvir` with the value of `DEMO_GUEST_PASSWORD`.

Admins can create staff accounts under `/employees` and manage account roles under `/users`. The login roles are **User** and **Admin**. Employee designations and hotel membership labels are separate.

### Deployment and persistence checks

Keep the API connected to the same external MySQL database across releases. Configure `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` in the API environment. Leave `VITE_API_URL` unset when using the same-origin `/api` proxy. For a separate API origin, include the `/api` suffix in the build variable and allow the frontend origin in `CORS_ORIGINS`.

Run `python -m pytest -q` from `server` with the backend virtual environment active. The group workflow test uses a temporary SQLite file and a new connection per request. It substitutes test identities and does not verify deployed logins or MySQL locking.

To check a staging release, create a disposable group as a guest and add another guest as viewer. Rename it and sign out. Restart the API with the same database and sign in as the viewer. Verify the new name is visible and management actions are unavailable. Remove the viewer as owner, reload the viewer session to confirm access is gone, then delete the group and confirm it stays deleted after signing back in.

### Shared booking demo

Sign in through the guest portal and open [Booking groups](https://hotel-web-application-one.vercel.app/booking-groups). Select **Hotel 1 Demo Bookings**.

| Username | Group permission | What to demonstrate |
| --- | --- | --- |
| `tanvir` | Owner | Manage members, rename or delete the group, and manage reservations |
| `nusrat` | Creator | View and create shared reservations |
| `arif` | Coordinator | View, create, edit, and assign shared reservations to group members |

The Hotel 1 staff roster lists `receptionist` as **Member** and `admin2` as **Manager**. Reservation permissions for the demo come from the booking group.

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
