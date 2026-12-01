-- десять вакансий с наибольшим числом откликов; вакансии без откликов тоже попадают (LEFT JOIN)
SELECT v.id,
       v.title,
       COUNT(c.id) AS candidates,
       COUNT(c.id) FILTER (WHERE c.status = 'offer') AS offers
FROM vacancies AS v
LEFT JOIN candidates AS c ON c.vacancy_id = v.id
GROUP BY v.id, v.title
ORDER BY candidates DESC, v.id
LIMIT 10
