-- ============================================================================
-- Lab 5 - Problem 2: Library queries (run after problem2_DDL.sql and DML.sql)
-- Each query is marked with its required -- F2.x comment.
-- ============================================================================

USE library;

-- F2.1 Above the average (scalar subquery); bonus book_details view used.
SELECT title, price, (SELECT AVG(price) FROM book) AS library_average
FROM book_details
WHERE price > (SELECT AVG(price) FROM book)
ORDER BY price DESC;

-- F2.2(a) Books never borrowed (NOT EXISTS)
SELECT b.book_id, b.title
FROM book b
WHERE NOT EXISTS (SELECT * FROM loan l WHERE l.book_id = b.book_id);

-- F2.2(b) Members who never borrowed a book (NOT EXISTS)
SELECT m.member_id, m.name
FROM member m
WHERE NOT EXISTS (SELECT * FROM loan l WHERE l.member_id = m.member_id);

-- F2.3(a) Most expensive book in each category (correlated subquery); bonus view used.
SELECT category, title, price
FROM book_details bd
WHERE price = (SELECT MAX(x.price) FROM book x WHERE x.category_id = bd.category_id)
ORDER BY category, title;

-- F2.3(b) Books priced above the average of their own category; bonus view used.
SELECT title, category, price,
       (SELECT AVG(x.price) FROM book x WHERE x.category_id = bd.category_id) AS category_average
FROM book_details bd
WHERE price > (SELECT AVG(x.price) FROM book x WHERE x.category_id = bd.category_id)
ORDER BY category, price DESC;

-- F2.4(a) Average number of loans per member (including members with zero loans)
-- and members whose loan count is above that average.
SELECT member_name, loan_count, average_loans
FROM (
    SELECT m.member_id, m.name AS member_name, COUNT(l.loan_id) AS loan_count
    FROM member m LEFT JOIN loan l ON l.member_id = m.member_id
    GROUP BY m.member_id, m.name
) AS member_loan_counts
CROSS JOIN (
    SELECT AVG(loan_count) AS average_loans
    FROM (
        SELECT m.member_id, COUNT(l.loan_id) AS loan_count
        FROM member m LEFT JOIN loan l ON l.member_id = m.member_id
        GROUP BY m.member_id
    ) AS all_member_counts
) AS average_count
WHERE loan_count > average_loans
ORDER BY loan_count DESC;

-- F2.4(b) Authors who have at least one book that was borrowed
SELECT a.author_id, a.name
FROM author a
WHERE EXISTS (
    SELECT * FROM book b JOIN loan l ON l.book_id = b.book_id
    WHERE b.author_id = a.author_id
);

-- F2.5(a) Every book with review count, average rating, and label
SELECT b.book_id, b.title,
       COUNT(r.review_id) AS review_count,
       COALESCE(AVG(r.rating), 0) AS average_rating,
       CASE WHEN COUNT(r.review_id) = 0 THEN 'No review'
            WHEN AVG(r.rating) >= 4.5 THEN 'Excellent'
            WHEN AVG(r.rating) >= 3.5 THEN 'Good'
            ELSE 'Fair' END AS review_label
FROM book b LEFT JOIN review r ON r.book_id = b.book_id
GROUP BY b.book_id, b.title
ORDER BY average_rating DESC, b.title;

-- F2.5(b) Books whose average rating is higher than the average of all ratings
SELECT b.book_id, b.title, AVG(r.rating) AS average_rating
FROM book b JOIN review r ON r.book_id = b.book_id
GROUP BY b.book_id, b.title
HAVING AVG(r.rating) > (SELECT AVG(r2.rating) FROM review r2)
ORDER BY average_rating DESC;

-- F2.6(a) Countries of authors and publishers, each country once
SELECT country FROM author WHERE country IS NOT NULL
UNION
SELECT country FROM publisher WHERE country IS NOT NULL
ORDER BY country;

-- F2.6(b) Countries that have both an author and a publisher
SELECT country FROM author WHERE country IS NOT NULL
INTERSECT
SELECT country FROM publisher WHERE country IS NOT NULL
ORDER BY country;

-- F2.6(c) Countries that have an author but no publisher
SELECT country FROM author WHERE country IS NOT NULL
EXCEPT
SELECT country FROM publisher WHERE country IS NOT NULL
ORDER BY country;

-- F2.6(d) One sorted list of author and member names with their type
SELECT name, 'Author' AS type FROM author
UNION ALL
SELECT name, 'Member' AS type FROM member
ORDER BY name, type;
