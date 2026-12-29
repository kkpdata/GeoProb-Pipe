

def test_worker(tmp_path):
    ##
    from geoprob_pipe.calculations.systems.build_and_run import _worker, _init_worker
    from repo_utils.utils import repository_root_path
    import os
    from geoprob_pipe.cmd_app.cmd import ApplicationSettings
    from shutil import copy2

    app_settings = ApplicationSettings()
    repo_root = repository_root_path()
    source_filepath = os.path.join(
        repo_root, "tests", "systeem_testen", "224", "Traject224_MORIA_WBN_prob.geoprob_pipe.gpkg")
    filepath = str(tmp_path / "Traject224_MORIA_WBN_prob.geoprob_pipe.gpkg")
    copy2(source_filepath, filepath)
    app_settings.workspace_dir = os.path.dirname(filepath)
    app_settings.geopackage_filename = os.path.basename(filepath)
    model = app_settings.geohydrologisch_model
    _init_worker(
        geohydrologisch_model=model,
        geopackage_filepath=filepath,
        to_run_vakken_ids=None)
    result = _worker(row_unique={'uittredepunt_id': 1, 'ondergrondscenario_naam': 'scenario1', 'vak_id': 4})

    ##


def test_build_and_run_system_calculations(tmp_path):
    ##

    from geoprob_pipe import GeoProbPipe
    from repo_utils.utils import repository_root_path
    import os
    from geoprob_pipe.cmd_app.cmd import ApplicationSettings
    from shutil import copy2

    app_settings = ApplicationSettings()
    repo_root = repository_root_path()
    source_filepath = os.path.join(
        repo_root, "tests", "systeem_testen", "224", "Traject224_MORIA_WBN_prob.geoprob_pipe.gpkg")
    filepath = str(tmp_path / "Traject224_MORIA_WBN_prob.geoprob_pipe.gpkg")
    copy2(source_filepath, filepath)
    app_settings.workspace_dir = os.path.dirname(filepath)
    app_settings.geopackage_filename = os.path.basename(filepath)
    app_settings.to_run = "vakken:4,5"
    _ = GeoProbPipe(app_settings)

    ##
