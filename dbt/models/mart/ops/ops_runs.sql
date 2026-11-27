-- Все запуски процессов системы в одной таблице: загрузка, обработка (dbt),
-- оценка качества моделей и прогноз.
{{ config(materialized='view') }}

select
    'загрузка' as process, run_id, started_at, finished_at, status,
    case trigger when 'schedule' then 'по расписанию' else 'вручную' end as details, error_message
from {{ source('meta', 'pipeline_run') }}

union all

select 'обработка', transform_run_id, started_at, finished_at, status, null, error_message
from {{ source('meta', 'transform_run') }}

union all

select
    case kind when 'evaluate' then 'оценка моделей' else 'прогноз' end,
    model_run_id, started_at, finished_at, status,
    'данные по ' || to_char(data_until, 'DD.MM.YYYY'), error_message
from {{ source('meta', 'model_run') }}
