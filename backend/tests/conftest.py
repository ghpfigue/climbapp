import pytest
from rest_framework.test import APIClient


@pytest.fixture
def assert_owner_isolation():
    """Check a ViewSet seeded with one resource per athlete.

    Pass the list URL, both detail URLs, and a representative edit payload.
    """

    def check(*, own, foreign, list_url, own_url, foreign_url, changes, id_field="id"):
        owner_client = APIClient()
        owner_client.force_login(foreign.owner)
        original = owner_client.get(foreign_url)
        assert original.status_code == 200

        client = APIClient()
        client.force_login(own.owner)

        response = client.get(own_url)
        assert response.status_code == 200

        response = client.get(list_url)
        assert response.status_code == 200
        items = response.json()
        if isinstance(items, dict):
            assert items["next"] is None
            items = items["results"]
        assert [str(item[id_field]) for item in items] == [str(own.pk)]

        assert client.get(foreign_url).status_code == 404
        assert client.put(foreign_url, changes, format="json").status_code == 404
        assert client.patch(foreign_url, changes, format="json").status_code == 404
        assert client.delete(foreign_url).status_code == 404

        response = owner_client.get(foreign_url)
        assert response.status_code == 200
        assert response.json() == original.json()

    return check
