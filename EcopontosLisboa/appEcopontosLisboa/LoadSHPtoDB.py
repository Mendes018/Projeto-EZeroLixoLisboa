from django.contrib.gis.utils import LayerMapping
from appEcopontosLisboa.models import CollectionPoint, WasteCategory
from django.db.models import Q
import os


full_mapping = {
    'apa_code': 'codigo_apa',
    'description': 'descricao',
    'start_date': 'data_inici',
    'latitude': 'latitude',
    'longitude': 'longitude',
    'address': 'morada',
    'postal_code': 'codigo_pos',
    'locality': 'localidade',
    'location': 'POINT',
}

simple_mapping = {
    'description': 'nome',
    'locality': 'concelho',
    'latitude': 'latitude',
    'longitude': 'longitude',
    'location': 'POINT',
}


def get_waste_category_from_filename(file_name):
    file_name = file_name.lower()

    if 'eletronicos' in file_name:
        return 'Eléctricos e Electrónicos'
    elif 'pilhas' in file_name or 'baterias' in file_name:
        return 'Pilhas'
    elif 'lampadas' in file_name:
        return 'Lâmpadas'
    elif 'eletrodomesticos' in file_name:
        return 'Eletrodomésticos'
    elif 'informatica' in file_name:
        return 'Informática'
    else:
        return 'Outros'


def get_mapping_for_file(file_name):
    file_name = file_name.lower()

    if 'eletronicos' in file_name:
        return full_mapping
    else:
        return simple_mapping


def get_identifier_field(mapping):
    if 'apa_code' in mapping:
        return 'apa_code'
    return 'description'


def run():
    geo_data_folder = os.path.abspath(
        os.path.join(os.path.dirname(__file__), 'GeoData')
    )

    for file_name in os.listdir(geo_data_folder):
        if not file_name.lower().endswith('.shp'):
            continue

        shp_path = os.path.join(geo_data_folder, file_name)
        current_mapping = get_mapping_for_file(file_name)

        category_name = get_waste_category_from_filename(file_name)
        waste_category_obj, created = WasteCategory.objects.get_or_create(name=category_name)

        lm = LayerMapping(CollectionPoint, shp_path, current_mapping, transform=True, encoding='utf-8')
        lm.save(strict=True)

        identifier_field = get_identifier_field(current_mapping)

        filter_data = {'waste_category__isnull': True}

        CollectionPoint.objects.filter(**filter_data).update(waste_category=waste_category_obj)

        if 'postal_code' in current_mapping:
            CollectionPoint.objects.filter(
                waste_category=waste_category_obj
            ).exclude(
                Q(postal_code__startswith='1') | Q(postal_code__startswith='2')
            ).delete()