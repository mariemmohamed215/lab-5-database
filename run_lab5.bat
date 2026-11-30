@echo off
echo Creating COMPANY database...
mysql -u root -p < problem1_DDL.sql
if errorlevel 1 exit /b 1
mysql -u root -p < problem1_DML.sql
if errorlevel 1 exit /b 1
echo Creating LIBRARY database...
mysql -u root -p < problem2_DDL.sql
if errorlevel 1 exit /b 1
mysql -u root -p < problem2_DML.sql
if errorlevel 1 exit /b 1
echo Databases created. Follow README.md to start the website.
