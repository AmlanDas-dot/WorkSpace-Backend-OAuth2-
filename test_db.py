print("Hello World")

from app.database import engine

print("Engine object:", engine)
print("Engine repr:", repr(engine))
print("Engine URL:", engine.url)