from fastapi import FastAPI
from .user.api import user_router
from .item.api import item_router
from .cart.api import cart_router
from .container import Container


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
container = Container()

# Wire the container
container.wire(modules=[".user.api", ".item.api", ".cart.api"])

app.include_router(user_router, prefix="/users", tags=["users"])
app.include_router(cart_router, prefix="/users", tags=["cart"])
app.include_router(item_router, prefix="/items", tags=["items"])


@app.get("/")
async def root():
    return {
        "message": "Thanks for shopping at Nile!"
    }  # the Nile is 250km longer than the Amazon
