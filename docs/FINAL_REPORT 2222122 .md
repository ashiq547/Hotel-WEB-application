Independent University, Bangladesh  
CSE309 Web Application & Internet

# Final Project Submission Report

**Submitted by:**  
Name: Ashiqur Rahman Sajid  
Student ID: 2222122  
Section: 5  
Team Number: Alone work

Project Title: Hotel Management and Guest Reservation System  
Vercel URL: https://hotel-web-application-one.vercel.app/  
GitHub Repository: https://github.com/ashiq547/Hotel-WEB-application

**Submitted To:**  
Sayef Reyadh  
Adjunct Lecturer  
Department of Computer Science & Engineering  
Independent University, Bangladesh

Semester: Autumn 2026  
Date of Submission: 28 November 2026

## Table of Contents
- [1. Executive Summary](#1-executive-summary)
- [Part A. Product Requirements (PRD)](#part-a-product-requirements-prd)
- [Part B. Software Requirements (SRS)](#part-b-software-requirements-srs)
- [Part C. Technical Design (TDD)](#part-c-technical-design-tdd)
- [Part D. Evidence](#part-d-evidence-screenshots-of-the-running-application)
- [Part E. Project Management and Conclusion](#part-e-project-management-and-conclusion)
- [Appendix](#appendix-test-accounts-and-video-demo)

**List of figures and screenshots:** Figures 1–7 (architecture, use cases, ER, JWT sequence, authorisation, admin pages, deployment); screenshots S01–S05, S10, S11, S13, S15, S17.

## 1. Executive Summary

### 1.1 Project overview
The Hotel Management and Guest Reservation System (**Hotel.com**) lets visitors browse hotels and rooms in Bangladesh, lets guests register, reserve and share bookings in groups, and lets administrators manage hotels, rooms, staff, services, bills and accounts.

**Stack:** React with TypeScript (Vite), Python FastAPI, MySQL, Vercel.

### 1.2 What was built since the mid assessment
- JWT authentication with refresh-token rotation, logout and session revocation.
- Role based access control with ownership rules, hotel membership and booking group permissions.
- Administration dashboard with accounts, reservations, booking groups, activity, security and CSV export.
- Audit logging, brute-force protection and deployment on Vercel.

### 1.3 Live links
*Table 1: links*

| Item | Link |
|---|---|
| GitHub repository | https://github.com/ashiq547/Hotel-WEB-application |
| Vercel frontend | https://hotel-web-application-one.vercel.app/ |
| API | https://hotel-api-pearl.vercel.app/ |
| API docs | https://hotel-api-pearl.vercel.app/docs |
| Video demo | https://youtu.be/FT0PDIx4z1U |

## Part A. Product Requirements (PRD)

### A1. Problem Statement
Travellers need to compare hotels, rooms and prices before booking, and hotels need accurate room, reservation and billing records. Where this is handled by phone calls and manual records, information goes out of date, rooms are hard to compare and guest data is easy to lose or expose.

### A2. Users and Roles
*Table 2: users and roles*

| Role | Who | Main tasks | Must never |
|---|---|---|---|
| Visitor | Not signed in | Browse hotels and rooms, register | Read guest data |
| User | Guest (or staff without admin rights) | Guests reserve rooms and view own bills | Read another user's records |
| Group owner / member | Guest in a booking group | Share and manage reservations | Exceed the granted permission |
| Admin | System administrator | Manage hotels, staff and accounts | Ban an admin or change own role |

### A3. Goals and Success Measures
*Table 3: goals*

| Goal | Measure (yes/no) |
|---|---|
| Browse hotels | Visitor sees hotels with location, rating and price |
| Reserve rooms | Reservation is created and the room is reserved |
| Security: data isolation | A user cannot read another user's reservation |
| Security: short, revocable sessions | Access token lives at most 15 minutes; revoked sessions get 401 |
| Security: brute force | Account is limited after 5 failed logins in 15 minutes |

### A4. Scope and Non-Goals
**In scope:** authentication, RBAC, booking groups, admin dashboard, audit log, deployment, hotels, rooms, reservations, services and billing.  
**Out of scope:** online payment gateway and native mobile apps, to keep the project manageable.  
**Assumptions and constraints:** modern browser, Vercel serverless hosting, one developer, course deadline.

### A5. User Stories
*Table 4: user stories*

| ID | Story |
|---|---|
| US-01 | As a visitor, I want to register so that I can book a room. |
| US-02 | As a user, I want to sign in and stay signed in so that I do not retype my password often. |
| US-03 | As a user, I want to revoke my sessions so that a lost device loses access. |
| US-04 | As a guest, I want to see only my reservations so that my data stays private. |
| US-05 | As a group owner, I want to give members a permission level so that they can only do what I allow. |
| US-06 | As a group coordinator, I want to assign a shared reservation so that everyone knows who it is for. |
| US-07 | As a hotel manager, I want to manage my hotel so that its details stay accurate. |
| US-08 | As a admin, I want to ban a user with a reason so that abuse can be stopped. |
| US-09 | As a admin, I want to read the activity log so that I can see what happened. |
| US-10 | As a admin, I want to export records as CSV so that I can report them. |
| US-11 | As a admin, I want to see failed logins so that I can spot attacks. |

## Part B. Software Requirements (SRS)

### B1. Introduction
This part states what the system shall do, for the instructor and developers.

| Term | Meaning |
|---|---|
| JWT | Signed JSON Web Token |
| Access token | Short-lived token sent with requests |
| Refresh token | Random value in an httpOnly cookie used to get a new access token |
| RBAC / role / permission | Access control by role; role name; allowed action |
| Audit log | Table of security-relevant events |

References: RFC 7519, OWASP ASVS, FastAPI documentation.

### B2. Functional Requirements
*Table 5: FR-AUTH*

| ID | Requirement |
|---|---|
| FR-AUTH-01 | The system shall let a visitor register a guest account. |
| FR-AUTH-02 | The system shall provide separate guest and staff login. |
| FR-AUTH-03 | The system shall hash passwords with an HMAC pepper and bcrypt. |
| FR-AUTH-04 | The system shall issue HS256 access tokens that expire within 15 minutes. |
| FR-AUTH-05 | The system shall rotate the refresh token on each refresh. |
| FR-AUTH-06 | The system shall support logout, session listing and session revocation. |
| FR-AUTH-07 | The system shall limit login after 5 failures per account or 20 per IP in 15 minutes. |
| FR-AUTH-08 | The system shall support profile update and password change. |

*Table 6: FR-RBAC*

| ID | Requirement |
|---|---|
| FR-RBAC-01 | The system shall check roles and permissions on the server. |
| FR-RBAC-02 | The system shall restrict users to their own records. |
| FR-RBAC-03 | The system shall enforce viewer, creator, editor and coordinator group permissions. |
| FR-RBAC-04 | The system shall reserve group rename, delete and membership changes for the owner. |
| FR-RBAC-05 | The system shall stop an admin banning an admin or changing their own role. |
| FR-RBAC-06 | The system shall reject a banned user on the next request. |

*Table 7: FR-ADM*

| ID | Requirement |
|---|---|
| FR-ADM-01 | The system shall list accounts with search and filters. |
| FR-ADM-02 | The system shall let an admin ban and unban accounts, individually or in bulk. |
| FR-ADM-03 | The system shall provide activity log, security view and CSV export. |
| FR-ADM-04 | The system shall show overview statistics. |
| FR-ADM-05 | The system shall show account detail and revoke its sessions. |
| FR-ADM-06 | The system shall let an admin remove reservations and booking groups. |

*Table 8: FR-DOM*

| ID | Requirement |
|---|---|
| FR-DOM-01 | The system shall list hotels with location, rating and price. |
| FR-DOM-02 | The system shall list rooms with filters. |
| FR-DOM-03 | The system shall manage reservations, services and bills. |

### B3. Non-Functional Requirements
*Table 9*

| Area | Requirement |
|---|---|
| Security | Secrets in environment variables; generic login error "Invalid credentials" |
| Performance | Admin lists return 25 rows per page |
| Usability | Responsive layout with loading and error states |
| Reliability | Data persists in MySQL across restarts |
| Maintainability | One security module and pytest API tests |

### B4. Roles and Permission Matrix
*Table 10: endpoint groups by role*

| Endpoint group | Visitor | User | Group member | Group owner | Admin |
|---|---|---|---|---|---|
| Hotels and rooms (read) | yes | yes | yes | yes | yes |
| Hotels and rooms (write) | no | no | no | no | yes |
| Reservations | no | own | own | own | yes |
| Booking groups | no | own | by permission | own | no |
| Reports, users, admin | no | no | no | no | yes |

*Table 11: group permissions*

| Permission | Allows |
|---|---|
| viewer | read |
| creator | read, create |
| editor | read, create, update |
| coordinator | read, create, update, assign |
| owner only | rename, delete, add or remove members |

*Table 12: admin rules*

| Rule | Behaviour |
|---|---|
| Change own role | Refused |
| Ban another admin | Refused |
| Booking groups | Admin gets no group membership rights; can delete groups through moderation |

Hotel membership roles are Manager and Member. Receptionist is a staff designation; its account role is User.

### B5. Use Cases
*Figure 2: use case diagram*

```mermaid
flowchart LR
  U([User]) --> A(Log in and refresh)
  U --> B(Create reservation)
  O([Group owner]) --> C(Change member permission)
  U --> D(Denied action)
  AD([Admin]) --> E(Ban user)
  AD --> F(Read activity log)
```

*Table 13: use cases*

| Use case / actor | Precondition | Main flow | Errors | Postcondition |
|---|---|---|---|---|
| Log in and refresh / User | Account exists | 1. Submit credentials 2. Receive token and cookie 3. Refresh when expired | 401, 403, 429 | Session active |
| Create reservation / Guest | Signed in | 1. Choose room 2. Choose dates 3. Submit | 400, 401 | Reservation stored |
| Change member permission / Owner | Group exists | 1. Open group 2. Select guest 3. Save permission | 400, 403, 404 | Permission updated |
| Denied action / User | Signed in | 1. Call admin endpoint 2. Server checks permission | 403 | Nothing changes |
| Ban user / Admin | Target is not an admin | 1. Select account 2. Give reason 3. Ban | 403, 404 | Account banned |
| Read activity log / Admin | Signed in | 1. Open Activity 2. Filter | 401, 403 | No change |

### B6. Acceptance Criteria
*Table 14*

| Given | When | Then |
|---|---|---|
| An expired token | a protected request is made | 401 |
| A tampered token | it is sent | 401 |
| Guest A | requests Guest B's reservation | 404, no data returned |
| A viewer in a group | tries to rename it | 403 |
| A banned user | makes the next request | 403 |
| An admin | tries to ban an admin | refused |

### B7. Traceability Matrix
*Table 15*

| Requirement | Endpoint or module | Test | Screenshot |
|---|---|---|---|
| FR-AUTH-01 | POST /api/guests | — | S04 |
| FR-AUTH-02 | /api/auth/login, /guest-login | test_login_and_cookie | S05 |
| FR-AUTH-03 | security.py | test_bcrypt_legacy_and_unicode_compatibility | — |
| FR-AUTH-04 | security.py token() | test_invalid_tokens | — |
| FR-AUTH-05 | /api/auth/refresh | test_refresh_rotation | — |
| FR-AUTH-06 | /api/auth/logout, /sessions | test_revoked_session_rejects_access_token | — |
| FR-AUTH-07 | audit.py rate_limited() | — | — |
| FR-AUTH-08 | /update-profile, /change-password | test_profile_cannot_target_another_account | — |
| FR-RBAC-01 | security.py permit() | test_permissions_deny_admin_actions | — |
| FR-RBAC-02 | /api/reservations | test_guest_cannot_access_other_reservation | — |
| FR-RBAC-03 | groups.py group_guard() | test_booking_group_members_cannot_rename | — |
| FR-RBAC-04 | groups.py | test_booking_group_members_cannot_rename | — |
| FR-RBAC-05 | /api/users | test_admin_cannot_ban_an_admin, test_admin_cannot_change_own_role | — |
| FR-RBAC-06 | security.py current_user() | test_token_ban_and_role_are_authoritative | S13 |
| FR-ADM-01 | /api/admin/list/users | — | S11 |
| FR-ADM-02 | /api/admin/accounts/bulk/{action} | — | S13, S15 |
| FR-ADM-03 | /api/admin/list, /security, /export | test_guest_cannot_export_or_moderate | S15, S17 |
| FR-ADM-04 | /api/admin/overview, /api/reports/dashboard | — | S10, S11 |
| FR-ADM-05 | /api/admin/accounts/{kind}/{id} | — | — |
| FR-ADM-06 | /api/admin/moderate/{collection} | test_guest_cannot_export_or_moderate | — |
| FR-DOM-01 | GET /api/hotels | test_public_lists | S01, S02 |
| FR-DOM-02 | GET /api/rooms | test_public_lists | S03 |
| FR-DOM-03 | /api/reservations, /services, /bills | test_reservation_booking_reserves_room, test_bill_generation_computes_total_and_checkout | — |

## Part C. Technical Design (TDD)

### C1. Technology Stack
*Table 16*

| Component | Technology | Version | Reason |
|---|---|---|---|
| Frontend | React, TypeScript, Vite | ^18.2, ^5.9, ^8.2 | Typed components, fast builds |
| UI | Tailwind CSS, Phosphor Icons, Recharts | ^3.4, ^2.1, ^2.12 | Styling, icons, charts |
| HTTP client | Axios | ^1.6 | Interceptors for tokens |
| Backend | FastAPI, Uvicorn | >=0.121, >=0.30 | Validation and API docs |
| Database | MySQL / MariaDB | — | Relational data |
| Data access (no ORM) | PyMySQL | >=1.1 | Parameterised SQL |
| Password hashing | bcrypt | >=4.2 | Slow salted hash |
| JWT | PyJWT | >=2.9 | Signing and verification |
| Testing | pytest, httpx | >=8, >=0.27 | API tests |
| Hosting | Vercel | — | Frontend and API deployment |

### C2. System Architecture
*Figure 1*

```mermaid
flowchart LR
  B[Browser] -->|loads app| F[Vercel frontend]
  B -->|/api requests with Bearer token and refresh cookie| F
  F -->|rewrite /api| A[Vercel FastAPI]
  A -->|SQL| D[(MySQL)]
  A -->|events| L[(Audit_Event table)]
```

- **Browser to frontend (load):** Vercel serves the built React files. Unknown paths return `index.html`.
- **Browser to frontend (/api):** The access token travels in the Authorization header. The refresh cookie is sent only to `/api/auth`.
- **Frontend to API:** A rewrite forwards `/api` requests to the API project. The browser therefore uses one origin.
- **API to database:** The API runs parameterised SQL through PyMySQL. Roles, bans and sessions are read from the database.
- **API to audit log:** Security events are inserted into `Audit_Event`. The admin screens and rate limiter read them.

### C3. Backend and Frontend Structure
```
server/                      client/
├── app.py                   ├── src/
├── auth_api.py              │   ├── components/
├── api.py                   │   ├── context/
├── admin_api.py             │   ├── pages/
├── groups.py                │   ├── services/
├── security.py              │   ├── types/
├── audit.py                 │   ├── utils/
├── db.py                    │   └── App.tsx
├── schema.py                ├── package.json
├── permissions.json         └── vite.config.ts
├── scripts/
└── tests/
```
Routes are in `*_api.py`, `api.py` and `groups.py`; authentication and RBAC are in `security.py`; SQL is in the route modules and `queries.json`. On the frontend, pages are in `pages/`, the API client in `services/api.ts`, the authentication context in `context/AuthContext.tsx` and route guards in `App.tsx`.

### C4. Data Model
*Figure 3: ER diagram*

```mermaid
erDiagram
  Hotel ||--o{ Room : has
  Hotel ||--o{ Employee : employs
  Hotel ||--o{ Hotel_Member : has
  Employee ||--o{ Hotel_Member : joins
  Guest ||--o{ Reservation : makes
  Room ||--o{ Reservation : booked_in
  Reservation ||--o| Bill : billed_by
  Guest ||--o{ Service_Record : receives
  Service ||--o{ Service_Record : type_of
  Bill |o--o{ Service_Record : includes
  Guest ||--o{ Booking_Group : owns
  Booking_Group ||--o{ Booking_Member : has
  Guest ||--o{ Booking_Member : joins
  Booking_Group ||--o{ Shared_Reservation : shares
  Reservation ||--o| Shared_Reservation : shared_as
  Guest |o--o{ Shared_Reservation : assigned
  User_Account
  Refresh_Token
  Audit_Event
```
`User_Account`, `Refresh_Token` and `Audit_Event` refer to a guest or employee by type and ID, without a foreign key.

*Table 17: Hotel*

| Column | Type and constraints |
|---|---|
| Hotel_ID | INT AUTO_INCREMENT PRIMARY KEY |
| Hotel_Name | VARCHAR(100) NOT NULL |
| Address | VARCHAR(255) |
| City | VARCHAR(100) |
| Contact_Number | VARCHAR(20) |
| Star_Rating | TINYINT CHECK (Star_Rating BETWEEN 1 AND 5) |

*Table 18: Guest*

| Column | Type and constraints |
|---|---|
| Guest_ID | INT AUTO_INCREMENT PRIMARY KEY |
| Full_Name | VARCHAR(100) NOT NULL |
| Phone_Number | VARCHAR(20) NOT NULL |
| Email | VARCHAR(100) |
| Address | VARCHAR(255) |
| Nationality | VARCHAR(50) |
| Identification_Number | VARCHAR(50) NOT NULL UNIQUE |

*Table 19: Employee*

| Column | Type and constraints |
|---|---|
| Employee_ID | INT AUTO_INCREMENT PRIMARY KEY |
| Hotel_ID | INT NOT NULL |
| Full_Name | VARCHAR(100) NOT NULL |
| Role | VARCHAR(50) DEFAULT 'Receptionist' |
| Designation | VARCHAR(50) |
| Salary | DECIMAL(10,2) |
| Joining_Date | DATE |
| Employment_Status | VARCHAR(20) DEFAULT 'Active' CHECK (Employment_Status IN ('Active', 'Inactive', 'On Leave')) |
| Phone_Number | VARCHAR(20) UNIQUE |
| Email | VARCHAR(100) UNIQUE |
| Username | VARCHAR(100) UNIQUE |
| Password | VARCHAR(255) |
| (constraint/index) | CONSTRAINT fk_employee_hotel FOREIGN KEY (Hotel_ID) REFERENCES Hotel(Hotel_ID) |

*Table 20: Room*

| Column | Type and constraints |
|---|---|
| Room_ID | INT AUTO_INCREMENT PRIMARY KEY |
| Hotel_ID | INT NOT NULL |
| Room_Number | VARCHAR(20) NOT NULL |
| Room_Type | VARCHAR(30) NOT NULL CHECK (Room_Type IN ('Single', 'Double', 'Suite', 'Deluxe')) |
| Floor_Number | INT |
| Capacity | INT CHECK (Capacity > 0) |
| Nightly_Rate | DECIMAL(10,2) CHECK (Nightly_Rate >= 0) |
| Availability_Status | VARCHAR(20) DEFAULT 'Available' CHECK (Availability_Status IN ('Available', 'Reserved', 'Occupied', 'Maintenance')) |
| (constraint/index) | UNIQUE (Hotel_ID, Room_Number) |
| (constraint/index) | CONSTRAINT fk_room_hotel FOREIGN KEY (Hotel_ID) REFERENCES Hotel(Hotel_ID) |

*Table 21: Reservation*

| Column | Type and constraints |
|---|---|
| Reservation_ID | INT AUTO_INCREMENT PRIMARY KEY |
| Guest_ID | INT NOT NULL |
| Room_ID | INT NOT NULL |
| Booking_Date | DATE NOT NULL |
| Check_In_Date | DATE NOT NULL |
| Check_Out_Date | DATE NOT NULL |
| Reservation_Status | VARCHAR(20) DEFAULT 'Pending' CHECK (Reservation_Status IN ('Pending', 'Confirmed', 'Checked In', 'Checked Out', 'Cancelled')) |
| Number_of_Guests | INT NOT NULL CHECK (Number_of_Guests > 0) |
| (constraint/index) | CHECK (Check_Out_Date > Check_In_Date) |
| (constraint/index) | CONSTRAINT fk_reservation_guest FOREIGN KEY (Guest_ID) REFERENCES Guest(Guest_ID) |
| (constraint/index) | CONSTRAINT fk_reservation_room FOREIGN KEY (Room_ID) REFERENCES Room(Room_ID) |

*Table 22: Service*

| Column | Type and constraints |
|---|---|
| Service_ID | INT AUTO_INCREMENT PRIMARY KEY |
| Service_Type | VARCHAR(50) NOT NULL UNIQUE |

*Table 23: Bill*

| Column | Type and constraints |
|---|---|
| Bill_ID | INT AUTO_INCREMENT PRIMARY KEY |
| Reservation_ID | INT NOT NULL UNIQUE |
| Total_Amount | DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (Total_Amount >= 0) |
| Taxes | DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (Taxes >= 0) |
| Discounts | DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (Discounts >= 0) |
| Payment_Method | VARCHAR(30) CHECK (Payment_Method IS NULL OR Payment_Method IN ('Cash', 'Card', 'Mobile Banking', 'Bank Transfer')) |
| Payment_Status | VARCHAR(20) DEFAULT 'Pending' CHECK (Payment_Status IN ('Pending', 'Paid', 'Cancelled')) |
| (constraint/index) | CONSTRAINT fk_bill_reservation FOREIGN KEY (Reservation_ID) REFERENCES Reservation(Reservation_ID) |

*Table 24: Service_Record*

| Column | Type and constraints |
|---|---|
| Service_Record_ID | INT AUTO_INCREMENT PRIMARY KEY |
| Guest_ID | INT NOT NULL |
| Service_ID | INT NOT NULL |
| Bill_ID | INT |
| Service_Date | DATE NOT NULL |
| Quantity | INT NOT NULL DEFAULT 1 CHECK (Quantity > 0) |
| Charge | DECIMAL(10,2) NOT NULL CHECK (Charge >= 0) |
| (constraint/index) | CONSTRAINT fk_service_record_guest FOREIGN KEY (Guest_ID) REFERENCES Guest(Guest_ID) |
| (constraint/index) | CONSTRAINT fk_service_record_service FOREIGN KEY (Service_ID) REFERENCES Service(Service_ID) |
| (constraint/index) | CONSTRAINT fk_service_record_bill FOREIGN KEY (Bill_ID) REFERENCES Bill(Bill_ID) |

*Table 25: User_Account*

| Column | Type and constraints |
|---|---|
| User_Account_ID | INT AUTO_INCREMENT PRIMARY KEY |
| User_Type | VARCHAR(20) NOT NULL |
| User_Ref_ID | INT NOT NULL |
| Role | VARCHAR(30) NOT NULL DEFAULT 'User' |
| Banned | TINYINT(1) NOT NULL DEFAULT 0 |
| Banned_At | DATETIME NULL |
| Ban_Reason | VARCHAR(255) NULL |
| Banned_By | INT NULL |
| Created_At | TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP |
| (constraint/index) | UNIQUE KEY uniq_account (User_Type, User_Ref_ID) |

*Table 26: Refresh_Token*

| Column | Type and constraints |
|---|---|
| Token_ID | INT AUTO_INCREMENT PRIMARY KEY |
| User_Type | VARCHAR(20) NOT NULL |
| User_ID | INT NOT NULL |
| Token_Hash | CHAR(64) NOT NULL UNIQUE |
| User_Agent | VARCHAR(255) |
| IP_Address | VARCHAR(64) |
| Created_At | TIMESTAMP DEFAULT CURRENT_TIMESTAMP |
| Last_Used_At | TIMESTAMP DEFAULT CURRENT_TIMESTAMP |
| Expires_At | DATETIME NOT NULL |
| Revoked_At | DATETIME NULL |
| Replaced_By | CHAR(64) NULL |
| (constraint/index) | INDEX idx_user (User_Type, User_ID) |
| (constraint/index) | INDEX idx_hash (Token_Hash) |

*Table 27: Hotel_Member*

| Column | Type and constraints |
|---|---|
| Member_ID | INT AUTO_INCREMENT PRIMARY KEY |
| Hotel_ID | INT NOT NULL |
| Employee_ID | INT NOT NULL |
| Member_Role | VARCHAR(30) NOT NULL DEFAULT 'Member' |
| Added_By | INT NULL |
| Added_At | TIMESTAMP DEFAULT CURRENT_TIMESTAMP |
| (constraint/index) | UNIQUE KEY uniq_member (Hotel_ID, Employee_ID) |

*Table 28: Audit_Event*

| Column | Type and constraints |
|---|---|
| Event_ID | BIGINT AUTO_INCREMENT PRIMARY KEY |
| Event | VARCHAR(40) NOT NULL |
| Actor_Type | VARCHAR(20) |
| Actor_ID | INT |
| Subject | VARCHAR(255) |
| IP_Address | VARCHAR(64) |
| Browser | VARCHAR(255) |
| Created_At | TIMESTAMP DEFAULT CURRENT_TIMESTAMP |
| (constraint/index) | INDEX event_ip (Event, IP_Address, Created_At) |
| (constraint/index) | INDEX event_subject (Event, Subject, Created_At) |
| (constraint/index) | INDEX actor (Actor_Type, Actor_ID, Created_At) |

*Table 29: Booking_Group*

| Column | Type and constraints |
|---|---|
| Group_ID | INT AUTO_INCREMENT PRIMARY KEY |
| Name | VARCHAR(100) NOT NULL |
| Owner_ID | INT NOT NULL |
| Created_At | TIMESTAMP DEFAULT CURRENT_TIMESTAMP |
| (constraint/index) | FOREIGN KEY (Owner_ID) REFERENCES Guest(Guest_ID) ON DELETE CASCADE |

*Table 30: Booking_Member*

| Column | Type and constraints |
|---|---|
| Group_ID | INT NOT NULL |
| Guest_ID | INT NOT NULL |
| Permission | VARCHAR(20) NOT NULL |
| (constraint/index) | PRIMARY KEY (Group_ID, Guest_ID) |
| (constraint/index) | FOREIGN KEY (Group_ID) REFERENCES Booking_Group(Group_ID) ON DELETE CASCADE |
| (constraint/index) | FOREIGN KEY (Guest_ID) REFERENCES Guest(Guest_ID) ON DELETE CASCADE |

*Table 31: Shared_Reservation*

| Column | Type and constraints |
|---|---|
| Reservation_ID | INT PRIMARY KEY |
| Group_ID | INT NOT NULL |
| Assignee_ID | INT NULL |
| (constraint/index) | FOREIGN KEY (Reservation_ID) REFERENCES Reservation(Reservation_ID) ON DELETE CASCADE |
| (constraint/index) | FOREIGN KEY (Group_ID) REFERENCES Booking_Group(Group_ID) ON DELETE CASCADE |
| (constraint/index) | FOREIGN KEY (Assignee_ID) REFERENCES Guest(Guest_ID) ON DELETE SET NULL |

Newer account columns also include `Username` and `Password` for guests. Roles and bans are in `User_Account`, sessions in `Refresh_Token` (token hashes only), hotel membership in `Hotel_Member`, group permissions in `Booking_Member`, and activity in `Audit_Event`.

### C5. API Design
Paths start with `/api` (no version number). Errors use `{"error": "message"}`; validation errors add `details` and return 400. Interactive documentation lists request fields.

*Endpoint list*

| Method | Path | Auth | Permission | Body | Success | Errors |
|---|---|---|---|---|---|---|
| POST | /api/auth/login | None | Public | JSON | 200 | 400, 401, 403, 429 |
| POST | /api/auth/guest-login | None | Public | JSON | 200 | 400, 401, 403, 429 |
| POST | /api/auth/refresh | Refresh cookie | Valid session | — | 200 | 401, 403 |
| POST | /api/auth/logout | Cookie or Bearer | Any | — | 200 | — |
| GET | /api/auth/me | Bearer | Signed in (own data checks) | — | 200 | 401, 403 |
| GET | /api/auth/profile/{id} | Bearer | Signed in (own data checks) | — | 200 | 400, 401, 403, 404 |
| POST | /api/auth/update-profile | Bearer | Signed in (own data checks) | JSON | 200 | 400, 401, 403 |
| POST | /api/auth/change-password | Bearer | Signed in (own data checks) | JSON | 200 | 400, 401, 403, 429 |
| GET | /api/auth/sessions | Bearer | session:read:self | — | 200 | 401, 403 |
| DELETE | /api/auth/sessions/{id} | Bearer | session:revoke:self | — | 200 | 400, 401, 403, 404 |
| POST | /api/auth/sessions/revoke-all | Bearer | session:revoke:self | — | 200 | 401, 403 |
| GET | /api/hotels | None | Public | — | 200 | — |
| GET | /api/hotels/{id} | None | Public | — | 200 | 400, 404 |
| POST | /api/hotels | Bearer | hotel:create | JSON | 201 | 400, 401, 403 |
| PUT | /api/hotels/{id} | Bearer | room:update:owned | JSON | 200 | 400, 401, 403, 404 |
| DELETE | /api/hotels/{id} | Bearer | hotel:delete:any | — | 200 | 400, 401, 403, 404 |
| GET | /api/hotels/{id}/members | Bearer | hotel:read:members | — | 200 | 400, 401, 403, 404 |
| POST | /api/hotels/{id}/members | Bearer | hotel:manage:members | JSON | 201 | 400, 401, 403, 404 |
| DELETE | /api/hotels/{id}/members/{employeeId} | Bearer | hotel:manage:members | — | 200 | 400, 401, 403, 404 |
| GET | /api/rooms | None | Public | — | 200 | — |
| GET | /api/rooms/available | None | Public | — | 200 | — |
| POST | /api/rooms | Bearer | room:create | JSON | 201 | 400, 401, 403 |
| PUT | /api/rooms/{id} | Bearer | room:update:owned, room:update:any | JSON | 200 | 400, 401, 403, 404 |
| DELETE | /api/rooms/{id} | Bearer | room:delete:owned, room:delete:any | — | 200 | 400, 401, 403, 404 |
| GET | /api/guests/check-username | None | Public | — | 200 | — |
| GET | /api/guests | Bearer | guest:read:all | — | 200 | 401, 403 |
| GET | /api/guests/search | Bearer | guest:read:all | — | 200 | 401, 403 |
| GET | /api/guests/profile/{id} | Bearer | Signed in (own data checks) | — | 200 | 400, 401, 403, 404 |
| GET | /api/guests/{id} | Bearer | Signed in (own data checks) | — | 200 | 400, 401, 403, 404 |
| POST | /api/guests | None | Public | JSON | 201 | 400 |
| PUT | /api/guests/{id} | Bearer | guest:update:any | JSON | 200 | 400, 401, 403, 404 |
| DELETE | /api/guests/{id} | Bearer | guest:delete:any | — | 200 | 400, 401, 403, 404 |
| GET | /api/employees | Bearer | employee:read:all | — | 200 | 401, 403 |
| GET | /api/employees/{id} | Bearer | Signed in (own data checks) | — | 200 | 400, 401, 403, 404 |
| POST | /api/employees | Bearer | employee:create | JSON | 201 | 400, 401, 403 |
| PUT | /api/employees/{id} | Bearer | employee:update:any | JSON | 200 | 400, 401, 403, 404 |
| DELETE | /api/employees/{id} | Bearer | employee:delete:any | — | 200 | 400, 401, 403, 404 |
| GET | /api/reservations | Bearer | reservation:read:own, reservation:read:all | — | 200 | 401, 403 |
| GET | /api/reservations/{id} | Bearer | reservation:read:own, reservation:read:all | — | 200 | 400, 401, 403, 404 |
| POST | /api/reservations | Bearer | reservation:create:self, reservation:create:any | JSON | 201 | 400, 401, 403 |
| PUT | /api/reservations/{id} | Bearer | reservation:update:own, reservation:update:any | JSON | 200 | 400, 401, 403, 404 |
| DELETE | /api/reservations/{id} | Bearer | reservation:delete:own, reservation:delete:any | — | 200 | 400, 401, 403, 404 |
| GET | /api/services | Bearer | service:read | — | 200 | 401, 403 |
| POST | /api/services | Bearer | service:create | JSON | 201 | 400, 401, 403 |
| PUT | /api/services/{id} | Bearer | service:update | JSON | 200 | 400, 401, 403, 404 |
| DELETE | /api/services/{id} | Bearer | service:delete | — | 200 | 400, 401, 403, 404 |
| GET | /api/services/records | Bearer | service:read | — | 200 | 401, 403 |
| POST | /api/services/assign | Bearer | service:assign | JSON | 201 | 400, 401, 403 |
| POST | /api/services/records | Bearer | service:assign | JSON | 201 | 400, 401, 403 |
| GET | /api/bills | Bearer | bill:read:own, bill:read:all | — | 200 | 401, 403 |
| GET | /api/bills/{id} | Bearer | bill:read:own, bill:read:all | — | 200 | 400, 401, 403, 404 |
| PUT | /api/bills/{id} | Bearer | bill:update | JSON | 200 | 400, 401, 403, 404 |
| PATCH | /api/bills/{id} | Bearer | bill:update | JSON | 200 | 400, 401, 403, 404 |
| POST | /api/bills/generate | Bearer | bill:create | JSON | 200 | 400, 401, 403 |
| GET | /api/reports/dashboard | Bearer | report:read:basic | — | 200 | 401, 403 |
| GET | /api/reports/top-spenders | Bearer | report:read:basic | — | 200 | 401, 403 |
| GET | /api/reports/upcoming-checkins | Bearer | report:read:basic | — | 200 | 401, 403 |
| GET | /api/reports/employee-salary | Bearer | report:read:salary | — | 200 | 401, 403 |
| GET | /api/reports/occupancy | Bearer | report:read:basic | — | 200 | 401, 403 |
| GET | /api/users/me/permissions | Bearer | Signed in (own data checks) | — | 200 | 401, 403 |
| GET | /api/users | Bearer | user:read:all | — | 200 | 401, 403 |
| PUT | /api/users/{type}/{id}/role | Bearer | user:set:role | JSON | 200 | 400, 401, 403, 404 |
| POST | /api/users/{type}/{id}/ban | Bearer | user:ban | JSON | 200 | 400, 401, 403, 404 |
| POST | /api/users/{type}/{id}/unban | Bearer | user:unban | JSON | 200 | 400, 401, 403, 404 |
| GET | /api/booking-groups | Bearer | booking-group:use + group permission | — | 200 | 401, 403 |
| POST | /api/booking-groups | Bearer | booking-group:use + group permission | JSON | 201 | 400, 401, 403 |
| GET | /api/booking-groups/{id} | Bearer | booking-group:use + group permission | — | 200 | 400, 401, 403, 404 |
| PUT | /api/booking-groups/{id} | Bearer | booking-group:use + group permission | JSON | 200 | 400, 401, 403, 404 |
| DELETE | /api/booking-groups/{id} | Bearer | booking-group:use + group permission | — | 200 | 400, 401, 403, 404 |
| PUT | /api/booking-groups/{id}/members/{guest_id} | Bearer | booking-group:use + group permission | JSON | 200 | 400, 401, 403, 404 |
| DELETE | /api/booking-groups/{id}/members/{guest_id} | Bearer | booking-group:use + group permission | — | 200 | 400, 401, 403, 404 |
| PUT | /api/booking-groups/{id}/reservations/{reservation_id}/assignee | Bearer | booking-group:use + group permission | JSON | 200 | 400, 401, 403, 404 |
| GET | /api/admin/overview | Bearer | admin:overview | — | 200 | 401, 403 |
| GET | /api/admin/security | Bearer | admin:audit | — | 200 | 401, 403 |
| GET | /api/admin/accounts/{kind}/{id} | Bearer | user:read:all | — | 200 | 400, 401, 403, 404 |
| POST | /api/admin/accounts/{kind}/{id}/revoke | Bearer | admin:sessions | — | 200 | 400, 401, 403, 404 |
| POST | /api/admin/accounts/bulk/{action} | Bearer | user:ban | JSON | 200 | 400, 401, 403, 404 |
| POST | /api/admin/moderate/{collection} | Bearer | admin:content | JSON | 200 | 400, 401, 403, 404 |
| GET | /api/admin/export/{collection} | Bearer | admin:export | — | 200 | 400, 401, 403, 404 |
| GET | /api/admin/list/{collection} | Bearer | admin:overview | — | 200 | 400, 401, 403, 404 |

### C6. JWT Authentication Design
*Figure 4*

```mermaid
sequenceDiagram
  participant B as Browser
  participant A as API
  B->>A: Login
  A-->>B: Access token + httpOnly refresh cookie
  B->>A: Request with Bearer token
  A-->>B: 200
  B->>A: Request with expired token
  A-->>B: 401
  B->>A: POST /api/auth/refresh (cookie)
  A-->>B: New access token + new cookie
  B->>A: Old refresh value reused
  A-->>B: 401
  B->>A: Logout
  A-->>B: Session revoked, cookie cleared
```
*Table: token claims*

| Claim | Meaning |
|---|---|
| id, type | Account ID and Guest or Employee |
| role | User or Admin |
| sid | Session ID |
| name, username | Display values |
| iat, exp | Issued at and expiry |

- Algorithm HS256; the secret comes from `JWT_SECRET`.
- Access tokens last at most 15 minutes, limiting the value of a stolen token. Refresh sessions last 7 days by default.
- The access token is kept in memory. The refresh token is an httpOnly, SameSite=Lax cookie limited to `/api/auth`, and Secure in production. This reduces XSS theft and cross-site request risk.
- Every request checks signature, expiry, ban state and that the session is not revoked. The role is read from the database.
- On a 401 the frontend tries one refresh, then clears the session.

### C7. RBAC Design
*Figure 5*

```mermaid
flowchart LR
  T[Token] --> U[User, ban, session] --> R[Permission] --> O[Ownership] --> G[Hotel or group permission] --> H[Handler]
```
Roles are `User` and `Admin`. Permissions are strings such as `reservation:read:own` and `user:ban`, defined in `server/permissions.json`. Staff with role User get only profile and session permissions.

*Code excerpt: reusable check*

```python
def permissions_for(user):
    granted = ROLES.get(user['role'], [])
    if user['role'] == 'User' and user_type(user) == 'Employee':
        return [p for p in granted if p.startswith(('profile:', 'session:'))]
    return granted

def permit(*permissions):
    def check(user=Depends(current_user)):
        granted = permissions_for(user)
        if not set(permissions).intersection(granted):
            fail(403, 'Access forbidden: insufficient permissions')
        return user
    return check

def own(user, ident, label='Not found'):
    if user['role'] == 'User' and (user_type(user) != 'Guest' or str(user['id']) != str(ident)):
        fail(404, label)
```
Ownership is checked with the signed-in ID, and reservation lists are filtered for users. A new permission is added to `permissions.json` and required with `permit()`. Admins cannot ban admins or change their own role; banned users are rejected on the next request.

### C8. Admin Dashboard Design
*Figure 6*

```mermaid
flowchart LR
  D[Dashboard] --> R[/api/reports/dashboard/]
  A[Administration] --> O[/api/admin/overview/]
  A --> L[/api/admin/list/]
  A --> S[/api/admin/security/]
  A --> E[/api/admin/export/]
```
| Page / tab | Endpoints | Filters | Actions | Audit events |
|---|---|---|---|---|
| Dashboard | /api/reports/* | — | Refresh | — |
| Accounts | /api/admin/list/users, /accounts | search, role, status | details, ban, unban, revoke sessions | ban, unban, revoke_sessions |
| Reservations | /list/records, /moderate/records | search, status, group, guest | delete selected | delete_reservation |
| Booking groups | /list/groups, /moderate/groups | search, owner | delete selected | delete_group |
| Activity | /list/activity | search, event, IP, actor, date range | export | export |
| Security | /security | last 7 days | view failures by IP and account | — |

Lists are paginated at 25 rows. Bulk actions accept up to 100 IDs and run each item; they return a confirmation message, not affected and skipped counts. CSV export applies the same query filters and neutralises spreadsheet formulas.

### C9. Security Design and Threats
| Threat | Defence | Where |
|---|---|---|
| Password database leak | HMAC pepper + bcrypt | security.py |
| Stolen access token | 15-minute expiry, session check | security.py |
| Stolen refresh token | httpOnly cookie, hash stored, rotation, revocation | security.py, auth_api.py |
| Brute force | 5 per account / 20 per IP in 15 minutes | audit.py |
| Privilege escalation | Server permissions, database role | security.py |
| Other users' records | Ownership checks | security.py, api.py |
| XSS | React output escaping; access token in memory | client |
| CSRF | Bearer header; SameSite=Lax cookie | security.py |
| CORS misuse | Origin allow-list | app.py |
| Secrets in repository | Environment variables; .env.example has names only | server |
| SQL injection | Parameterised queries | db.py |
| Over-posting | Typed models and field checks | groups.py, api.py |

### C10. Deployment on Vercel
*Figure 7*

```mermaid
flowchart LR
  F[Frontend project] -->|/api rewrite| A[FastAPI project] --> D[(Hosted MySQL)]
```
The frontend builds with `npm --prefix client run build` into `client/dist`. It calls `/api`, which `vercel.json` rewrites to the API project (framework `fastapi`). Push to the connected repository or redeploy from Vercel to update.

| Variable | Purpose |
|---|---|
| DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME | Database connection |
| JWT_SECRET, JWT_EXPIRES_IN | Token signing and lifetime |
| PEPPER, LEGACY_PEPPER | Password hashing and migration |
| REFRESH_TTL_DAYS | Session lifetime |
| BCRYPT_ROUNDS | Hash cost |
| PORT, NODE_ENV, CORS_ORIGINS | Runtime and allowed origins |
| DEMO_GUEST_PASSWORD, DEMO_ADMIN_PASSWORD | Sample data setup |

### C11. Testing
Automated API tests use pytest with a mocked database (`npm run test:server`). The live site is checked manually.

*Tests and the requirements they check*

| Test | Requirement |
|---|---|
| test_login_and_cookie | FR-AUTH-02 |
| test_bcrypt_legacy_and_unicode_compatibility | FR-AUTH-03 |
| test_invalid_tokens | FR-AUTH-04 |
| test_refresh_rotation | FR-AUTH-05 |
| test_revoked_session_rejects_access_token | FR-AUTH-06 |
| test_profile_cannot_target_another_account | FR-AUTH-08 |
| test_permissions_deny_admin_actions | FR-RBAC-01 |
| test_guest_cannot_access_other_reservation | FR-RBAC-02 |
| test_booking_group_members_cannot_rename | FR-RBAC-03 |
| test_booking_group_members_cannot_rename | FR-RBAC-04 |
| test_admin_cannot_ban_an_admin, test_admin_cannot_change_own_role | FR-RBAC-05 |
| test_token_ban_and_role_are_authoritative | FR-RBAC-06 |
| test_guest_cannot_export_or_moderate | FR-ADM-03 |
| test_guest_cannot_export_or_moderate | FR-ADM-06 |
| test_public_lists | FR-DOM-01 |
| test_public_lists | FR-DOM-02 |
| test_reservation_booking_reserves_room, test_bill_generation_computes_total_and_checkout | FR-DOM-03 |

## Part D. Evidence: Screenshots of the Running Application
S15 was captured on an earlier local build.

### D1. User Side
![S01](screenshots/S01.png)

*S01: Live home page (FR-DOM-01)*

![S02](screenshots/S02.png)

*S02: Hotel list (FR-DOM-01)*

![S03](screenshots/S03.png)

*S03: Room inventory (FR-DOM-02)*

![S04](screenshots/S04.png)

*S04: Guest registration (FR-AUTH-01)*

![S05](screenshots/S05.png)

*S05: Staff sign-in (FR-AUTH-02)*

### D3. Admin Dashboard
![S10](screenshots/S10.png)

*S10: Overview statistics (FR-ADM-04)*

![S11](screenshots/S11.png)

*S11: Accounts list with filters (FR-ADM-01)*

![S13](screenshots/S13.png)

*S13: Banned account with reason (FR-ADM-02)*

![S15](screenshots/S15.png)

*S15: Activity log on local build (FR-ADM-03)*

*S17: the users CSV export lists nine accounts with type, ID, role, name and username. The contents are in the PDF report (FR-ADM-03).*

### D4. Deployment
Live API documentation: https://hotel-api-pearl.vercel.app/docs

## Part E. Project Management and Conclusion

### E1. How to Run and Test
1. Install Node.js, Python 3.9+ and MySQL or MariaDB.
2. Clone https://github.com/ashiq547/Hotel-WEB-application.
3. Install: `npm install`, `npm --prefix client install`, `pip install -r server/requirements.txt`.
4. Copy `server/.env.example` to `server/.env` and fill it, for example `DB_HOST=localhost`, `DB_PORT=3306`, `DB_NAME=your_database`, `JWT_SECRET=<32+ random characters>`, `PEPPER=<different 32+ random characters>`.
5. On an empty database run `npm run db:init`.
6. Run `npm run dev` (backend and frontend). Test with `npm run test:server`; build with `npm run build`.
7. Log in with an admin or user test account. The user IDs and passwords are in the PDF report (Appendix).

### E2. GitHub Work
| Item | Title or commit | Delivered |
|---|---|---|
| https://github.com/ashiq547/Hotel-WEB-application/issues/2 | 2 | — |
| https://github.com/ashiq547/Hotel-WEB-application/issues/5 | Connect Hotel Branches views to API | Hotel integration (listed open) |
| https://github.com/ashiq547/Hotel-WEB-application/issues/6 | Connect Room Inventory grid to API | Room integration (listed open) |
| https://github.com/ashiq547/Hotel-WEB-application/pull/11 | Prepare backend for Vercel deployment | Deployment preparation |
| commit 03b0193 | Harden auth | bcrypt + pepper, 15-minute JWTs |
| commit f75bf82 | Refresh-token sessions | Logout, sessions, password change |
| commit df157ce | DB-backed RBAC | Ownership, membership, bans |
| commit 4c9660e | Secure accounts, booking groups, administration | Groups and admin dashboard |

I worked alone; the commits are by AR Sajid. The listed security and admin commits are dated 27–28 November 2026.

### E3. Limitations
- The dashboard shows the same value for today's and monthly revenue while the chart is dated August 2026; this needs checking.
- The hotel search default dates (7–9 August) are in the past.
- Bulk actions do not report affected and skipped counts.
- Reuse of an old refresh token is rejected but does not revoke the whole session.

### E4. Future Work
1. Revoke the session on refresh-token reuse, to contain theft.
2. Report bulk affected and skipped counts, so admins can confirm results.
3. Fix the revenue figure and default dates, so data is correct.
4. Capture the remaining security screenshots, to evidence behaviour.

### E5. Sources, Libraries and Tools
AI tools (GitHub Copilot / Copilot SDK) were used for code inspection, debugging, test setup, and implementation guidance. I reviewed and verified the generated changes, ran builds and tests, and checked the application behaviour myself.

| Name | Used for |
|---|---|
| React, TypeScript, Vite, Tailwind CSS | Frontend |
| Axios, React Router, React Hook Form, Zod | Requests, routing, forms |
| Recharts, jsPDF, Phosphor Icons | Charts, PDF, icons |
| FastAPI, Uvicorn, PyMySQL | API and database |
| PyJWT, bcrypt, python-dotenv | Security and configuration |
| pytest, httpx | Tests |
| GitHub Copilot / Copilot SDK | AI assistance |

## Appendix. Test Accounts and Video Demo
Video demo: https://youtu.be/FT0PDIx4z1U

Test account user IDs and passwords are provided only in the PDF report.
