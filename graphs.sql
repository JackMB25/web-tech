-- avg fish length of selected site compared to other sites
SELECT AVG(FISH_LENGTH) FROM fish WHERE SITE_ID = {{ site_id }};
SELECT AVG(FISH_LENGTH) FROM fish GROUP BY SITE_ID;

-- avg length of selected site compared to all sites
SELECT AVG(FISH_LENGTH) FROM fish WHERE SITE_ID = {{ site_id }};
SELECT AVG(FISH_LENGTH) FROM fish;

-- count of fish in selected site compared to other sites
SELECT COUNT(FISH_LENGTH) FROM fish WHERE SITE_ID = {{ site_id }};
SELECT COUNT(FISH_LENGTH) FROM fish GROUP BY SITE_ID;

-- count of fish in selected site compared to all sites
SELECT COUNT(FISH_LENGTH) FROM fish WHERE SITE_ID = {{ site_id }};
SELECT COUNT(FISH_LENGTH) FROM fish;

-- count of fish species.
SELECT SPECIES_NAME, COUNT(SPECIES_NAME) FROM fish WHERE SITE_ID = {{ site_id }} GROUP BY SPECIES_NAME;