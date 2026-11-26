-- 03_requests.sql
-- Requests: an owner (or a new applicant) sends the data of a parcel or a building to the clerk,
-- either to register it or to update it. The register tables change only when a clerk approves.
-- Run after 01_schema.sql and 02_seed.sql. Runs once; all or nothing.

BEGIN;

CREATE TYPE public.request_type   AS ENUM ('new', 'update');
CREATE TYPE public.request_status AS ENUM ('pending', 'approved', 'rejected', 'cancelled');

-- ---------------------------------------------------------------- parcels
CREATE TABLE public.parcel_request (
    id               integer GENERATED ALWAYS AS IDENTITY CONSTRAINT parcel_request_pkey PRIMARY KEY,
    account_id       integer NOT NULL CONSTRAINT parcel_request_account_id_fkey REFERENCES public.account (id) ON DELETE RESTRICT,
    request_type     public.request_type   NOT NULL,
    status           public.request_status NOT NULL DEFAULT 'pending',
    -- update: the parcel to change. new: empty until approved, then the parcel that was created.
    parcel_id        integer CONSTRAINT parcel_request_parcel_id_fkey REFERENCES public.parcel (id) ON DELETE RESTRICT,
    -- only for new parcels, and optional: the number is confirmed by the clerk. An update never changes it.
    cadastral_number varchar(50),
    -- the proposed values (for an update: the complete new state)
    address          varchar(50)   NOT NULL,
    size_sqm         numeric(10,2) NOT NULL,
    land_use_id      integer NOT NULL CONSTRAINT parcel_request_land_use_id_fkey REFERENCES public.land_use (id) ON DELETE RESTRICT,
    note             varchar(1000),
    submitted_at     timestamptz NOT NULL DEFAULT now(),
    reviewed_by      integer CONSTRAINT parcel_request_reviewed_by_fkey REFERENCES public.account (id) ON DELETE RESTRICT,
    reviewed_at      timestamptz,
    review_note      varchar(1000),

    CONSTRAINT parcel_request_size_sqm_check CHECK (size_sqm > 0),
    CONSTRAINT parcel_request_target_check CHECK (
        (request_type = 'update' AND parcel_id IS NOT NULL AND cadastral_number IS NULL)
        OR (request_type = 'new' AND (parcel_id IS NOT NULL) = (status = 'approved'))),
    CONSTRAINT parcel_request_review_check CHECK (
        (status IN ('approved', 'rejected') AND reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL)
        OR (status IN ('pending', 'cancelled') AND reviewed_by IS NULL AND reviewed_at IS NULL)),
    CONSTRAINT parcel_request_reject_note_check CHECK (
        status <> 'rejected' OR length(btrim(coalesce(review_note, ''))) > 0)
);

-- ---------------------------------------------------------------- buildings
CREATE TABLE public.building_request (
    id               integer GENERATED ALWAYS AS IDENTITY CONSTRAINT building_request_pkey PRIMARY KEY,
    account_id       integer NOT NULL CONSTRAINT building_request_account_id_fkey REFERENCES public.account (id) ON DELETE RESTRICT,
    request_type     public.request_type   NOT NULL,
    status           public.request_status NOT NULL DEFAULT 'pending',
    -- update: the building to change. new: empty until approved, then the building that was created.
    building_id      integer CONSTRAINT building_request_building_id_fkey REFERENCES public.building (id) ON DELETE RESTRICT,
    -- only for new buildings: the parcel it stands on. An update does not move a building,
    -- and its parcel is already known from the building (no value stored twice).
    parcel_id        integer CONSTRAINT building_request_parcel_id_fkey REFERENCES public.parcel (id) ON DELETE RESTRICT,
    cadastral_number varchar(50),
    building_type_id integer NOT NULL CONSTRAINT building_request_building_type_id_fkey REFERENCES public.building_type (id) ON DELETE RESTRICT,
    size_sqm         numeric(10,2) NOT NULL,
    usable_area_sqm  numeric(10,2) NOT NULL,
    floors           smallint NOT NULL,
    year_built       smallint NOT NULL,
    note             varchar(1000),
    submitted_at     timestamptz NOT NULL DEFAULT now(),
    reviewed_by      integer CONSTRAINT building_request_reviewed_by_fkey REFERENCES public.account (id) ON DELETE RESTRICT,
    reviewed_at      timestamptz,
    review_note      varchar(1000),

    CONSTRAINT building_request_size_sqm_check CHECK (size_sqm > 0),
    CONSTRAINT building_request_usable_area_sqm_check CHECK (usable_area_sqm > 0 AND usable_area_sqm <= size_sqm),
    CONSTRAINT building_request_floors_check CHECK (floors >= 1),
    CONSTRAINT building_request_year_built_check CHECK (year_built >= 1850),
    CONSTRAINT building_request_target_check CHECK (
        (request_type = 'update' AND building_id IS NOT NULL AND parcel_id IS NULL AND cadastral_number IS NULL)
        OR (request_type = 'new' AND parcel_id IS NOT NULL AND (building_id IS NOT NULL) = (status = 'approved'))),
    CONSTRAINT building_request_review_check CHECK (
        (status IN ('approved', 'rejected') AND reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL)
        OR (status IN ('pending', 'cancelled') AND reviewed_by IS NULL AND reviewed_at IS NULL)),
    CONSTRAINT building_request_reject_note_check CHECK (
        status <> 'rejected' OR length(btrim(coalesce(review_note, ''))) > 0)
);

-- one waiting update per account and property
CREATE UNIQUE INDEX parcel_request_one_pending_update_key
    ON public.parcel_request (account_id, parcel_id) WHERE status = 'pending' AND request_type = 'update';
CREATE UNIQUE INDEX building_request_one_pending_update_key
    ON public.building_request (account_id, building_id) WHERE status = 'pending' AND request_type = 'update';

-- every foreign key has an index
CREATE INDEX parcel_request_account_id_idx  ON public.parcel_request (account_id);
CREATE INDEX parcel_request_parcel_id_idx   ON public.parcel_request (parcel_id);
CREATE INDEX parcel_request_land_use_id_idx ON public.parcel_request (land_use_id);
CREATE INDEX parcel_request_reviewed_by_idx ON public.parcel_request (reviewed_by);
CREATE INDEX building_request_account_id_idx       ON public.building_request (account_id);
CREATE INDEX building_request_building_id_idx      ON public.building_request (building_id);
CREATE INDEX building_request_parcel_id_idx        ON public.building_request (parcel_id);
CREATE INDEX building_request_building_type_id_idx ON public.building_request (building_type_id);
CREATE INDEX building_request_reviewed_by_idx      ON public.building_request (reviewed_by);

COMMIT;
