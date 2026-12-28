"""
MySQL set-up, executed before Django opens the database connection.

1. PyMySQL is a pure-Python connector, so it installs without a compiler.
   install_as_MySQLdb() lets Django use it as if it were "mysqlclient".

2. XAMPP is shipped with MariaDB 10.4, while Django 5.2 asks for 10.5 or newer.
   The two settings below allow 10.4 and stop Django from using
   "INSERT ... RETURNING", an instruction that only exists since MariaDB 10.5.
"""
import pymysql

pymysql.install_as_MySQLdb()

from django.db.backends.mysql.features import DatabaseFeatures  # noqa: E402

DatabaseFeatures.minimum_database_version = (10, 4)
DatabaseFeatures.can_return_columns_from_insert = False
DatabaseFeatures.can_return_rows_from_bulk_insert = False
