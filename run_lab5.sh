#!/bin/bash
set -e
mysql -u root -p < problem1_DDL.sql
mysql -u root -p < problem1_DML.sql
mysql -u root -p < problem2_DDL.sql
mysql -u root -p < problem2_DML.sql
echo "Databases created. Follow README.md to start the website."
