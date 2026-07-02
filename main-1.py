"py -m pip install azure-cosmos"
# устанавливаем ажур космос
import os
from dotenv import load_dotenv

from uuid import uuid4
import random

# client
from azure.cosmos import CosmosClient, PartitionKey, exceptions

# adress = [
#     {"country": "Ukraine", "city": "Odessa", "street": "prospect Shevchenko, 61"},
#     {"country": "Ukraine", "city": "Kiev", "street": "Franka, 34/3"},
#     {"country": "Ukraine", "city": "Mikolaev", "street": "prospect Nebesnoi sonti, 34"},
#     {"country": "Ukraine", "city": "Lviv", "street": "Shevchenko 61"},
#     {"country": "Ukraine", "city": "Vinnytsya", "street": "Zaliznuchna, 55"},
# ]

# class Order:
#     id:str
#     userId:str
#     product: str
#     price:float
#     status:str


#     def __init__(self, product: str, price: float, status: str, **kwargs):
#         self.id = str(uuid4())
#         self.userId = f"user_{random.randint(1000000, 9000000)}"
#         self.product = product
#         self.price = price
#         self.status = status

#         for k,v in kwargs.items():
#             setattr(self, k, v)

# orderstatus = [
#     "paid",
#     "delivered",
#     "pending"
# ]

# def generate_orders(items_count:int = 5):
#     orders=[]
#     for i in range(items_count):
#         orders.append(
#             Order(product = f'product-{random.randint(100,999)}, ',
#                   price = random.randint(1, 10000),
#                 status=random.choice(orderstatus),
#                 **adress[random.randint(0, len(adress)-1)]
#                   ).__dict__
#         )
#     return orders

# print(generate_orders(20))


# print(Order(product='Thinkpad', price=1200, status='paid', country='Ukraine', city='Odessa', street='prospect Shevchenko 61').__dict__)

address = [
    {"country": "Ukraine", "city": "Odesa", "street": "prospekt Shevchenko, 71"},
    {"country": "Ukraine", "city": "Kyiv", "street": "Franka, 34/3"},
    {
        "country": "Ukraine",
        "city": "Mykolaiv",
        "street": "prospekt Nebesnoi Sotni , 34",
    },
    {"country": "Ukraine", "city": "Lviv", "street": "Shevchenko, 24"},
    {"country": "Ukraine", "city": "Vinnytsya", "street": "Zaliznychna, 55"},
]

order_status = ["paid", "delivered", "pending"]


class Order:
    id: str
    userId: str
    product: str
    price: float
    status: str

    def __init__(self, product, price, status, **kwargs):
        self.id = str(uuid4())
        self.userId = f"user_{random.randint(100000, 999999)}"
        self.product = product
        self.price = price
        self.status = status

        for k, v in kwargs.items():
            setattr(self, k, v)


def generate_orders(items_count=5):
    orders = []
    for i in range(items_count):
        orders.append(
            Order(
                f"product-{random.randint(100,999)}",
                random.randint(1, 100000),
                status=random.choice(order_status),
                **address[random.randint(0, len(address) - 1)],
            ).__dict__
        )

    return orders

# print(generate_orders(20))

load_dotenv()


ENDPOINT = os.getenv("COSMOS_URL")
COSMOS_KEY = os.getenv("COSMOS_KEY")

# client
client = CosmosClient(ENDPOINT, COSMOS_KEY)
# client created

database_name = "OurDb2"
try:
    database = client.create_database_if_not_exists(id=database_name)

except exceptions.CosmosHttpResponseError as e:
    print("Error execution in db", e)

container_name = 'Orders'
part_key = PartitionKey("/userId")

try:
    container = database.create_container_if_not_exists(
        id=container_name,
        partition_key=part_key,
        offer_throughput=1000,
        )
except exceptions.CosmosHttpResponseError as e:
    print("Error execution in container", e)

# incert data
# unique_order = None
# try:
#     orders = generate_orders(10)
#     unique_order = orders[1]
#     for item in orders:
#         container.upsert_item(body=item)

# except exceptions.CosmosHttpResponseError as e:
#     print("Error execution in adding", e)

# readData
# try:
#     responce = container.read_all_items()
#     for idx, item in enumerate(responce, 1):
#         print(f"Data[{idx}]: ", item, '\n')

# except exceptions.CosmosHttpResponseError as e:
#     print("Error execution in adding", e)


target_id = "c37030d0-2c3b-4359-82de-d34c9ca20b94"
target_part_key = "user_608130"

try:
    responce= container.read_item(
        item = target_id, partition_key=target_part_key
    )

    print("Get unique: ", responce)

except exceptions.CosmosHttpResponseError as e:
    print("Error execution in adding", e)


query = 'SELECT * FROM c WHERE c.userId = @userId'
params = [{"name": "@userId", "value": "user_608130"}]

items = container.query_items(query=query, parameters= params, enable_cross_partition_query=False)

for item in items:
    print("Get by query", item)

"""
Get unique:  {'id': 'c37030d0-2c3b-4359-82de-d34c9ca20b94', 'userId': 'user_608130', 'product': 'product-385', 'price': 21656, 'status': 'pending', 'country': 'Ukraine', 'city': 'Mykolaiv', 'street': 'prospekt Nebesnoi Sotni , 34',

 '_rid': 'GGgAAJ9tUtIJAAAAAAAAAA==', '_self': 'dbs/GGgAAA==/colls/GGgAAJ9tUtI=/docs/GGgAAJ9tUtIJAAAAAAAAAA==/', '_etag': '"0100e16f-0000-5600-0000-6a3c0e340000"', '_attachments': 'attachments/', '_ts': 1782320692}


Get by query {'id': 'c37030d0-2c3b-4359-82de-d34c9ca20b94', 'userId': 'user_608130', 'product': 'product-385', 'price': 21656, 'status': 'pending', 'country': 'Ukraine', 'city': 'Mykolaiv', 'street': 'prospekt Nebesnoi Sotni , 34',

 '_rid': 'GGgAAJ9tUtIJAAAAAAAAAA==', '_self': 'dbs/GGgAAA==/colls/GGgAAJ9tUtI=/docs/GGgAAJ9tUtIJAAAAAAAAAA==/', '_etag': '"0100e16f-0000-5600-0000-6a3c0e340000"', '_attachments': 'attachments/', '_ts': 1782320692}
"""


