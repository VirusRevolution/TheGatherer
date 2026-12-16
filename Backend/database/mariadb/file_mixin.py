from database.constants import CREATION_TIME, CREATION_TIME_COLUMN, DESCRIPTION, ID, NAME, STORAGE, TABLE_FILES, UPLOADER, UPLOADER_REF
from database.file_api  import FileDB
from datetime           import datetime
from logging            import getLogger
from model.base         import File, FileId, Storage, UserId
from model.errors       import FileAlreadyUploaded
from pymysql            import IntegrityError
from pymysql.cursors    import DictCursor

LOG = getLogger("MariaDB/Files")


class FileMixin(FileDB):

    def _create_table_files(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"CREATE TABLE IF NOT EXISTS {TABLE_FILES} ({ID} VARCHAR(255) NOT NULL PRIMARY KEY, {STORAGE} TEXT NOT NULL, {NAME} TEXT NOT NULL, {DESCRIPTION} TEXT, {UPLOADER_REF}, file_size BIGINT, notes TEXT, {CREATION_TIME_COLUMN})"
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_FILES} table created or already exists")


    def store(self, storage: Storage, name: str, description: str, uploader: UserId, date: datetime | None, file_size: int | None = None, notes: str | None = None) -> File:
        connection = self.connection()
        columns = [ID, STORAGE, NAME, DESCRIPTION, UPLOADER, "file_size", "notes"]
        values  = [storage.id, str(storage.location), name, description, uploader, file_size, notes]

        if date is not None:
            columns.append(CREATION_TIME)
            values.append(date)

        marks = ", ".join(['%s'] * len(columns))

        try:
            with connection.cursor() as cursor:
                sql = f"INSERT INTO {TABLE_FILES} ({', '.join(columns)}) VALUES ({marks})"
                cursor.execute(sql, values)

                if date is None:
                    cursor.execute(f"SELECT {CREATION_TIME} FROM {TABLE_FILES} WHERE {ID} = %s", (storage.id,))
                    date = cursor.fetchone()[0]
                connection.commit()
        except IntegrityError as ie:
            # file with that hash has already been uploaded
            file = self.get_files([storage.id])[0]
            raise FileAlreadyUploaded(file)
        return File(id=storage.id, name=name, description=description, date=date, uploader=uploader, file_size=file_size, notes=notes)

    def get_files(self, file_ids: list[FileId]) -> list[File]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            placeholders = ",".join(["%s"] * len(file_ids))
            sql = f"SELECT * FROM {TABLE_FILES} WHERE {ID} IN ({placeholders})"
            cursor.execute(sql, tuple(file_ids))
            rows = cursor.fetchall()
        return [File(id=row[ID], name=row[NAME], description=row[DESCRIPTION], uploader=row[UPLOADER], date=row[CREATION_TIME], file_size=row["file_size"], notes=row["notes"]) for row in rows]
