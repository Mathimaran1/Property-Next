# 🏡 PropertyNest — Modern Property Rental & Management Platform

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React_19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL_15-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![MongoDB](https://img.shields.io/badge/MongoDB_6-4EA94B?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)

**PropertyNest** is an end-to-end full-stack property rental management platform built for tenants, landlords (sellers), and platform administrators. It streamlines the entire rental lifecycle: from discovering properties and scheduling virtual tour appointments to submitting rental applications, auto-generating lease agreements, and tracking maintenance requests.

---

## 📑 Table of Contents

- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Database Schema & Design](#-database-schema--design)
- [Tech Stack](#-tech-stack)
- [Repository Structure](#-repository-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Option 1: Quickstart with Docker Compose (Recommended)](#option-1-quickstart-with-docker-compose-recommended)
  - [Option 2: Manual Local Setup](#option-2-manual-local-setup)
- [Environment Variables](#-environment-variables)
- [Database Seeding & Admin Creation](#-database-seeding--admin-creation)
- [API Documentation](#-api-documentation)
- [Testing & Quality Assurance](#-testing--quality-assurance)
- [License](#-license)

---

## ✨ Key Features

### 👤 Role-Based Portals & Workflows

#### 🏠 Tenant Experience
- **Smart Property Search & Filtering**: Filter properties by city, property type, price ranges, and availability with instant sorting.
- **Rich Listing Details**: Comprehensive property descriptions, amenities checklist, multi-image galleries, and landlord profile cards.
- **One-Click Rental Applications**: Submit structured rental applications with employment details, requested lease duration, and target move-in dates.
- **Virtual Tours & Appointments**: Book property tour meetings with automated **Jitsi video meeting link generation** upon landlord confirmation.
- **Tenant Dashboard**: Real-time status tracking for active applications, approved lease agreements, scheduled appointments, and maintenance tickets.
- **Maintenance Requests**: Submit repair tickets with priority levels, categories, descriptions, and photographic evidence.

#### 🏢 Landlord / Seller Experience
- **Property Listing Management**: List new properties with detailed metadata, amenities, and photo uploads (pending admin moderation).
- **Application Review Pipeline**: Review tenant applications with one-click Approve/Reject.
  - *Automated Lease Creation*: Approving an application automatically generates a formalized lease contract and sets occupancy dates.
  - *Conflict Resolution*: Approving an application automatically rejects all conflicting pending applications for that property.
- **Maintenance Ticket Management**: Track and update status (`Open` → `In Progress` → `Resolved` → `Closed`) with required audit comments.
- **Seller Onboarding**: Tenants can apply for seller privileges by uploading ownership documentation and identity verification.

#### 🛡️ Administrator Oversight
- **Seller Verification**: Review and approve/reject seller upgrade requests. Approving automatically grants the `SELLER` role and publishes their listing.
- **Listing Moderation**: Approve, reject, or archive property listings across the platform.
- **Platform Analytics & Management**: Global view and control over all users, appointments, properties, and active leases.

---

## 🏛️ System Architecture

PropertyNest uses a 3-tier architecture with a reverse proxy layer, an asynchronous API backend, and a hybrid database architecture.

```mermaid
graph TB
    subgraph CLIENT["🌐 Client Browser"]
        REACT["React 19 + Vite<br/>React Router v7<br/>AuthContext Provider"]
    end

    subgraph PROXY["🔀 Reverse Proxy / Web Server"]
        NGINX["Nginx Proxy<br/>Port 80 / 443"]
    end

    subgraph BACKEND["⚙️ FastAPI Backend (Asynchronous)"]
        MAIN["main.py (Lifespan & Middlewares)"]
        AUTH["auth.py (JWT + Bcrypt)"]
        
        subgraph ROUTERS["API Routers"]
            R1["/api/auth"]
            R2["/api/properties"]
            R3["/api/applications"]
            R4["/api/seller-requests"]
            R5["/api/leases"]
            R6["/api/maintenance"]
            R7["/api/appointments"]
        end
        
        subgraph SERVICES["Service & Business Logic Layer"]
            SV1["AuthService"]
            SV2["PropertyService"]
            SV3["ApplicationService"]
            SV4["SellerService"]
            SV5["LeaseService"]
            SV6["MaintenanceService"]
            SV7["AppointmentService"]
        end
    end

    subgraph DATABASES["🗄️ Hybrid Database Persistence"]
        PG[("PostgreSQL 15<br/>Relational Engine (SQLAlchemy + Asyncpg)<br/>• Users & Roles<br/>• Properties<br/>• Applications & Leases<br/>• Appointments & Maintenance")]
        MONGO[("MongoDB 6<br/>Document Store (Beanie ODM + PyMongo)<br/>• Property Descriptions<br/>• Amenities Arrays<br/>• Image Gallery URLs<br/>• Inspection Reports")]
    end

    REACT -->|"HTTP Requests"| NGINX
    NGINX -->|"Static Assets"| REACT
    NGINX -->|"/api/*"| MAIN
    MAIN --> ROUTERS
    AUTH -.->|"Token Validation & RBAC"| ROUTERS
    ROUTERS --> SERVICES
    SERVICES -->|"Async SQL Queries"| PG
    SERVICES -->|"Document Operations"| MONGO
```

### 🔄 Request Lifecycle & Validation

```mermaid
sequenceDiagram
    autonumber
    actor Tenant as 🧑 Tenant
    participant Frontend as 💻 React App
    participant API as ⚡ FastAPI Backend
    participant Auth as 🔐 Auth Guard (JWT)
    participant Service as 💼 Business Service
    participant PG as 🐘 PostgreSQL
    participant Mongo as 🍃 MongoDB

    Tenant->>Frontend: Submit Rental Application
    Frontend->>API: POST /api/applications/ (Bearer Token)
    API->>Auth: Validate JWT & User Role (TENANT)
    Auth-->>API: Authorized User Context
    API->>Service: process_application(payload, user_id)
    Service->>PG: Validate Property Availability & Duplicate Check
    PG-->>Service: Valid
    Service->>PG: INSERT INTO applications (Status: PENDING)
    PG-->>Service: Application Created (ID: 101)
    Service-->>API: Application Response Payload
    API-->>Frontend: 201 Created JSON
    Frontend-->>Tenant: Display Confirmation & Status on Dashboard
```

---

## 🗄️ Database Schema & Design

PropertyNest utilizes a **Hybrid Database Strategy**:
- **PostgreSQL** enforces strict relational constraints, transactional ACID guarantees, and foreign keys for financial/contractual data (users, leases, applications, maintenance).
- **MongoDB** provides flexible schema storage for dynamic listing attributes (unstructured descriptions, amenities arrays, inspection logs, and image URLs).

```mermaid
erDiagram
    USERS ||--o{ USER_ROLES : "has roles"
    USERS ||--o{ PROPERTIES : "owns"
    USERS ||--o{ APPLICATIONS : "submits"
    USERS ||--o{ APPOINTMENTS : "books"
    USERS ||--o{ SELLER_REQUESTS : "submits"
    PROPERTIES ||--o{ APPLICATIONS : "receives"
    PROPERTIES ||--o{ LEASES : "generates"
    PROPERTIES ||--o{ APPOINTMENTS : "linked to"
    APPLICATIONS ||--o| LEASES : "creates on approval"
    LEASES ||--o{ MAINTENANCE_REQUESTS : "has"

    USERS {
        int id PK
        string full_name
        string email UK
        string password
        boolean is_active
        timestamp created_at
    }

    USER_ROLES {
        int id PK
        int user_id FK
        string role "TENANT | SELLER | ADMIN"
    }

    PROPERTIES {
        int id PK
        int owner_id FK
        string title
        string city
        string property_type
        int bedrooms
        int bathrooms
        numeric monthly_rent
        string status "PENDING | PUBLISHED | REJECTED | ARCHIVED"
        boolean is_available
    }

    APPLICATIONS {
        int id PK
        int property_id FK
        int applicant_id FK
        string full_name
        string email
        date move_in_date
        int lease_duration
        string status "PENDING | APPROVED | REJECTED"
    }

    LEASES {
        int id PK
        int property_id FK
        int tenant_id FK
        int owner_id FK
        int application_id FK
        date start_date
        date end_date
        numeric monthly_rent
        string status "ACTIVE | TERMINATED | EXPIRED"
    }

    MAINTENANCE_REQUESTS {
        int id PK
        int lease_id FK
        int property_id FK
        int tenant_id FK
        string title
        string category
        string priority "LOW | MEDIUM | HIGH | URGENT"
        string status "OPEN | IN_PROGRESS | RESOLVED | CLOSED"
    }

    APPOINTMENTS {
        int id PK
        int user_id FK
        int property_id FK
        int owner_id FK
        string purpose
        date preferred_date
        string status "PENDING | CONFIRMED | REJECTED | COMPLETED"
        string meet_url
    }

    SELLER_REQUESTS {
        int id PK
        int user_id FK
        string full_name
        string property_title
        string district
        string status "PENDING | APPROVED | REJECTED"
    }
```

---

## 🛠️ Tech Stack

| Domain | Technology | Description |
|---|---|---|
| **Frontend UI** | **React 19**, **Vite** | Modern, fast component rendering and state management |
| **Routing & State** | **React Router v7**, React Context | Client-side routing and global `AuthContext` |
| **Styling** | **Tailwind CSS**, PostCSS | Responsive design, accessible UI patterns |
| **HTTP Client** | **Axios** | Interceptor-configured API client |
| **Backend API** | **FastAPI** (Python 3.12) | High-performance asynchronous REST API |
| **Relational ORM** | **SQLAlchemy 2.0** + **Asyncpg** | Async database access & migrations |
| **Document ODM** | **Beanie ODM** + **Motor** / **PyMongo** | Async MongoDB object-document mapping |
| **Data Validation** | **Pydantic v2** | Request validation and response shape serialization |
| **Authentication** | **PyJWT** + **Bcrypt** | Stateless JSON Web Tokens with salted password hashing |
| **Video Calls** | **Jitsi Meet Integration** | Dynamic video room creation for tour appointments |
| **Databases** | **PostgreSQL 15** & **MongoDB 6** | Dual relational and document storage |
| **Containerization**| **Docker**, **Docker Compose** | Multi-service orchestration |
| **Reverse Proxy** | **Nginx** | Reverse proxy and production static asset serving |
| **Testing** | **Pytest**, **Pytest-Asyncio**, **HTTPX** | Comprehensive asynchronous integration testing |

---

## 📂 Repository Structure

```text
property_nest/
├── app/                             # FastAPI Backend Application
│   ├── main.py                      # App entry point, lifespan, CORS, route registration
│   ├── auth.py                      # JWT generation, token verification, bcrypt hashing
│   ├── database/
│   │   └── connection.py            # PostgreSQL (async/sync) & MongoDB Beanie initialization
│   ├── models/
│   │   ├── pg_models.py             # SQLAlchemy relational database models
│   │   └── mongo_models.py          # Beanie document models for property details
│   ├── schemas/                     # Pydantic validation and schema models
│   ├── routes/                      # Route controllers (/auth, /properties, /applications, etc.)
│   └── services/                    # Core business logic and database transaction layer
├── frontend/                        # React Single Page Application (Vite)
│   ├── public/                      # Static assets and icons
│   └── src/
│       ├── components/              # Reusable UI components (Navbar, Cards, Modals)
│       ├── hooks/                   # Custom React hooks (useAuth, AuthProvider)
│       ├── pages/                   # Views (Home, Search, Details, Dashboards, Seller Form)
│       ├── services/api.js          # Centralized API service with Axios instance
│       └── App.jsx                  # Main route declaration and layout wrapper
├── alembic/                         # Database schema migrations
├── scripts/                         # Database seeding, admin creation, verification scripts
│   ├── async_clean_and_seed.py      # Async test data seeding script
│   ├── create_admin.py              # CLI helper to provision an administrator user
│   ├── reset_db.py                  # Database reset script
│   └── verify_requirements.sh       # Automated endpoint & requirements verification
├── tests/                           # Pytest test suite (asynchronous API integration tests)
├── uploads/                         # Local storage for images and verification documents
├── .env.example                     # Environment configuration template
├── docker-compose.yml               # Multi-container orchestration specification
├── Dockerfile                       # Backend container definition
├── Dockerfile.postgres              # PostgreSQL custom container setup
├── Dockerfile.mongo                 # MongoDB custom container setup
├── nginx.conf                       # Production Nginx reverse proxy configuration
├── requirements.txt                 # Python dependencies
└── setup.sh                         # Automated deployment script for Linux/Ubuntu
```

---

## 🚀 Getting Started

### Prerequisites

Ensure you have the following installed on your machine:
- **Python 3.12+**
- **Node.js 18+** & **npm**
- **PostgreSQL 15+**
- **MongoDB 6+** *(or MongoDB Atlas connection string)*
- **Docker & Docker Compose** *(optional, for containerized execution)*

---

### Option 1: Quickstart with Docker Compose (Recommended)

Run the entire platform (PostgreSQL, MongoDB, and Backend API) with one command:

```bash
# 1. Clone the repository
git clone https://github.com/sriram53-codincity/PropertyNest.git
cd PropertyNest

# 2. Build and run containers
docker-compose up --build
```

- **Backend API**: `http://localhost:8000`
- **Interactive Swagger Docs**: `http://localhost:8000/docs`
- **PostgreSQL**: `localhost:5432`
- **MongoDB**: `localhost:27017`

---

### Option 2: Manual Local Setup

#### 1. Clone the Repository
```bash
git clone https://github.com/sriram53-codincity/PropertyNest.git
cd PropertyNest
```

#### 2. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your database credentials:
```bash
cp .env.example .env
```

#### 3. Set Up the Backend
```bash
# Create and activate a Python virtual environment
python -m venv .venv

# On Linux/macOS:
source .venv/bin/activate

# On Windows (PowerShell):
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

#### 4. Initialize the Databases
Make sure PostgreSQL and MongoDB services are running locally, then create the database:
```bash
createdb homelease
```

#### 5. Run Database Seeding & Admin Creation (Optional)
```bash
# Seed initial test data (properties, users, applications)
python -m scripts.async_clean_and_seed

# Create an administrator account
python -m scripts.create_admin
```

#### 6. Launch the FastAPI Backend
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
API server will be live at `http://localhost:8000`.

#### 7. Set Up & Launch the Frontend
In a separate terminal:
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## ⚙️ Environment Variables

The application is configured using variables in `.env`:

| Variable | Type | Description | Default / Example |
|---|---|---|---|
| `PG_HOST` | `string` | PostgreSQL database host | `localhost` |
| `PG_PORT` | `integer` | PostgreSQL port | `5432` |
| `PG_DATABASE` | `string` | PostgreSQL database name | `homelease` |
| `PG_USER` | `string` | PostgreSQL username | `postgres` |
| `PG_PASSWORD` | `string` | PostgreSQL user password | `your_secure_password` |
| `MONGO_URL` | `string` | MongoDB connection URI | `mongodb://localhost:27017/homelease` |
| `MONGO_DB` | `string` | MongoDB database name | `homelease` |
| `SECRET_KEY` | `string` | Cryptographic secret key for signing JWT tokens | `min-32-chars-random-secret` |
| `UPLOAD_DIR` | `string` | Path for uploaded media and document files | `uploads` |

---

## 📚 API Documentation

FastAPI automatically generates interactive OpenAPI documentation:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc UI**: `http://localhost:8000/redoc`

### Primary API Endpoints

#### 🔑 Authentication & Users (`/api/auth`)
| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/api/auth/register` | Register new user (defaults to `TENANT` role) | Public |
| `POST` | `/api/auth/login` | Authenticate user & receive JWT access token | Public |
| `GET` | `/api/auth/me` | Retrieve profile and roles of authenticated user | Authenticated |

#### 🏡 Property Management (`/api/properties`)
| Method | Endpoint | Description | Access |
|---|---|---|---|
| `GET` | `/api/properties/` | Search & filter published properties | Public |
| `POST` | `/api/properties/` | Create a new property listing (starts in `PENDING`) | Seller / Admin |
| `GET` | `/api/properties/{id}` | Retrieve comprehensive property details | Public |
| `PUT` | `/api/properties/{id}` | Update listing details or status | Owner / Admin |
| `DELETE`| `/api/properties/{id}` | Remove property listing & associated document store | Owner / Admin |
| `POST` | `/api/properties/{id}/images` | Upload image files for property gallery | Owner / Admin |

#### 📝 Rental Applications (`/api/applications`)
| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/api/applications/` | Submit a rental application for a property | Tenant |
| `GET` | `/api/applications/` | List applications (filtered by caller role) | Authenticated |
| `PUT` | `/api/applications/{id}/status` | Approve or reject application (auto-creates lease) | Property Owner |
| `DELETE`| `/api/applications/{id}` | Withdraw a pending application | Applicant |

#### 📄 Leases (`/api/leases`)
| Method | Endpoint | Description | Access |
|---|---|---|---|
| `GET` | `/api/leases/` | Retrieve active leases associated with the user | Tenant / Seller / Admin |
| `GET` | `/api/leases/{id}` | Retrieve lease details and terms | Tenant / Seller / Admin |

#### 🛠️ Maintenance Requests (`/api/maintenance`)
| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/api/maintenance/` | Raise a maintenance issue for a leased property | Tenant |
| `GET` | `/api/maintenance/` | List maintenance tickets (tenant or owner view) | Authenticated |
| `PUT` | `/api/maintenance/{id}/status` | Update ticket status with mandatory resolution notes | Owner / Admin |

#### 📅 Appointments & Virtual Tours (`/api/appointments`)
| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/api/appointments/` | Schedule a property tour or consultation | Tenant |
| `GET` | `/api/appointments/` | List appointments by role | Authenticated |
| `PUT` | `/api/appointments/{id}/status`| Confirm/Reject appointment (auto-creates Jitsi link) | Owner / Admin |
| `DELETE`| `/api/appointments/{id}` | Cancel a pending appointment | Applicant |

#### 🏷️ Seller Applications (`/api/seller-requests`)
| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/api/seller-requests/` | Submit documents to upgrade to a Seller | Tenant |
| `GET` | `/api/seller-requests/` | List seller upgrade requests | User / Admin |
| `PUT` | `/api/seller-requests/{id}/status` | Approve/Reject seller onboarding | Admin |

---

## 🧪 Testing & Quality Assurance

PropertyNest includes test suites and validation scripts.

### Run Async API Tests with Pytest
```bash
pytest tests/ -v
```

### Run Requirements Verification Script
```bash
chmod +x scripts/verify_requirements.sh
./scripts/verify_requirements.sh
```

### Run Frontend Linter
```bash
cd frontend
npm run lint
```

---

## 📄 License

This project was built for the **PACE 2026 Hackathon (Track 1)**.
Licensed under the [MIT License](LICENSE).
