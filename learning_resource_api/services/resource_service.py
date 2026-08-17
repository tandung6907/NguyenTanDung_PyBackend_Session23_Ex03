from fastapi import HTTPException, status
from data.store import resources

def get_visible_resources(current_user):
    if current_user["role"] == "admin":
        return resources

    return [
        resource
        for resource in resources
        if resource["is_published"]
    ]

def get_resource(resource_id: int, current_user):
    resource = next(
        (item for item in resources if item["id"] == resource_id),
        None
    )

    if resource is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found"
        )

    if current_user["role"] != "admin" and not resource["is_published"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found"
        )

    return resource

def create_resource(data, current_user):
    new_id = max([item["id"] for item in resources], default=0) + 1

    resource = {
        "id": new_id,
        "title": data.title,
        "description": data.description,
        "url": str(data.url),
        "is_published": False,
        "created_by": current_user["username"],
    }

    resources.append(resource)
    return resource

def publish_resource(resource_id: int):
    resource = next(
        (item for item in resources if item["id"] == resource_id),
        None
    )

    if resource is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found"
        )

    resource["is_published"] = True

    return {
        "id": resource["id"],
        "is_published": resource["is_published"]
    }

def delete_resource(resource_id: int):
    resource = next(
        (item for item in resources if item["id"] == resource_id),
        None
    )

    if resource is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found"
        )

    resources.remove(resource)
