import pandas as pd
import pytest
from app.utils import data_processing

@pytest.fixture
def entities():
    return [
        {'id': 1, 'properties': {'length': 12, 'width': 5}},
        {'id': 2, 'properties': {'length': 8,  'width': 7}},
        {'id': 3, 'properties': {'length': 15, 'width': 6}},
        {'id': 4, 'properties': {'length': 10, 'width': 8}},
        {'id': 5, 'properties': {'length': 20, 'width': 9}},
        {'id': 6, 'properties': {'length': 7,  'width': 4}},
        {'id': 7, 'properties': {'length': 13, 'width': 5}},
        {'id': 8, 'properties': {'length': 9,  'width': 7}},
        {'id': 9, 'properties': {'length': 11, 'width': 6}},
        {'id': 10,'properties': {'length': 14, 'width': 8}},
    ]

def test_dicts_to_df(entities):
    df = data_processing.dicts_to_df(entities)
    assert isinstance(df, pd.DataFrame)
    assert 'properties.length' in df.columns
    assert 'properties.width' in df.columns
    assert len(df) == 10

def test_df_to_dicts(entities):
    df = data_processing.dicts_to_df(entities)
    dicts = data_processing.df_to_dicts(entities, df)
    assert len(dicts) == 10
    assert entities == dicts

def test_compute_aggregated_results(entities):
    stats = data_processing.compute_aggregated_results(entities, 'properties.length')
    assert stats['sum'] == pytest.approx(119.0)
    assert stats['mean'] == pytest.approx(11.9)
    assert stats['min'] == pytest.approx(7.0)
    assert stats['max'] == pytest.approx(20.0)
    assert stats['count'] == pytest.approx(10.0)