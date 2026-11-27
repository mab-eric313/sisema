from modules.auth.auth_model import *
from modules.item.item_model import *
from modules.user.user_model import *
from modules.user_role.user_role_model import *
from modules.role.role_model import *
from modules.manajemen_rbac.manajemen_rbac_model import *


class Message(SQLModel):
    message: str
