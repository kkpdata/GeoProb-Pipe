import os
from shutil import copy2
from geoprob_pipe import GeoProbPipe
from repo_utils.utils import repository_root_path
from geoprob_pipe.cmd_app.cmd import ApplicationSettings


def test_system(tmp_path):
    repo_root = repository_root_path()
    assert repo_root is not None

    file_names = ["unit_testset_dt224.geoprob_pipe.gpkg"]
    for file_name in file_names:
        print(f"\nNow running {file_name}")
        app_settings = ApplicationSettings()
        source_filepath = os.path.join(repo_root, "tests", "systeem_testen", "224", file_name)
        filepath = str(tmp_path / file_name)
        copy2(source_filepath, filepath)
        app_settings.workspace_dir = os.path.dirname(filepath)
        app_settings.geopackage_filename = os.path.basename(filepath)
        geoprob_pipe = GeoProbPipe(app_settings)
        geoprob_pipe.export_archive()
