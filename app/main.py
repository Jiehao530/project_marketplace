from fastapi import FastAPI
from routers import users, profiles, products, my_debit_card, my_shopping_cart

app = FastAPI()
#uvicorn main:app --reload

app.include_router(users.router)
app.include_router(profiles.router)
app.include_router(products.router)
app.include_router(my_debit_card.router)
app.include_router(my_shopping_cart.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)