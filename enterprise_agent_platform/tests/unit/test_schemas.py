import pytest
from pydantic import ValidationError

from app.schemas.common import TenantCreate


def test_tenant_create_valid():

    tenant = TenantCreate(
        name="Acme Corporation",
        slug="acme",
    )

    assert tenant.name == "Acme Corporation"

    assert tenant.slug == "acme"


def test_tenant_create_invalid_slug():

    with pytest.raises(ValidationError):

        TenantCreate(
            name="Acme Corporation",
            slug="Acme Corporation",
        )


def test_tenant_create_invalid_name():

    with pytest.raises(ValidationError):

        TenantCreate(
            name="A",
            slug="acme",
        )