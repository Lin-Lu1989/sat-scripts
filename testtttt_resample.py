import glob

from satpy import Scene
import numpy as np
from pyresample import AreaDefinition
from osgeo import gdal_array, gdal, osr

avhrr_gac_files = glob.glob("C:/Users/Administrator/Downloads/*GHRR*.*")
for gac in avhrr_gac_files:
    print(gac)

    scn = Scene(filenames=[gac], reader="avhrr_l1b_gaclac",
                reader_kwargs={"tle_dir": "C:/Users/Administrator/Downloads/",
                               "tle_name": "TLE_%(satname)s.txt"})
    scn.load(["solar_zenith_angle"])
    sza = scn["solar_zenith_angle"].values
    row, col = np.unravel_index(np.nanargmax(sza), sza.shape)
    overlap = 100

    # world_area = AreaDefinition(area_id="cn_disk", proj_id="ortho", description="cn disk",
    #                             projection="+proj=ortho +lon_0=105 +datum=WGS84 +ellps=WGS84 +units=m +no_defs",
    #                             area_extent=(-8000000, -8000000, 8000000, 8000000), width=4000, height=4000)
    world_area = AreaDefinition(area_id="cn_disk", proj_id="ortho", description="cn disk",
                                projection="EPSG:4326",
                                area_extent=(-180, -90, 180, 90), width=10000, height=5000)

    parts = 1

    for part in range(1, parts + 1):
        start_line = (part - 1) * (row // parts)
        end_line = part * (row // parts)

        if part % 2 == 1:
            end_line += overlap
        else:
            start_line -= overlap

        part_scn = Scene(filenames=[gac], reader="avhrr_l1b_gaclac",
                         reader_kwargs={"tle_dir": "C:/Users/Administrator/Downloads/",
                                        "tle_name": "TLE_%(satname)s.txt",
                                        "start_line": start_line,
                                        "end_line": end_line
                                        })
        part_scn.load(["overview_day"])
        part_scn_resample = part_scn.resample(world_area, resampler="gdal", method=gdal.GRA_NearestNeighbour)
        part_scn_resample.save_dataset("overview_day",
                                       filename=f"{part_scn["overview_day"].attrs["platform_name"]}_part{part}_overview_day_{part_scn["overview_day"].start_time.strftime("%y%m%d_%H%M%S")}_{part_scn["overview_day"].end_time.strftime("%y%m%d_%H%M%S")}.tif",
                                       fill_value=0)

#     scn = Scene(filenames=[gac], reader="avhrr_l1b_gaclac")
#     print(scn.available_composite_names())

