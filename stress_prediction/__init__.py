import pymysql
from django.db.backends.base.base import BaseDatabaseWrapper
from django.db.backends.mysql.features import DatabaseFeatures

pymysql.version_info = (2, 2, 1, 'final', 0)
pymysql.install_as_MySQLdb()

# Bypass MariaDB version check
def patched_check(self):
    return
BaseDatabaseWrapper.check_database_version_supported = patched_check

# Disable RETURNING clause which is not supported in MariaDB 10.4
DatabaseFeatures.can_return_columns_from_insert = False
DatabaseFeatures.can_return_rows_from_bulk_insert = False
