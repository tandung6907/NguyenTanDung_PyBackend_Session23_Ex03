from fastapi import APIRouter, Depends, status
from dependencies.authentication import get_current_user
from dependencies.authorization import require_admin
from schemas.schemas import (
    PublishResponse,
    ResourceCreate,
    ResourceResponse,
)
from services.resource_service import (
    create_resource,
    delete_resource,
    get_resource,
    get_visible_resources,
    publish_resource,
)

router = APIRouter(prefix="/resources", tags=["Resources"])

@router.get("", response_model=list[ResourceResponse])
def list_resources(current_user=Depends(get_current_user)):
    return get_visible_resources(current_user)

@router.get("/{resource_id}", response_model=ResourceResponse)
def detail_resource(
    resource_id: int,
    current_user=Depends(get_current_user)
):
    return get_resource(resource_id, current_user)

@router.post(
    "",
    response_model=ResourceResponse,
    status_code=status.HTTP_201_CREATED
)
def create(
    data: ResourceCreate,
    admin=Depends(require_admin)
):
    return create_resource(data, admin)

@router.patch(
    "/{resource_id}/publish",
    response_model=PublishResponse
)
def publish(
    resource_id: int,
    admin=Depends(require_admin)
):
    return publish_resource(resource_id)

@router.delete(
    "/{resource_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete(
    resource_id: int,
    admin=Depends(require_admin)
):
    delete_resource(resource_id)
