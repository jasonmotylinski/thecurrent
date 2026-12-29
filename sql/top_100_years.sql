SELECT DISTINCT year
FROM songs_day_of_week_hour
WHERE service_id = %(service_id)s
    AND year IS NOT NULL
ORDER BY year DESC
