from modules.auth.auth_model import *
from modules.item.item_model import *
from modules.user.user_model import *


class Message(SQLModel):
    message: str
