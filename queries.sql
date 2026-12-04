-- name: sim_summary
-- Distribution of 3-year net value per use case across 10,000 simulated scenarios
SELECT usecase, domain, round(avg(npv),1) AS expected_npv_m, round(quantile_cont(npv,0.1),1) AS p10_m,
       round(quantile_cont(npv,0.9),1) AS p90_m, round(100.0*avg((npv>0)::int),0) AS prob_positive_pct
FROM sims GROUP BY usecase, domain ORDER BY expected_npv_m DESC;

-- name: top5_stability
-- How often each use case lands in the top 5 of 12 across scenarios
WITH r AS (SELECT sim, usecase, rank() OVER (PARTITION BY sim ORDER BY npv DESC) AS rk FROM sims)
SELECT usecase, round(100.0*avg((rk<=5)::int),0) AS top5_pct FROM r GROUP BY usecase ORDER BY top5_pct DESC;
