import os
import random
from uuid import uuid4
from dotenv import load_dotenv
from azure.cosmos import CosmosClient, PartitionKey, exceptions, DatabaseProxy

# Загрузка переменных окружения

def setup_database(
    client: CosmosClient, database_name: str)-> DatabaseProxy | None:
    """
    Создает базу данных
    """
    try:
        database = client.create_database_if_not_exists(id=database_name)
        print(f"База данных '{database_name}' готова.")
        return database
    except exceptions.CosmosHttpResponseError as e:
        print("Ошибка при настройке Cosmos DB:", e.message)
        return None


def setup_containers(database: DatabaseProxy, containers: list) -> bool:
    """
    Создает контейнер если его нет. Возвращает True в случае успеха.
    """
    try:
        if not database:
            raise exceptions.CosmosResourceNotFoundError

        if containers:
            for container_info in containers:
                cont_name = container_info["name"]
                part_key_path = container_info["part_id"]

                # Убрали offer_throughput=400, чтобы не превышать лимит RU/s
                database.create_container_if_not_exists(
                    id=cont_name, partition_key=PartitionKey(path=part_key_path)
                )
                print(
                    f"Контейнер '{cont_name}' готов (Partition Key: {part_key_path})."
                )

        return True  # Возвращаем флаг успешного выполнения

    except exceptions.CosmosResourceNotFoundError as e:
        print("Ошибка при поиске Cosmos DB", e.message)
        return False
    except exceptions.CosmosHttpResponseError as e:
        print("Ошибка при настройке Cosmos DB:", e.message)
        return False


def seed_data(database, users_container_name: str, students_container_name: str):
    """Генерирует и загружает связанные данные в оба контейнера."""
    # Исправлено: используем переданные аргументы вместо глобальных переменных
    users_client = database.get_container_client(users_container_name)
    students_client = database.get_container_client(students_container_name)

    faculties = ["Programming", "Design", "Marketing"]

    for i in range(3):
        user_id = str(uuid4())
        user_doc = {
            "id": user_id,
            "username": f"user_login_{random.randint(100, 999)}",
            "email": f"user{i}@itstep.com",
        }
        users_client.upsert_item(body=user_doc)

        student_doc = {
            "id": str(uuid4()),
            "userId": user_id,
            "course": random.randint(1, 5),
            "faculty": random.choice(faculties),
            "status": "active",
        }
        students_client.upsert_item(body=student_doc)

    print("Данные успешно загружены в контейнеры Users и Students.")


def export_students_to_txt(database, file_path):
    """Выгружает данные из контейнера Students в текстовый файл."""

    students_client = database.get_container_client(STUDENTS_CONTAINER)

    query = "SELECT * FROM c"
    items = students_client.query_items(query=query, enable_cross_partition_query=True)

    with open(file_path, "w", encoding="utf-8") as file:
        file.write("ИНФОРМАЦИЯ О СТУДЕНТАХ\n")
        file.write("-" * 40 + "\n")

        count = 0
        for item in items:
            line = (
                f"ID Студента: {item.get('id')} | "
                f"ID Пользователя (Link): {item.get('userId')} | "
                f"Факультет: {item.get('faculty')} | "
                f"Курс: {item.get('course')}\n"
            )
            file.write(line)
            count += 1

    print(f"Выгружено записей: {count}. Файл сохранен как {file_path}.")



if __name__ == "__main__":
    load_dotenv()
    ENDPOINT = os.getenv("COSMOS_URL")
    COSMOS_KEY = os.getenv("COSMOS_KEY")

    DATABASE_NAME = "cosmos_db"
    USERS_CONTAINER = "Users"
    STUDENTS_CONTAINER = "Students"
    OUTPUT_FILE = "students_info.txt"


    users_config = {"name": "Users", "part_id": "/id"}
    students_config = {"name": "Students", "part_id": "/userId"}
    containers_to_create = [users_config, students_config]
    client = CosmosClient(ENDPOINT, COSMOS_KEY)

    db = setup_database(client, database_name=DATABASE_NAME)

    if db:
        containers_ready = setup_containers(db, containers_to_create)

        if containers_ready:
            seed_data(db, USERS_CONTAINER, STUDENTS_CONTAINER)
            export_students_to_txt(db, OUTPUT_FILE)
        else:
            print("Выполнение остановлено из-за ошибки при создании контейнеров.")
