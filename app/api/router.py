# app/api/router.py
from fastapi import APIRouter
from app.api import (
    routes_samples,
    routes_projects,
    routes_admin,
    routes_locations,
    routes_shipments,
    routes_scores,
    routes_users,
    routes_requests,
    routes_documents,
    routes_auth_sso
)

router = APIRouter()

router.include_router(routes_samples.router)
router.include_router(routes_projects.router)
router.include_router(routes_admin.router)
router.include_router(routes_locations.router)
router.include_router(routes_shipments.router)
router.include_router(routes_scores.router)
router.include_router(routes_users.router)
router.include_router(routes_requests.router)
router.include_router(routes_documents.router)
router.include_router(routes_auth_sso.router)



