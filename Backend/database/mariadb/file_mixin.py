from logging import getLogger

from pymysql.cursors import DictCursor

from database.constants import TABLE_FILES, ID, NAME, DESCRIPTION, CREATION_TIME_COLUMN, UPLOADER, UPLOADER_REF, \
    CREATION_TIME
from database.file_api import FileDB
from model.base import File, FileId

LOG = getLogger("MariaDB/Files")


class FileMixin(FileDB):

    def _create_table_files(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"CREATE TABLE IF NOT EXISTS {TABLE_FILES} ({ID} VARCHAR(255) NOT NULL PRIMARY KEY, {NAME} TEXT NOT NULL, {DESCRIPTION} TEXT, {UPLOADER_REF}, {CREATION_TIME_COLUMN})"
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_FILES} table created or already exists")


    def store(self, file: File) -> File:
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"INSERT INTO {TABLE_FILES} ({ID}, {NAME}, {DESCRIPTION}, {UPLOADER}) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (file.id, file.name, file.description, file.uploader))
            cursor.execute(f"SELECT {CREATION_TIME} FROM {TABLE_FILES} WHERE {ID} = %s", (file.id,))
            file.date = cursor.fetchone()[0]
            connection.commit()
        return file

    def get_files(self, file_ids: list[FileId]) -> list[File]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            placeholders = ",".join(["%s"] * len(file_ids))
            sql = f"SELECT * FROM {TABLE_FILES} WHERE {ID} IN ({placeholders})"
            cursor.execute(sql, tuple(file_ids))
            rows = cursor.fetchall()
        return [File(id=row[ID], name=row[NAME], description=row[DESCRIPTION], uploader=row[UPLOADER], date=row[CREATION_TIME]) for row in rows]
