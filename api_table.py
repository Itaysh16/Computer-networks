import requests

endpoints = [
    ("Users", "https://jsonplaceholder.typicode.com/users", lambda item: (item["id"], item["name"], item["email"])),
    ("Posts", "https://jsonplaceholder.typicode.com/posts", lambda item: (item["id"], item["title"][:28], f"User {item['userId']}")),
    ("Todos", "https://jsonplaceholder.typicode.com/todos", lambda item: (item["id"], item["title"][:28], "Done" if item["completed"] else "Pending")),
]

print(f"{'Source':<8} | {'ID':<3} | {'Main Info':<28} | {'Extra'}")
print("-" * 65)

for source_name, url, extractor in endpoints:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    items = response.json()[:2]  # לוקחים 2 פריטים מכל API כדי שהטבלה תישאר קצרה וקריאה

    for item in items:
        item_id, main_info, extra = extractor(item)
        print(f"{source_name:<8} | {item_id:<3} | {main_info:<28} | {extra}")