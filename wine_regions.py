"""
Wine region reference data for map and autocomplete.
Contains lat/lng for major wine regions worldwide,
with detailed French regions (sub-appellations).
"""

FRENCH_REGIONS = [
    # Bordeaux
    {'name': 'Bordeaux', 'parent': None, 'country': 'France', 'lat': 44.84, 'lng': -0.58, 'zoom': 9},
    {'name': 'Medoc', 'parent': 'Bordeaux', 'country': 'France', 'lat': 45.15, 'lng': -0.85, 'zoom': 11},
    {'name': 'Saint-Emilion', 'parent': 'Bordeaux', 'country': 'France', 'lat': 44.89, 'lng': -0.15, 'zoom': 12},
    {'name': 'Pauillac', 'parent': 'Bordeaux', 'country': 'France', 'lat': 45.20, 'lng': -0.75, 'zoom': 13},
    {'name': 'Margaux', 'parent': 'Bordeaux', 'country': 'France', 'lat': 45.04, 'lng': -0.67, 'zoom': 13},
    {'name': 'Pomerol', 'parent': 'Bordeaux', 'country': 'France', 'lat': 44.93, 'lng': -0.20, 'zoom': 13},
    {'name': 'Graves', 'parent': 'Bordeaux', 'country': 'France', 'lat': 44.72, 'lng': -0.52, 'zoom': 11},
    {'name': 'Sauternes', 'parent': 'Bordeaux', 'country': 'France', 'lat': 44.53, 'lng': -0.35, 'zoom': 12},
    {'name': 'Pessac-Leognan', 'parent': 'Bordeaux', 'country': 'France', 'lat': 44.73, 'lng': -0.62, 'zoom': 12},
    {'name': 'Saint-Julien', 'parent': 'Bordeaux', 'country': 'France', 'lat': 45.16, 'lng': -0.74, 'zoom': 13},
    {'name': 'Haut-Medoc', 'parent': 'Bordeaux', 'country': 'France', 'lat': 45.05, 'lng': -0.72, 'zoom': 11},
    {'name': 'Entre-Deux-Mers', 'parent': 'Bordeaux', 'country': 'France', 'lat': 44.73, 'lng': -0.22, 'zoom': 11},
    {'name': 'Fronsac', 'parent': 'Bordeaux', 'country': 'France', 'lat': 44.92, 'lng': -0.27, 'zoom': 13},
    # Bourgogne
    {'name': 'Bourgogne', 'parent': None, 'country': 'France', 'lat': 47.04, 'lng': 4.84, 'zoom': 9},
    {'name': 'Chablis', 'parent': 'Bourgogne', 'country': 'France', 'lat': 47.81, 'lng': 3.80, 'zoom': 12},
    {'name': 'Cote de Nuits', 'parent': 'Bourgogne', 'country': 'France', 'lat': 47.16, 'lng': 4.97, 'zoom': 12},
    {'name': 'Cote de Beaune', 'parent': 'Bourgogne', 'country': 'France', 'lat': 46.96, 'lng': 4.83, 'zoom': 12},
    {'name': 'Maconnais', 'parent': 'Bourgogne', 'country': 'France', 'lat': 46.31, 'lng': 4.83, 'zoom': 11},
    {'name': 'Gevrey-Chambertin', 'parent': 'Bourgogne', 'country': 'France', 'lat': 47.23, 'lng': 4.97, 'zoom': 14},
    {'name': 'Meursault', 'parent': 'Bourgogne', 'country': 'France', 'lat': 46.98, 'lng': 4.77, 'zoom': 14},
    {'name': 'Pommard', 'parent': 'Bourgogne', 'country': 'France', 'lat': 47.00, 'lng': 4.79, 'zoom': 14},
    {'name': 'Puligny-Montrachet', 'parent': 'Bourgogne', 'country': 'France', 'lat': 46.94, 'lng': 4.75, 'zoom': 14},
    {'name': 'Nuits-Saint-Georges', 'parent': 'Bourgogne', 'country': 'France', 'lat': 47.14, 'lng': 4.95, 'zoom': 14},
    {'name': 'Vosne-Romanee', 'parent': 'Bourgogne', 'country': 'France', 'lat': 47.17, 'lng': 4.96, 'zoom': 14},
    # Vallee du Rhone
    {'name': 'Vallee du Rhone', 'parent': None, 'country': 'France', 'lat': 44.09, 'lng': 4.67, 'zoom': 9},
    {'name': 'Chateauneuf-du-Pape', 'parent': 'Vallee du Rhone', 'country': 'France', 'lat': 44.06, 'lng': 4.83, 'zoom': 13},
    {'name': 'Cote-Rotie', 'parent': 'Vallee du Rhone', 'country': 'France', 'lat': 45.49, 'lng': 4.80, 'zoom': 13},
    {'name': 'Hermitage', 'parent': 'Vallee du Rhone', 'country': 'France', 'lat': 45.08, 'lng': 4.83, 'zoom': 13},
    {'name': 'Crozes-Hermitage', 'parent': 'Vallee du Rhone', 'country': 'France', 'lat': 45.06, 'lng': 4.84, 'zoom': 13},
    {'name': 'Gigondas', 'parent': 'Vallee du Rhone', 'country': 'France', 'lat': 44.17, 'lng': 5.00, 'zoom': 13},
    {'name': 'Vacqueyras', 'parent': 'Vallee du Rhone', 'country': 'France', 'lat': 44.15, 'lng': 4.98, 'zoom': 13},
    {'name': 'Cotes du Rhone', 'parent': 'Vallee du Rhone', 'country': 'France', 'lat': 44.30, 'lng': 4.75, 'zoom': 10},
    {'name': 'Saint-Joseph', 'parent': 'Vallee du Rhone', 'country': 'France', 'lat': 45.25, 'lng': 4.80, 'zoom': 12},
    {'name': 'Cornas', 'parent': 'Vallee du Rhone', 'country': 'France', 'lat': 44.97, 'lng': 4.84, 'zoom': 14},
    # Loire
    {'name': 'Loire', 'parent': None, 'country': 'France', 'lat': 47.38, 'lng': 0.69, 'zoom': 8},
    {'name': 'Sancerre', 'parent': 'Loire', 'country': 'France', 'lat': 47.33, 'lng': 2.84, 'zoom': 12},
    {'name': 'Muscadet', 'parent': 'Loire', 'country': 'France', 'lat': 47.10, 'lng': -1.55, 'zoom': 11},
    {'name': 'Vouvray', 'parent': 'Loire', 'country': 'France', 'lat': 47.41, 'lng': 0.80, 'zoom': 12},
    {'name': 'Chinon', 'parent': 'Loire', 'country': 'France', 'lat': 47.17, 'lng': 0.24, 'zoom': 12},
    {'name': 'Bourgueil', 'parent': 'Loire', 'country': 'France', 'lat': 47.28, 'lng': 0.17, 'zoom': 12},
    {'name': 'Pouilly-Fume', 'parent': 'Loire', 'country': 'France', 'lat': 47.28, 'lng': 2.96, 'zoom': 12},
    {'name': 'Anjou', 'parent': 'Loire', 'country': 'France', 'lat': 47.47, 'lng': -0.55, 'zoom': 10},
    {'name': 'Savennieres', 'parent': 'Loire', 'country': 'France', 'lat': 47.39, 'lng': -0.63, 'zoom': 13},
    # Alsace
    {'name': 'Alsace', 'parent': None, 'country': 'France', 'lat': 48.17, 'lng': 7.30, 'zoom': 10},
    # Champagne
    {'name': 'Champagne', 'parent': None, 'country': 'France', 'lat': 49.04, 'lng': 3.95, 'zoom': 9},
    {'name': 'Montagne de Reims', 'parent': 'Champagne', 'country': 'France', 'lat': 49.15, 'lng': 3.95, 'zoom': 11},
    {'name': 'Cote des Blancs', 'parent': 'Champagne', 'country': 'France', 'lat': 48.92, 'lng': 3.95, 'zoom': 11},
    # Languedoc-Roussillon
    {'name': 'Languedoc', 'parent': None, 'country': 'France', 'lat': 43.25, 'lng': 2.85, 'zoom': 8},
    {'name': 'Corbieres', 'parent': 'Languedoc', 'country': 'France', 'lat': 43.05, 'lng': 2.63, 'zoom': 11},
    {'name': 'Minervois', 'parent': 'Languedoc', 'country': 'France', 'lat': 43.28, 'lng': 2.58, 'zoom': 11},
    {'name': 'Pic Saint-Loup', 'parent': 'Languedoc', 'country': 'France', 'lat': 43.78, 'lng': 3.80, 'zoom': 12},
    {'name': 'Roussillon', 'parent': None, 'country': 'France', 'lat': 42.60, 'lng': 2.80, 'zoom': 10},
    {'name': 'Banyuls', 'parent': 'Roussillon', 'country': 'France', 'lat': 42.48, 'lng': 3.13, 'zoom': 13},
    # Provence
    {'name': 'Provence', 'parent': None, 'country': 'France', 'lat': 43.46, 'lng': 6.04, 'zoom': 9},
    {'name': 'Bandol', 'parent': 'Provence', 'country': 'France', 'lat': 43.17, 'lng': 5.75, 'zoom': 12},
    {'name': 'Cassis', 'parent': 'Provence', 'country': 'France', 'lat': 43.21, 'lng': 5.54, 'zoom': 13},
    {'name': 'Cotes de Provence', 'parent': 'Provence', 'country': 'France', 'lat': 43.45, 'lng': 6.20, 'zoom': 10},
    # Sud-Ouest
    {'name': 'Sud-Ouest', 'parent': None, 'country': 'France', 'lat': 43.60, 'lng': 1.44, 'zoom': 8},
    {'name': 'Cahors', 'parent': 'Sud-Ouest', 'country': 'France', 'lat': 44.45, 'lng': 1.44, 'zoom': 11},
    {'name': 'Madiran', 'parent': 'Sud-Ouest', 'country': 'France', 'lat': 43.53, 'lng': 0.03, 'zoom': 12},
    {'name': 'Bergerac', 'parent': 'Sud-Ouest', 'country': 'France', 'lat': 44.85, 'lng': 0.48, 'zoom': 11},
    {'name': 'Gaillac', 'parent': 'Sud-Ouest', 'country': 'France', 'lat': 43.90, 'lng': 1.90, 'zoom': 11},
    {'name': 'Irouleguy', 'parent': 'Sud-Ouest', 'country': 'France', 'lat': 43.17, 'lng': -1.23, 'zoom': 12},
    {'name': 'Jurançon', 'parent': 'Sud-Ouest', 'country': 'France', 'lat': 43.27, 'lng': -0.42, 'zoom': 12},
    # Jura
    {'name': 'Jura', 'parent': None, 'country': 'France', 'lat': 46.73, 'lng': 5.90, 'zoom': 10},
    {'name': 'Chateau-Chalon', 'parent': 'Jura', 'country': 'France', 'lat': 46.75, 'lng': 5.77, 'zoom': 13},
    {'name': 'Arbois', 'parent': 'Jura', 'country': 'France', 'lat': 46.90, 'lng': 5.77, 'zoom': 12},
    # Savoie
    {'name': 'Savoie', 'parent': None, 'country': 'France', 'lat': 45.56, 'lng': 5.92, 'zoom': 10},
    # Corse
    {'name': 'Corse', 'parent': None, 'country': 'France', 'lat': 42.15, 'lng': 9.10, 'zoom': 9},
    {'name': 'Patrimonio', 'parent': 'Corse', 'country': 'France', 'lat': 42.67, 'lng': 9.37, 'zoom': 12},
    # Beaujolais
    {'name': 'Beaujolais', 'parent': None, 'country': 'France', 'lat': 46.15, 'lng': 4.60, 'zoom': 10},
    {'name': 'Morgon', 'parent': 'Beaujolais', 'country': 'France', 'lat': 46.13, 'lng': 4.68, 'zoom': 13},
    {'name': 'Fleurie', 'parent': 'Beaujolais', 'country': 'France', 'lat': 46.19, 'lng': 4.70, 'zoom': 13},
    {'name': 'Moulin-a-Vent', 'parent': 'Beaujolais', 'country': 'France', 'lat': 46.20, 'lng': 4.73, 'zoom': 13},
]

