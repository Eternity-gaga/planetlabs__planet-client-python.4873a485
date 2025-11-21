# Copyright 2021 Planet Labs, Inc.
# Copyright 2022 Planet Labs PBC.
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may not
# use this file except in compliance with the License. You may obtain a copy of
# the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations under
# the License.
"""Functionality for interacting with GeoJSON."""
import json
import logging
import typing

import geojson as gj
from jsonschema import Draft7Validator

from .constants import DATA_DIR
from .exceptions import GeoJSONError

GEOJSON_TYPES = ['Feature']

LOGGER = logging.getLogger(__name__)


def as_geom(data: dict) ->dict:
    """Extract the geometry from GeoJSON and validate.

    Parameters:
        data: GeoJSON geometry, Feature, or FeatureCollection.

    Returns:
        GeoJSON geometry.

    Raises:
        GeoJSONError: If data is not valid GeoJSON geometry, Feature,
            or FeatureCollection or if more than one Feature is in a
            FeatureCollection.
    """
    if 'type' in data and 'coordinates' in data:
        # It's already a geometry
        geom = data
    elif 'geometry' in data:
        # It's a Feature
        geom = data['geometry']
    elif 'features' in data:
        # It's a FeatureCollection
        features = data['features']
        if len(features) != 1:
            raise GeoJSONError(
                'FeatureCollection must contain exactly one feature')
        geom = features[0]['geometry']
    else:
        raise GeoJSONError('Invalid GeoJSON: must be geometry, Feature, or FeatureCollection')

    validate_geom(geom)
    return geom


def as_polygon(data: dict) -> dict:
    geom = as_geom(data)
    geom_type = geom['type']
    if geom_type.lower() != 'polygon':
        raise GeoJSONError(
            f'Invalid geometry type: {geom_type} is not Polygon.')
    return geom


def geom_from_geojson(data: dict) -> dict:
    """Get GeoJSON geometry from GeoJSON.

    Parameters:
        data: GeoJSON geometry, Feature, or FeatureCollection.

    Returns:
        GeoJSON geometry.

    Raises:
        planet.exceptions.GeoJSONError: If data is not valid GeoJSON
        geometry or contains multiple features.
    """
    if set(('coordinates', 'type')).issubset(set(data.keys())):
        try:
            # feature
            ret = as_geom(data['geometry'])
        except KeyError:
            try:
                # FeatureCollection
                features = data['features']
            except KeyError:
                raise GeoJSONError(f'Invalid GeoJSON: {data}')

            if len(features) > 1:
                raise GeoJSONError(
                    'FeatureCollection has multiple features. Only one feature'
                    ' can be used to get geometry.')

            ret = as_geom(features[0])
    else:
        # already a geom
        ret = data
    return ret


def validate_geom(data: dict):
    """Validate GeoJSON geometry.

    Parameters:
        data: GeoJSON geometry.

    Raises:
        planet.exceptions.GeoJSONError: If data is not a valid GeoJSON
        geometry.
    """
    if not isinstance(data, dict):
        raise GeoJSONError('Geometry must be a dictionary')
    
    required_keys = {'type', 'coordinates'}
    if not required_keys.issubset(data.keys()):
        raise GeoJSONError('Geometry must have both "type" and "coordinates" keys')
    
    if not isinstance(data['type'], str):
        raise GeoJSONError('Geometry type must be a string')
    
    if not isinstance(data['coordinates'], (list, tuple)):
        raise GeoJSONError('Geometry coordinates must be a list or tuple')
    
    # Additional validation could be added here for specific geometry types
    # and coordinate structure, but this covers the basic requirements


def as_featurecollection(features: typing.List[dict]) -> dict:
    """Combine the features in a FeatureCollection.

    Parameters:
        features: GeoJSON Feature objects to combine.

    Raises:
        planet.exceptions.GeoJSONError: If any features are not valid
        GeoJSON Feature objects.
    """

    def _check_all_features(obj):
        for f in obj:
            if not _is_instance_of(f, 'Feature'):
                raise GeoJSONError('object.' +
                                   f'{f} is not a valid GeoJSON Feature ')

    _check_all_features(features)
    return {'type': 'FeatureCollection', 'features': features}


def _is_instance_of(obj: dict, geojson_type: str) ->bool:
    """Determine if an object is a valid instance of a given GeoJSON type.

    Right now this is only used with the Feature GeoJSON type but this will
    be expanded.

    Parameters:
        obj: Input to check
        geojson_type: Name of geojson type to check


    Returns:
        Indication that the object is a valid instance of specified GeoJSON
        type.

    Raises:
        planet.exceptions.GeoJSONError: If geojson_type does not match a
        supported GeoJSON type.
    """
    if geojson_type not in GEOJSON_TYPES:
        raise GeoJSONError(f'Unsupported GeoJSON type: {geojson_type}')

    if geojson_type == 'Feature':
        try:
            if obj.get('type') != 'Feature':
                return False
            if 'geometry' not in obj:
                return False
            # Validate the geometry using existing function
            validate_geom(obj['geometry'])
            return True
        except (GeoJSONError, AttributeError):
            return False

    return False
