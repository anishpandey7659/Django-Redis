import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Redis.settings')
django.setup()

from Product.models import Product
import random

names = [
    "Laptop", "Phone", "Tablet", "Headphones", "Keyboard", "Mouse", "Monitor",
    "Charger", "Speaker", "Camera", "Watch", "Earbuds", "Printer", "Scanner",
    "Router", "Hard Drive", "SSD", "USB Hub", "Webcam", "Microphone",
    "Smartwatch", "Gaming Chair", "Desk Lamp", "Notebook", "Pen Drive",
    "Graphics Card", "RAM", "CPU Cooler", "Power Bank", "LED Strip",
    "Smart TV", "Air Purifier", "Coffee Maker", "Blender", "Toaster",
    "Rice Cooker", "Iron", "Vacuum Cleaner", "Fan", "Heater",
    "Bicycle", "Helmet", "Backpack", "Water Bottle", "Shoes",
    "Sunglasses", "Wallet", "Belt", "Watch Strap", "Phone Case"
]

descriptions = [
    "High quality product with premium finish",
    "Best in class performance and durability",
    "Budget friendly option for everyday use",
    "Premium grade material with 1 year warranty",
    "Latest model with advanced features",
    "Top rated item by customers worldwide",
    "Durable and reliable for long term use",
    "Lightweight design perfect for travel",
    "Fast performance with low power consumption",
    "Easy to use with simple setup process",
    "Eco friendly and energy efficient",
    "Compact size fits anywhere",
    "Wireless connectivity with Bluetooth 5.0",
    "Water resistant and shock proof",
    "Ergonomic design for comfortable use",
]

products = []
for i in range(100):
    product = Product(
        name=f"{random.choice(names)} {random.randint(1, 999)}",
        description=random.choice(descriptions),
        price=round(random.uniform(5.00, 999.99), 2),
        stock=random.randint(1, 100)
    )
    products.append(product)

Product.objects.bulk_create(products)
print("✅ 100 fake products inserted successfully!")