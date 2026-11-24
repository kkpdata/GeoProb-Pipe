from contextlib import contextmanager
from types import SimpleNamespace
import importlib.resources
import sqlite3

from openpyxl import load_workbook
from pandas import DataFrame
import pytest

import geoprob_pipe.cmd_app.parameter_input.export_input_parameter_excel as module


def test_importlib_resources_path_raises_for_unknown_package():
    with pytest.raises(ModuleNotFoundError, match="No module named 'unknown_package'"):
        with importlib.resources.path(
            package="unknown_package",
            resource="resource.txt",
        ):
            pass


def test_export_input_parameter_tables_uses_resource_arguments(
    app_settings,
    monkeypatch,
):
    app_settings.datetime_stamp = "2026-01-01_120000"

    with sqlite3.connect(app_settings.geopackage_filepath) as conn:
        conn.execute(
            'CREATE TABLE geoprob_pipe_metadata ("values" TEXT, metadata_type TEXT)'
        )
        conn.execute(
            "INSERT INTO geoprob_pipe_metadata VALUES (?, ?)",
            ("model4a", "geohydrologisch_model"),
        )

    @contextmanager
    def resource_path(package, resource):
        resource_path = importlib.resources.files(package).joinpath(resource)
        with importlib.resources.as_file(resource_path) as path:
            yield path

    monkeypatch.setattr(module.importlib.resources, "path", resource_path)
    monkeypatch.setattr(
        module,
        "join_vak_naam",
        lambda df, app_settings: df.assign(vak_naam="Vak 1")[
            ["vak_id", "vak_naam", "naam", "kans"]
        ],
    )

    tables = SimpleNamespace(
        df_scenario_invoer=DataFrame(
            [{"vak_id": 1, "naam": "Scenario 1", "kans": 0.5}]
        ),
        df_parameter_invoer=DataFrame(
            [
                {
                    "parameter": "L_achterland",
                    "scope": "traject",
                    "scope_referentie": "1",
                    "ondergrondscenario_naam": "default",
                    "distribution_type": "deterministic",
                    "mean": 3500.0,
                    "variation": None,
                    "deviation": None,
                    "minimum": None,
                    "maximum": None,
                    "fragility_values_ref": None,
                    "bronnen": "test",
                    "opmerking": None,
                }
            ]
        ),
        df_fragility_values_invoer=DataFrame(
            [{"fragility_values_ref": "curve_1", "waarde": 1.0, "kans": 0.5}]
        ),
        df_correlatie_invoer=DataFrame(
            [{"parameter_a": "a", "parameter_b": "b", "correlation": 0.1}]
        ),
    )

    module.export_input_parameter_tables(app_settings, tables)

    export_path = (
        app_settings.workspace_dir
        + "/exports/2026-01-01_120000/parameter_input_process/input_parameters.xlsx"
    )
    workbook = load_workbook(export_path)

    assert {
        "Geohydrologisch model",
        "Scenario invoer",
        "Parameter invoer",
        "Fragility values",
        "Correlatie invoer",
    }.issubset(workbook.sheetnames)
    assert workbook["Geohydrologisch model"]["A1"].value == "Geohydrologisch model 'Model 4a'"
    assert workbook["Scenario invoer"]["B4"].value == "Vak 1"
    assert workbook["Parameter invoer"]["A5"].value == "L_achterland"
