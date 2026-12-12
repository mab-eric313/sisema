from fastapi import APIRouter

from api.routes import test
from modules.auth import auth_controller
from modules.evaluasi import evaluasi_controller
from modules.item import item_controller
from modules.jabatan import jabatan_controller
from modules.keuangan import keuangan_controller
from modules.manajemen_rbac import manajemen_rbac_controller
from modules.periode_kepengurusan import periode_kepengurusan_controller
from modules.program_kerja import program_kerja_controller
from modules.repositori import repositori_controller
from modules.role import role_controller
from modules.unit import unit_controller
from modules.user import user_controller
from modules.user_role import user_role_controller
from modules.utils import utils_controller

api_router = APIRouter()
api_router.include_router(test.router)
api_router.include_router(auth_controller.router)
api_router.include_router(item_controller.router)
api_router.include_router(jabatan_controller.router)
api_router.include_router(manajemen_rbac_controller.router)
api_router.include_router(periode_kepengurusan_controller.router)
api_router.include_router(program_kerja_controller.router)
api_router.include_router(repositori_controller.router)
api_router.include_router(role_controller.router)
api_router.include_router(unit_controller.router)
api_router.include_router(user_controller.router)
api_router.include_router(user_role_controller.router)
api_router.include_router(utils_controller.router)
api_router.include_router(keuangan_controller.router)
api_router.include_router(evaluasi_controller.router)
