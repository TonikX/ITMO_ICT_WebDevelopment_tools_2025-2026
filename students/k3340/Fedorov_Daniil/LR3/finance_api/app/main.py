from fastapi import FastAPI

from app.routers import auth, users, categories, tags, transactions, budgets, goals, reports, parser


app = FastAPI(title="Personal Finance API")


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(categories.router)
app.include_router(tags.router)
app.include_router(transactions.router)
app.include_router(budgets.router)
app.include_router(goals.router)
app.include_router(reports.router)
app.include_router(parser.router)


@app.get("/")
def root():
    return {"message": "Personal Finance API is working"}
