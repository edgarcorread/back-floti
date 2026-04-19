-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =============================================================
-- Table: Companies
-- =============================================================
CREATE TABLE public.companies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

-- =============================================================
-- Table: Company Members (Admins/Viewers del dashboard web)
-- =============================================================
CREATE TABLE public.company_members (
    auth_user_id UUID NOT NULL,
    company_id UUID NOT NULL REFERENCES public.companies(id),
    role TEXT DEFAULT 'admin' CHECK (role IN ('admin', 'viewer')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
    PRIMARY KEY (auth_user_id, company_id)
);

-- =============================================================
-- Table: Company Settings
-- =============================================================
CREATE TABLE public.company_settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    key TEXT NOT NULL UNIQUE,
    value JSONB NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now())
);

-- =============================================================
-- Table: Users (Conductores y Admins del bot)
-- =============================================================
CREATE TABLE public.users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL REFERENCES public.companies(id),
    telegram_id TEXT UNIQUE,
    phone_number TEXT,
    full_name TEXT NOT NULL,
    role TEXT DEFAULT 'driver' CHECK (role IN ('admin', 'driver')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now())
);

-- =============================================================
-- Table: Vehicles
-- =============================================================
CREATE TABLE public.vehicles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL DEFAULT '00000000-0000-0000-0000-000000000001' REFERENCES public.companies(id),
    plate TEXT NOT NULL UNIQUE,
    brand TEXT,
    line TEXT,
    model TEXT,
    location TEXT,
    status TEXT DEFAULT 'Activo',
    main_driver TEXT,
    image_url TEXT,
    current_odometer INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    oil_change_interval INTEGER DEFAULT 5000,
    alignment_interval INTEGER DEFAULT 10000,
    maintenance_config JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now())
);

-- =============================================================
-- Table: Driver Assignments
-- =============================================================
CREATE TABLE public.driver_assignments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL DEFAULT '00000000-0000-0000-0000-000000000001' REFERENCES public.companies(id),
    driver_id UUID REFERENCES public.users(id),
    vehicle_id UUID REFERENCES public.vehicles(id),
    role TEXT DEFAULT 'principal' CHECK (role IN ('principal', 'adicional')),
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()),
    is_active BOOLEAN DEFAULT TRUE
);

-- =============================================================
-- Table: Route Records (Inicio/Fin de recorrido)
-- =============================================================
CREATE TABLE public.route_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL DEFAULT '00000000-0000-0000-0000-000000000001' REFERENCES public.companies(id),
    driver_id UUID REFERENCES public.users(id),
    vehicle_id UUID REFERENCES public.vehicles(id),
    activity_type TEXT CHECK (activity_type IN ('start', 'end')),
    odometer INTEGER NOT NULL,
    photo_url TEXT,
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now())
);

-- =============================================================
-- Table: Fuel Records (Tanqueos)
-- =============================================================
CREATE TABLE public.fuel_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL DEFAULT '00000000-0000-0000-0000-000000000001' REFERENCES public.companies(id),
    driver_id UUID REFERENCES public.users(id),
    vehicle_id UUID REFERENCES public.vehicles(id),
    gallons NUMERIC(10, 2),
    cost_total NUMERIC(12, 2),
    price_per_gallon NUMERIC(10, 2),
    mileage INTEGER,
    station_name TEXT,
    photo_url TEXT,
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now())
);

-- =============================================================
-- Table: Verifications (Preoperacionales)
-- =============================================================
CREATE TABLE public.verifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL DEFAULT '00000000-0000-0000-0000-000000000001' REFERENCES public.companies(id),
    driver_id UUID REFERENCES public.users(id),
    vehicle_id UUID REFERENCES public.vehicles(id),
    passed BOOLEAN,
    comments TEXT,
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now())
);

-- =============================================================
-- Table: Verification Details (Respuestas individuales)
-- =============================================================
CREATE TABLE public.verification_details (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID DEFAULT '00000000-0000-0000-0000-000000000001' REFERENCES public.companies(id),
    verification_id UUID REFERENCES public.verifications(id),
    question_text TEXT NOT NULL,
    answer TEXT CHECK (answer IN ('BIEN', 'MAL', 'N/A')),
    is_critical BOOLEAN DEFAULT FALSE
);

-- =============================================================
-- Table: Maintenance Rules
-- =============================================================
CREATE TABLE public.maintenance_rules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID REFERENCES public.companies(id),
    name TEXT NOT NULL,
    interval_km INTEGER NOT NULL,
    description TEXT,
    action_type TEXT DEFAULT 'maintenance' CHECK (action_type IN ('inspection', 'adjustment', 'maintenance', 'replacement')),
    secondary_interval_km INTEGER,
    interval_months INTEGER
);

-- =============================================================
-- Table: Maintenance Alerts
-- =============================================================
CREATE TABLE public.maintenance_alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL DEFAULT '00000000-0000-0000-0000-000000000001' REFERENCES public.companies(id),
    vehicle_id UUID REFERENCES public.vehicles(id),
    rule_id UUID REFERENCES public.maintenance_rules(id),
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'scheduled', 'resolved')),
    alert_level TEXT DEFAULT 'warning' CHECK (alert_level IN ('critical', 'warning', 'ok')),
    triggered_at_km INTEGER,
    km_remaining INTEGER,
    last_service_km INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now())
);

-- =============================================================
-- Table: Maintenance Logs
-- =============================================================
CREATE TABLE public.maintenance_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID REFERENCES public.companies(id),
    vehicle_id UUID REFERENCES public.vehicles(id),
    manager_id UUID REFERENCES public.users(id),
    mileage_at_event NUMERIC NOT NULL,
    activity_performed TEXT NOT NULL,
    workshop_name TEXT NOT NULL,
    observations TEXT,
    document_url TEXT,
    status_change_date TIMESTAMP WITH TIME ZONE DEFAULT now(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

-- =============================================================
-- Table: Incidents
-- =============================================================
CREATE TABLE public.incidents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID REFERENCES public.companies(id),
    vehicle_id UUID REFERENCES public.vehicles(id),
    driver_id UUID REFERENCES public.users(id),
    event_date DATE NOT NULL,
    event_time TIME NOT NULL,
    event_type TEXT NOT NULL,
    component_affected TEXT,
    observations TEXT,
    status TEXT DEFAULT 'open' CHECK (status IN ('open', 'reviewing', 'closed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

-- =============================================================
-- Table: Legal Documents (SOAT, Licencias, etc.)
-- =============================================================
CREATE TABLE public.legal_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID NOT NULL DEFAULT '00000000-0000-0000-0000-000000000001' REFERENCES public.companies(id),
    entity_type TEXT NOT NULL CHECK (entity_type IN ('vehicle', 'driver')),
    entity_id UUID NOT NULL,
    doc_type TEXT NOT NULL CHECK (doc_type IN ('SOAT', 'Tecno', 'Licencia', 'Otros', 'Tarjeta de Operación', 'Póliza')),
    expiration_date DATE NOT NULL,
    document_number TEXT,
    issuer TEXT,
    file_url TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    alert_sent BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

-- =============================================================
-- Seed: Empresa por defecto
-- (Ejecutar solo si es una instalación nueva)
-- =============================================================
-- INSERT INTO public.companies (id, name)
-- VALUES ('00000000-0000-0000-0000-000000000001', 'Mi Empresa');