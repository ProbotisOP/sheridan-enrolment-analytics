-- Table: info50954_glue.bonus  (registered in AWS Glue Data Catalog via CREATE EXTERNAL TABLE in Amazon Athena on s3://<your-bucket>/bonus/)
-- Columns: college_name, fiscal_year, student_origin, headcount_ft_fall

-- Query 0 (check): rows and colleges loaded
SELECT COUNT(*) AS row_count,
       COUNT(DISTINCT college_name) AS colleges,
       MIN(fiscal_year) AS first_year,
       MAX(fiscal_year) AS last_year
FROM info50954_glue.bonus;

-- Query 1: Sheridan's full-time fall headcount by origin, and international share, 2012-13 to 2024-25
SELECT fiscal_year,
       SUM(CASE WHEN student_origin = 'Domestic' THEN headcount_ft_fall ELSE 0 END) AS domestic,
       SUM(CASE WHEN student_origin = 'International' THEN headcount_ft_fall ELSE 0 END) AS international,
       ROUND(100.0 * SUM(CASE WHEN student_origin = 'International' THEN headcount_ft_fall ELSE 0 END)
             / SUM(headcount_ft_fall), 1) AS intl_share_pct
FROM info50954_glue.bonus
WHERE college_name = 'Sheridan College'
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- Query 2: change in international headcount, 2023-24 to 2024-25, all 24 colleges
SELECT college_name,
       SUM(CASE WHEN fiscal_year = '2023-2024' THEN headcount_ft_fall ELSE 0 END) AS intl_2023_24,
       SUM(CASE WHEN fiscal_year = '2024-2025' THEN headcount_ft_fall ELSE 0 END) AS intl_2024_25,
       SUM(CASE WHEN fiscal_year = '2024-2025' THEN headcount_ft_fall ELSE 0 END)
     - SUM(CASE WHEN fiscal_year = '2023-2024' THEN headcount_ft_fall ELSE 0 END) AS change,
       ROUND(100.0 * (SUM(CASE WHEN fiscal_year = '2024-2025' THEN headcount_ft_fall ELSE 0 END)
                    - SUM(CASE WHEN fiscal_year = '2023-2024' THEN headcount_ft_fall ELSE 0 END))
             / SUM(CASE WHEN fiscal_year = '2023-2024' THEN headcount_ft_fall ELSE 0 END), 1) AS change_pct
FROM info50954_glue.bonus
WHERE student_origin = 'International'
  AND fiscal_year IN ('2023-2024', '2024-2025')
GROUP BY college_name
ORDER BY change_pct DESC;

-- Query 3: international share of full-time fall headcount in 2024-25, ranked
SELECT RANK() OVER (ORDER BY intl_share_pct DESC) AS share_rank,
       college_name, domestic, international, intl_share_pct
FROM (
  SELECT college_name,
         SUM(CASE WHEN student_origin = 'Domestic' THEN headcount_ft_fall ELSE 0 END) AS domestic,
         SUM(CASE WHEN student_origin = 'International' THEN headcount_ft_fall ELSE 0 END) AS international,
         ROUND(100.0 * SUM(CASE WHEN student_origin = 'International' THEN headcount_ft_fall ELSE 0 END)
               / SUM(headcount_ft_fall), 1) AS intl_share_pct
  FROM info50954_glue.bonus
  WHERE fiscal_year = '2024-2025'
  GROUP BY college_name
) t
ORDER BY share_rank;

-- Query 4 (AI check): largest absolute gains in international headcount, 2023-24 to 2024-25
SELECT college_name,
       SUM(CASE WHEN fiscal_year = '2024-2025' THEN headcount_ft_fall ELSE 0 END)
     - SUM(CASE WHEN fiscal_year = '2023-2024' THEN headcount_ft_fall ELSE 0 END) AS intl_change
FROM info50954_glue.bonus
WHERE student_origin = 'International'
  AND fiscal_year IN ('2023-2024', '2024-2025')
GROUP BY college_name
ORDER BY intl_change DESC
LIMIT 5;