WORLD_REGIONS = [
    # Italie
    {'name': 'Toscana', 'parent': None, 'country': 'Italie', 'lat': 43.35, 'lng': 11.35, 'zoom': 9},
    {'name': 'Chianti', 'parent': 'Toscana', 'country': 'Italie', 'lat': 43.46, 'lng': 11.25, 'zoom': 11},
    {'name': 'Brunello di Montalcino', 'parent': 'Toscana', 'country': 'Italie', 'lat': 43.06, 'lng': 11.49, 'zoom': 12},
    {'name': 'Bolgheri', 'parent': 'Toscana', 'country': 'Italie', 'lat': 43.22, 'lng': 10.62, 'zoom': 12},
    {'name': 'Piemonte', 'parent': None, 'country': 'Italie', 'lat': 44.70, 'lng': 8.03, 'zoom': 9},
    {'name': 'Barolo', 'parent': 'Piemonte', 'country': 'Italie', 'lat': 44.61, 'lng': 7.94, 'zoom': 12},
    {'name': 'Barbaresco', 'parent': 'Piemonte', 'country': 'Italie', 'lat': 44.73, 'lng': 8.08, 'zoom': 12},
    {'name': 'Veneto', 'parent': None, 'country': 'Italie', 'lat': 45.44, 'lng': 12.33, 'zoom': 9},
    {'name': 'Amarone', 'parent': 'Veneto', 'country': 'Italie', 'lat': 45.52, 'lng': 10.87, 'zoom': 11},
    {'name': 'Sicilia', 'parent': None, 'country': 'Italie', 'lat': 37.60, 'lng': 14.02, 'zoom': 8},
    # Espagne
    {'name': 'Rioja', 'parent': None, 'country': 'Espagne', 'lat': 42.46, 'lng': -2.45, 'zoom': 10},
    {'name': 'Ribera del Duero', 'parent': None, 'country': 'Espagne', 'lat': 41.63, 'lng': -3.68, 'zoom': 10},
    {'name': 'Priorat', 'parent': None, 'country': 'Espagne', 'lat': 41.19, 'lng': 0.75, 'zoom': 11},
    {'name': 'Jerez', 'parent': None, 'country': 'Espagne', 'lat': 36.68, 'lng': -6.14, 'zoom': 11},
    # Portugal
    {'name': 'Douro', 'parent': None, 'country': 'Portugal', 'lat': 41.16, 'lng': -7.79, 'zoom': 10},
    {'name': 'Alentejo', 'parent': None, 'country': 'Portugal', 'lat': 38.57, 'lng': -7.91, 'zoom': 9},
    {'name': 'Dao', 'parent': None, 'country': 'Portugal', 'lat': 40.53, 'lng': -7.90, 'zoom': 10},
    # Allemagne
    {'name': 'Mosel', 'parent': None, 'country': 'Allemagne', 'lat': 49.97, 'lng': 7.10, 'zoom': 10},
    {'name': 'Rheingau', 'parent': None, 'country': 'Allemagne', 'lat': 50.03, 'lng': 8.05, 'zoom': 11},
    # USA
    {'name': 'Napa Valley', 'parent': None, 'country': 'USA', 'lat': 38.50, 'lng': -122.27, 'zoom': 11},
    {'name': 'Sonoma', 'parent': None, 'country': 'USA', 'lat': 38.29, 'lng': -122.46, 'zoom': 11},
    {'name': 'Willamette Valley', 'parent': None, 'country': 'USA', 'lat': 45.22, 'lng': -123.19, 'zoom': 10},
    {'name': 'Paso Robles', 'parent': None, 'country': 'USA', 'lat': 35.63, 'lng': -120.69, 'zoom': 11},
    # Argentine
    {'name': 'Mendoza', 'parent': None, 'country': 'Argentine', 'lat': -32.89, 'lng': -68.83, 'zoom': 9},
    {'name': 'Salta', 'parent': None, 'country': 'Argentine', 'lat': -24.79, 'lng': -65.41, 'zoom': 9},
    # Chili
    {'name': 'Valle Central', 'parent': None, 'country': 'Chili', 'lat': -34.17, 'lng': -70.74, 'zoom': 9},
    {'name': 'Colchagua', 'parent': None, 'country': 'Chili', 'lat': -34.67, 'lng': -71.21, 'zoom': 10},
    # Australie
    {'name': 'Barossa Valley', 'parent': None, 'country': 'Australie', 'lat': -34.56, 'lng': 138.95, 'zoom': 11},
    {'name': 'Margaret River', 'parent': None, 'country': 'Australie', 'lat': -33.95, 'lng': 115.07, 'zoom': 10},
    {'name': 'Hunter Valley', 'parent': None, 'country': 'Australie', 'lat': -32.79, 'lng': 151.28, 'zoom': 10},
    # Afrique du Sud
    {'name': 'Stellenbosch', 'parent': None, 'country': 'Afrique du Sud', 'lat': -33.93, 'lng': 18.86, 'zoom': 12},
    {'name': 'Franschhoek', 'parent': None, 'country': 'Afrique du Sud', 'lat': -33.87, 'lng': 19.12, 'zoom': 12},
    # Nouvelle-Zelande
    {'name': 'Marlborough', 'parent': None, 'country': 'Nouvelle-Zelande', 'lat': -41.51, 'lng': 173.95, 'zoom': 10},
    {'name': 'Central Otago', 'parent': None, 'country': 'Nouvelle-Zelande', 'lat': -45.03, 'lng': 169.22, 'zoom': 10},
    # Autriche
    {'name': 'Wachau', 'parent': None, 'country': 'Autriche', 'lat': 48.37, 'lng': 15.42, 'zoom': 11},
    # Grece
    {'name': 'Santorin', 'parent': None, 'country': 'Grece', 'lat': 36.39, 'lng': 25.46, 'zoom': 12},
    # Liban
    {'name': 'Bekaa', 'parent': None, 'country': 'Liban', 'lat': 33.85, 'lng': 35.90, 'zoom': 10},
    # Georgie
    {'name': 'Kakheti', 'parent': None, 'country': 'Georgie', 'lat': 41.65, 'lng': 45.70, 'zoom': 9},
]

ALL_REGIONS = FRENCH_REGIONS + WORLD_REGIONS


def get_all_regions():
    return ALL_REGIONS


def get_french_regions():
    return FRENCH_REGIONS


def find_region(name, country=None):
    name_lower = name.lower()
    for r in ALL_REGIONS:
        if r['name'].lower() == name_lower:
            if country is None or r['country'].lower() == country.lower():
                return r
    return None


def get_region_suggestions(partial):
    partial_lower = partial.lower()
    return [r for r in ALL_REGIONS if partial_lower in r['name'].lower()]
