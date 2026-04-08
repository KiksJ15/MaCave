"""
Vivino integration via undocumented API.
Searches wines, retrieves ratings, prices, drinking windows.
"""
import requests
import json

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json',
}
TIMEOUT = 10


def search_wines(query: str, per_page: int = 10) -> list:
    """Search Vivino for wines matching query text."""
    try:
        resp = requests.get(
            'https://www.vivino.com/api/explore/explore',
            params={
                'q': query,
                'page': 1,
                'per_page': per_page,
                'country_code': 'FR',
                'currency_code': 'EUR',
            },
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        results = []
        matches = data.get('explore_vintage', {}).get('matches', [])
        for match in matches:
            vintage = match.get('vintage', {})
            wine = vintage.get('wine', {})
            winery = wine.get('winery', {})
            region = wine.get('region', {})
            country = region.get('country', {})
            price = match.get('price', {})

            results.append({
                'id': str(wine.get('id', '')),
                'name': wine.get('name', ''),
                'winery': winery.get('name', ''),
                'vintage': vintage.get('year'),
                'region': region.get('name', ''),
                'country': country.get('name', ''),
                'rating': wine.get('statistics', {}).get('wine_ratings_average'),
                'ratings_count': wine.get('statistics', {}).get('wine_ratings_count'),
                'price': price.get('amount'),
                'thumb_url': vintage.get('image', {}).get('location', ''),
                'url': f"https://www.vivino.com{wine.get('seo_name', '')}",
                'grape_varieties': _extract_grapes(wine),
                'food_pairings': _extract_pairings(wine),
                'drink_from': _extract_drink_year(vintage, 'from'),
                'drink_until': _extract_drink_year(vintage, 'to'),
            })
        return results

    except requests.RequestException as e:
        print(f"Vivino search error: {e}")
        return []
    except (KeyError, json.JSONDecodeError) as e:
        print(f"Vivino parse error: {e}")
        return []


def get_wine_details(vivino_id: str) -> dict:
    """Get full wine details from Vivino by wine ID."""
    try:
        resp = requests.get(
            f'https://www.vivino.com/api/wines/{vivino_id}',
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
        wine = resp.json()

        winery = wine.get('winery', {})
        region = wine.get('region', {})
        country = region.get('country', {})
        stats = wine.get('statistics', {})

        return {
            'id': str(wine.get('id', '')),
            'name': wine.get('name', ''),
            'winery': winery.get('name', ''),
            'region': region.get('name', ''),
            'country': country.get('name', ''),
            'rating': stats.get('wine_ratings_average'),
            'ratings_count': stats.get('wine_ratings_count'),
            'grape_varieties': _extract_grapes(wine),
            'food_pairings': _extract_pairings(wine),
            'description': wine.get('description', ''),
            'url': f"https://www.vivino.com{wine.get('seo_name', '')}",
            'full_response': wine,
        }

    except Exception as e:
        print(f"Vivino details error: {e}")
        return None


def _extract_grapes(wine: dict) -> list:
    grapes = []
    for g in wine.get('grapes', []):
        name = g.get('name', '')
        if name:
            grapes.append(name)
    return grapes


def _extract_pairings(wine: dict) -> list:
    pairings = []
    for p in wine.get('food', []):
        name = p.get('name', '')
        if name:
            pairings.append(name)
    return pairings


def _extract_drink_year(vintage: dict, direction: str) -> int:
    """Extract drinking window year from vintage data."""
    try:
        window = vintage.get('wine', {}).get('vintage_type', {})
        if direction == 'from':
            return window.get('drink_start')
        else:
            return window.get('drink_end')
    except Exception:
        return None
