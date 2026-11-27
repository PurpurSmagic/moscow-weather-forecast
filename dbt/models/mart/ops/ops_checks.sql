-- Результаты проверок качества данных. is_latest — последний результат каждой проверки:
-- по нему видно текущее состояние, по всем строкам — как менялось число нарушений.
{{ config(materialized='view') }}

select
    d.result_id,
    d.transform_run_id,
    d.checked_at,
    d.rule_code,
    d.check_type,
    d.phase,
    d.target_table,
    d.severity,
    d.status,
    d.failed_rows,
    d.sample -> 0 as example,
    d.message,
    row_number() over (partition by d.rule_code order by d.result_id desc) = 1 as is_latest
from {{ source('meta', 'dq_result') }} d
