from modules.auth.auth_model import *
from modules.item.item_model import *
from modules.manajemen_rbac.manajemen_rbac_model import *
from modules.program_kerja.program_kerja_model import *
from modules.repositori.repositori_model import *
from modules.repositori_versi.repositori_versi_model import *
from modules.role.role_model import *
from modules.unit.unit_model import *
from modules.user.user_model import *
from modules.user_role.user_role_model import *
from modules.keuangan.keuangan_model import *
from modules.evaluasi.evaluasi_model import *


class Message(SQLModel):
    message: str
