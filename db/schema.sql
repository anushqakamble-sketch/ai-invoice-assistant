-- Bootstrap for a fresh demo database.
BEGIN;

CREATE TABLE public.vendors (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL CHECK (btrim(name) <> ''),
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX vendors_normalized_name ON public.vendors (lower(btrim(name)));

CREATE TABLE public.invoices (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    vendor_id uuid NOT NULL REFERENCES public.vendors (id),
    invoice_number text NOT NULL CHECK (btrim(invoice_number) <> ''),
    total_amount numeric(14,2) NOT NULL CHECK (total_amount >= 0 AND total_amount <> 'NaN'::numeric),
    paid_amount numeric(14,2) NOT NULL DEFAULT 0 CHECK (paid_amount BETWEEN 0 AND total_amount),
    currency char(3) CHECK (currency ~ '^[A-Z]{3}$'),
    due_date date,
    review_status text NOT NULL DEFAULT 'pending' CHECK (review_status IN ('pending', 'verified', 'rejected')),
    payment_status text NOT NULL DEFAULT 'unpaid' CHECK (payment_status IN ('unpaid', 'partial', 'paid')),
    source_filename text,
    created_at timestamptz NOT NULL DEFAULT now(),
    verified_at timestamptz,
    CHECK ((review_status = 'verified') = (verified_at IS NOT NULL))
);
CREATE UNIQUE INDEX invoices_vendor_number ON public.invoices (vendor_id, lower(btrim(invoice_number)));
CREATE INDEX invoices_payment_due ON public.invoices (due_date)
    WHERE review_status = 'verified' AND payment_status IN ('unpaid', 'partial');

CREATE TABLE public.payments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id uuid NOT NULL REFERENCES public.invoices (id) ON DELETE RESTRICT,
    amount numeric(14,2) NOT NULL CHECK (amount > 0 AND amount <> 'NaN'::numeric),
    payment_date date NOT NULL DEFAULT current_date,
    payment_method text,
    reference_number text,
    notes text,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX payments_invoice_date ON public.payments (invoice_id, payment_date DESC);

ALTER TABLE public.vendors ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.invoices ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.payments ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.vendors, public.invoices, public.payments FROM PUBLIC;

CREATE FUNCTION public.apply_recorded_payment()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path = '' AS $$
BEGIN
    UPDATE public.invoices
       SET paid_amount = paid_amount + NEW.amount,
           payment_status = CASE
               WHEN paid_amount + NEW.amount = total_amount THEN 'paid'
               ELSE 'partial'
           END
     WHERE id = NEW.invoice_id
       AND review_status = 'verified'
       AND paid_amount + NEW.amount <= total_amount;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Payment exceeds outstanding balance or invoice is not verified'
            USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;

CREATE FUNCTION public.prevent_payment_modification()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path = '' AS $$
BEGIN
    RAISE EXCEPTION 'Payment history is append-only'
        USING ERRCODE = '23514';
END;
$$;

REVOKE ALL ON FUNCTION public.apply_recorded_payment(), public.prevent_payment_modification() FROM PUBLIC;

CREATE TRIGGER apply_recorded_payment
    AFTER INSERT ON public.payments FOR EACH ROW EXECUTE FUNCTION public.apply_recorded_payment();
CREATE TRIGGER prevent_payment_modification
    BEFORE UPDATE OR DELETE ON public.payments FOR EACH ROW EXECUTE FUNCTION public.prevent_payment_modification();

COMMIT;
