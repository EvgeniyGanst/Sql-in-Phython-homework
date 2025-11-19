from logging import lastResort
import psycopg2


def delete_db(conn):
    with conn.cursor() as cur:
        cur.execute("""
        DROP TABLE client CASCADE
        """)
        cur.execute("DROP TABLE phones CASCADE")
        conn.commit()


def create_db(conn):
    """Создание структуру БД (таблицы client и phones) """
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS client(
            id SERIAL PRIMARY KEY,
            first_name VARCHAR(40),
            second_name VARCHAR(40),
            email VARCHAR(40) UNIQUE
            );
        """)

    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS phones(
            id SERIAL PRIMARY KEY,
            client_id INTEGER NOT NULL REFERENCES client(id) ON DELETE CASCADE,
            phone VARCHAR(20) NULL
            );
        """)
        conn.commit()


def add_client(conn, first_name, second_name, email, phone=None):
    """ Добавить клиента, можно без телефона"""
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO client (first_name, second_name, email) 
            VALUES (%s, %s, %s)
            RETURNING id;
        """, (first_name, second_name, email))

        result = cur.fetchone()
        if result is None:
            raise Exception("Не удалось создать клиента")
        client_id = result[0]

        if phone is not None:
            cur.execute("""
                INSERT INTO phones (client_id, phone)
                VALUES (%s, %s);
            """,(client_id, phone))

        conn.commit()


def add_phone(conn, client_id, phone):
    """ ДОБАВЛЕНИЕ ТЕЛЕФОНА """
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO phones (client_id, phone)
            VALUES (%s, %s);
    """, (client_id, phone))
        conn.commit()


def change_client(conn, client_id, first_name=None, second_name=None, email=None, phone=None):
    """ Изменение данных клиента  """
    updates = []
    values = []

    if first_name is not None:
        updates.append("first_name = %s")
        values.append(first_name)
    if second_name is not None:
        updates.append("second_name = %s")
        values.append(second_name)
    if email is not None:
        updates.append("email = %s")
        values.append(email)

    if not updates:
        return

    values.append(client_id)
    set_clause = ", ".join(updates)

    with conn.cursor() as cur:
        cur.execute(f"""
            UPDATE client
            SET {set_clause}
            WHERE id = %s;
        """, values)

    with conn.cursor() as cur:
        cur.execute("DELETE FROM phones WHERE client_id = %s;", client_id)
        if phone:
            phone_list = phone if isinstance(phone, list) else [phone]
            for phone in phone_list:
                cur.execute("""
                INSERT INTO phones (client_id, phone)
                VALUES (%s, %s)
                """, (client_id, phone))
    conn.commit()


def delete_phone(conn, client_id):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM phones WHERE client_id = %s;", client_id)
    conn.commit()


def delete_client(conn, client_id):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM client WHERE id = %s;", (client_id,))
    conn.commit()


def find_client(conn, client_id=None, first_name=None, second_name=None, email=None, phone=None):
    with conn.cursor() as cur:
        cur.execute("""
            SELECT c.id, c.first_name, c.second_name, c.email, p.phone
            FROM client c
            LEFT JOIN phones p ON c.id = p.client_id
            WHERE (%s IS NULL OR c.first_name = %s)
            AND (%s IS NULL OR c.second_name = %s)
            AND (%s IS NULL OR c.email = %s)
            AND (%s IS NULL OR p.phone = %s)
            AND (%s IS NULL OR c.id = %s);
        """, (first_name, first_name,
              second_name, second_name,
              email, email,
              phone, phone,
              client_id, client_id))
        return cur.fetchall()

password_in_postgres = input("Введите пароль: ")
with psycopg2.connect(database="PostgresSQL_in_Python", user="postgres", password=password_in_postgres) as conn:
    pass
    # удаление всех таблиц, чтобы не было ошибок.
    delete_db(conn)

    # создание таблиц.
    create_db(conn)

    # добавить клиента
    add_client(conn, "Александр", "Скуков", "dadsadkak@mem.rock")
    add_client(conn, "Павел", "Попов", "soba4k@gmail.com", "89032347755")
    add_client(conn, "Сергей", "Морозов", "morozS@gmail.com", "8903865783")

    # Добавить телефон клиенту
    add_phone(conn, "1", "89033445533")

    #Изменить данные клиента по id
    change_client(conn, "3", "Саня", "Кеков", "keklol@opeg.sock", "89990005454")

    #Удалить телефон
    delete_phone(conn, "2")

    #Удалить клиента
    delete_client(conn, "1")

    # Поиск клиента
    find = find_client(conn, "3")
    print(find)

conn.close()
