-- Журнал загрузок для операционного дашборда (одна строка — загрузка одного источника).
{{ config(materialized='view') }}

select
    l.load_id,
    l.run_id,
    r.trigger,
    l.source_code,
    l.started_at,
    l.finished_at,
    round(extract(epoch from l.finished_at - l.started_at)::numeric, 1) as duration_s,
    l.status,
    l.period_from,
    l.period_to,
    l.requests,
    l.retries,
    l.payloads_new,
    l.payloads_unchanged,
    l.payloads_invalid,
    l.records_received,
    l.watermark_before,
    l.watermark_after,
    l.error_message
from {{ source('meta', 'load_log') }} l
join {{ source('meta', 'pipeline_run') }} r using (run_id)
