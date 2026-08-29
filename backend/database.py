import psycopg2


def get_connection():

    connection = psycopg2.connect(
        host="localhost",
        port="5432",
        database="hospital_queue",
        user="postgres",
        password="2007"
    )

    return connection