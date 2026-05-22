from typing import Any, Dict, List, Tuple, Union

import pymysql

KV = Dict[str, Any]
Query = Tuple[str, List]

class DB:
    def __init__(self, host: str, port: int, user: str, password: str, database: str):
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            cursorclass=pymysql.cursors.DictCursor,
        )
        self.conn = conn

    def get_cursor(self):
        return self.conn.cursor()
    
    def execute_query(self, query: str, args: List, ret_result: bool) -> Union[List[KV], int]:
        """Executes a query.

        :param query: A query string, possibly containing %s placeholders
        :param args: A list containing the values for the %s placeholders
        :param ret_result: If True, execute_query returns a list of dicts, each representing a returned
                           row from the table. If False, the number of rows affected is returned. Note
                           that the length of the list of dicts is not necessarily equal to the number
                           of rows affected.
        :returns: a list of dicts or a number, depending on ret_result
        """
        cur = self.get_cursor()
        count = cur.execute(query, args=args)
        if ret_result:
            return cur.fetchall()
        else:
            return count

    # TODO: all methods below

    @staticmethod
    def build_select_query(table: str, filters: KV) -> Query:
        """Builds a query that selects rows. See db_test for examples.

        :param table: The table to be selected from
        :param filters: Key-value pairs that the rows from table must satisfy
        :returns: A query string and any placeholder arguments
        """
        s = "SELECT * FROM " + table + " WHERE "
        l = []
        length = 0

        for key in filters:
            length += 1
            s = s + key + " = %s" + " AND "
            l.append(filters[key])

        if length == 0:
            s = s[:-7]
            Query = (s,l)
            return Query

        s = s[:-5]
        Query = (s,l)
        return Query


    def select(self, table: str, filters: KV) -> List[KV]:
        """Runs a select statement. You should use build_select_query and execute_query.

        :param table: The table to be selected from
        :param filters: Key-value pairs that the rows to be selected must satisfy
        :returns: The selected rows
        """
        Query = self.build_select_query(table, filters)
        res = self.execute_query(query=Query[0], args=Query[1], ret_result=True)
        return res


    @staticmethod
    def build_insert_query(table: str, values: KV) -> Query:
        """Builds a query that inserts a row. See db_test for examples.

        :param table: The table to be inserted into
        :param values: Key-value pairs that represent the values to be inserted
        :returns: A query string and any placeholder arguments
        """
        s = "INSERT INTO " + table + " ("
        l = []

        for key in values:
            s += key
            s += ", "

        s = s[:-2] + ")"
        s = s + " VALUES ("
        for key in values:
            s = s + "%s, "
            l.append(values[key])

        s = s[:-2] + ")"
        Query = (s,l)
        return Query

    def insert(self, table: str, values: KV) -> int:
        """Runs an insert statement. You should use build_insert_query and execute_query.

        :param table: The table to be inserted into
        :param values: Key-value pairs that represent the values to be inserted
        :returns: The number of rows affected
        """
        Query = self.build_insert_query(table, values)
        result = self.execute_query(query=Query[0], args=Query[1], ret_result=False)
        return result

    @staticmethod
    def build_update_query(table: str, values: KV, filters: KV) -> Query:
        """Builds a query that updates rows. See db_test for examples.

         :param table: The table to be updated
         :param values: Key-value pairs that represent the new values
         :param filters: Key-value pairs that the rows from table must satisfy
        :returns: A query string and any placeholder arguments
         """
        s = "UPDATE " + table + " SET "
        l = []

        for key in values:
            l.append(values[key])
            s = s + key + " = " + "%s" + ", "

        s = s[:-2] + " WHERE "
        count = 0

        for key2 in filters:
            count = count + 1
            l.append(filters[key2])
            s = s + key2 + " = " + "%s" + " AND "

        if count > 0:
            s = s[:-5]
        else:
            s = s[:-7]

        Query = (s,l)
        print(l)
        return Query

    def update(self, table: str, values: KV, filters: KV) -> int:
        """Runs an update statement. You should use build_update_query and execute_query.

        :param table: The table to be updated
        :param values: Key-value pairs that represent the new values
        :param filters: Key-value pairs that the rows to be updated must satisfy
        :returns: The number of rows affected
        """
        Query = self.build_update_query(table, values, filters)
        result = self.execute_query(query=Query[0], args=Query[1], ret_result=False)
        return result

    @staticmethod
    def build_delete_query(table: str, filters: KV) -> Query:
        """Builds a query that deletes rows. See db_test for examples.

        :param table: The table to be deleted from
        :param filters: Key-value pairs that the rows to be deleted must satisfy
        :returns: A query string and any placeholder arguments
        """
        l = []
        s = "DELETE FROM " + table
        s = s + " WHERE "
        count = 1
        for key in filters:
            if count > 1:
                s += " AND " + key + " = " + "%s"
                l.append(filters[key])
            else:
                s += key + " = " + "%s"
                l.append(filters[key])
            count += 1

        Query = (s,l)

        if len(filters) == 0:
            s = s[:-7]
            l = []
            Query = (s,l)

        return Query


    def delete(self, table: str, filters: KV) -> int:
        """Runs a delete statement. You should use build_delete_query and execute_query.
        :param table: The table to be deleted from
        :param filters: Key-value pairs that the rows to be deleted must satisfy
        :returns: The number of rows affected
        """
        Query = self.build_delete_query(table, filters)
        result = self.execute_query(query=Query[0], args=Query[1], ret_result=False)
        return result

