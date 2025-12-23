from fastapi import APIRouter
from .auth import router as auth_router
from .accounts import router as accounts_router
from .contacts import router as contacts_router
from .opportunities import router as opportunities_router
from .activities import router as activities_router
from .admin import router as admin_router
from .dashboard import router as dashboard_router
from .kam_plan import router as kam_plan_router
from .prioritization import router as prioritization_router
from .value_matrix import router as value_matrix_router
from .reports import router as reports_router

router = APIRouter(prefix="/api/v1")

router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])
router.include_router(accounts_router, prefix="/accounts", tags=["Accounts"])
router.include_router(contacts_router, prefix="/contacts", tags=["Contacts"])
router.include_router(opportunities_router, prefix="/opportunities", tags=["Opportunities"])
router.include_router(activities_router, prefix="/activities", tags=["Activities"])
router.include_router(admin_router, prefix="/admin", tags=["Administration"])
router.include_router(kam_plan_router, prefix="/kam-plan", tags=["KAM Plan"])
router.include_router(prioritization_router, prefix="/prioritization", tags=["Prioritization"])
router.include_router(value_matrix_router, prefix="/value-matrix", tags=["Value Matrix"])
router.include_router(reports_router, prefix="/reports", tags=["Reports"])

__all__ = ["router"]
