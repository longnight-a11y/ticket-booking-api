from fastapi import FastAPI

from app.routers import auth, users, events, admin
from app.core.logging import setup_logging

setup_logging()

app = FastAPI()

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(events.router)
app.include_router(admin.router)


# 何かしら書いてあるファイルは全部OK （いまのところは）
# claudeのアドバイスは全部反映させた。あとはGPTのレビューみる
# その後、pytest