-- ============================================================
-- Operation Drishti: Defence Budget & Arms Transfers Analysis
-- Database: operation_drishti (PostgreSQL 16)
-- ============================================================

-- 1. Quick Row Count & Sanity Check
SELECT 'defence_budget' AS table_name, COUNT(*) AS row_count FROM defence_budget
UNION ALL
SELECT 'sipri_transfers' AS table_name, COUNT(*) AS row_count FROM sipri_transfers;


-- 2. Top 10 Largest Defence Budget Line Items (BE 2026-27, INR Crore)
-- Excludes Gross/Recoveries summary rows to prevent double-counting
SELECT
    item_name,
    actual_2024_25_total_cr,
    be_2025_26_total_cr,
    re_2025_26_total_cr,
    be_2026_27_total_cr,
    yoy_change_actual_to_be26_cr,
    ROUND(
        ((be_2026_27_total_cr - actual_2024_25_total_cr)
        / NULLIF(actual_2024_25_total_cr, 0) * 100)::numeric, 2
    ) AS pct_growth_actual_to_be26
FROM defence_budget
WHERE is_summary_row = FALSE
  AND be_2026_27_total_cr > 0
ORDER BY be_2026_27_total_cr DESC
LIMIT 10;


-- 3. Budget Variance Analysis: Where did RE 2025-26 exceed BE 2025-26?
SELECT
    item_name,
    be_2025_26_total_cr,
    re_2025_26_total_cr,
    be25_to_re25_variance_cr
FROM defence_budget
WHERE is_summary_row = FALSE
  AND be25_to_re25_variance_cr <> 0
ORDER BY ABS(be25_to_re25_variance_cr) DESC
LIMIT 10;


-- 4. Top Arms Suppliers to India (2015-2025) by SIPRI TIV Delivered
SELECT
    supplier,
    COUNT(*) AS total_deals,
    ROUND(COALESCE(SUM(sipri_tiv_of_delivered_weapons), 0)::numeric, 2) AS total_tiv_delivered_musd,
    ROUND(
        (COALESCE(SUM(sipri_tiv_of_delivered_weapons), 0) * 100.0
        / NULLIF(SUM(SUM(sipri_tiv_of_delivered_weapons)) OVER (), 0))::numeric, 2
    ) AS share_pct
FROM sipri_transfers
GROUP BY supplier
ORDER BY total_tiv_delivered_musd DESC
LIMIT 10;


-- 5. Weapon Categories Breakdown (Aircraft, Missiles, Ships, etc.)
SELECT
    weapon_description,
    COUNT(*) AS deal_count,
    ROUND(COALESCE(SUM(sipri_tiv_of_delivered_weapons), 0)::numeric, 2) AS total_tiv_delivered_musd
FROM sipri_transfers
GROUP BY weapon_description
ORDER BY total_tiv_delivered_musd DESC
LIMIT 10;


-- ============================================================
-- Power BI Views (Clean, pre-filtered views for dashboards)
-- ============================================================

CREATE OR REPLACE VIEW vw_budget_line_items AS
SELECT
    item_name,
    item_type,
    actual_2024_25_total_cr,
    be_2025_26_total_cr,
    re_2025_26_total_cr,
    be_2026_27_total_cr,
    yoy_change_actual_to_be26_cr,
    be25_to_re25_variance_cr,
    unit
FROM defence_budget
WHERE is_summary_row = FALSE;

CREATE OR REPLACE VIEW vw_sipri_supplier_summary AS
SELECT
    supplier,
    weapon_description,
    status,
    COUNT(*) AS deal_count,
    ROUND(COALESCE(SUM(sipri_tiv_of_delivered_weapons), 0)::numeric, 2) AS tiv_delivered_musd
FROM sipri_transfers
GROUP BY supplier, weapon_description, status;
