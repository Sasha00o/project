from httpx import AsyncClient
import pytest


@pytest.mark.parametrize('search,date_from,date_to,status_code', [
    ('', '2030-06-12', '2030-06-07', 400),
    ('', '2030-06-12', '2030-06-30', 200),
    ('', '2030-06-12', '2030-07-15', 400)
])
async def test_search_hotels_with_available_rooms(search, date_from, date_to, status_code, ac: AsyncClient):
    response = await ac.get('/hotels/search', params={
        'search': search,
        'date_from': date_from,
        'date_to': date_to,
    })

    assert response.status_code == status_code
