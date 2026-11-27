-- Состояние источников для операционного дашборда: по какую дату данные загружены,
-- чем закончилась последняя загрузка и сколько часов назад была последняя успешная.
-- Представление (view): всегда показывает текущее состояние журнала, даже если обработка не запускалась.
{{ config(materialized='view') }}

select
    s.source_code,
    s.provider || ' · ' || s.name as source_name,
    w.loaded_until,
    last_load.status as last_status,
    last_load.finished_at as last_finished_at,
    last_load.error_message as last_error,
    ok.last_success_at,
    round((extract(epoch from now() - ok.last_success_at) / 3600)::numeric, 1) as hours_since_success
from {{ source('meta', 'source') }} s
left join {{ source('meta', 'watermark') }} w using (source_code)
left join lateral (
    select l.status, l.finished_at, l.error_message
    from {{ source('meta', 'load_log') }} l
    where l.source_code = s.source_code
    order by l.load_id desc
    limit 1
) last_load on true
left join lateral (
    select max(l.finished_at) as last_success_at
    from {{ source('meta', 'load_log') }} l
    where l.source_code = s.source_code and l.status in ('success', 'skipped')
) ok on true
