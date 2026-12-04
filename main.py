from fastapi import FastAPI
from database import Base, engine
import models

from routers import books, authors, categories, members, issues, fines,reports

app = FastAPI(
    title="Library Management System API",
    description="REST API for managing library operations",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

app.include_router(books.router)
app.include_router(authors.router)
app.include_router(categories.router)
app.include_router(members.router)
app.include_router(issues.router)
app.include_router(fines.router)
app.include_router(reports.router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Library Management System API"
    }

@app.get("/db-test")
def database_test():
    try:
        with engine.connect() as connection:
            return {
                "message": "MySQL Database Connected Successfully!"
            }
    except Exception as e:
        return {
            "error": str(e)
        }
