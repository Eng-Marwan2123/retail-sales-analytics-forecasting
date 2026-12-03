-- 1. Monthly revenue
SELECT substr(date,1,7) AS month, SUM(revenue) AS revenue
FROM sales GROUP BY month ORDER BY month;

-- 2. Revenue by city with share of total
SELECT st.city, SUM(s.revenue) AS revenue,
       ROUND(100.0*SUM(s.revenue)/(SELECT SUM(revenue) FROM sales),1) AS pct
FROM sales s JOIN stores st USING(store_id) GROUP BY st.city ORDER BY revenue DESC;

-- 3. Top products per category (window function)
SELECT * FROM (
  SELECT p.category, p.product, SUM(s.revenue) AS revenue,
         RANK() OVER (PARTITION BY p.category ORDER BY SUM(s.revenue) DESC) AS rnk
  FROM sales s JOIN products p USING(product_id) GROUP BY p.category, p.product
) WHERE rnk <= 2;

-- 4. Year-over-year growth
WITH y AS (SELECT substr(date,1,4) AS yr, SUM(revenue) AS rev FROM sales GROUP BY yr)
SELECT yr, rev, ROUND(100.0*(rev - LAG(rev) OVER (ORDER BY yr))/LAG(rev) OVER (ORDER BY yr),1) AS yoy_pct FROM y;
