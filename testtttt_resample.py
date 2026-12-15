import glob
import math
from pathlib import Path

from satpy import Scene
import numpy as np
from pyresample import AreaDefinition
from osgeo import gdal_array, gdal, osr


avhrr_gac_files = glob.glob("C:/Users/Administrator/Downloads/*GHRR*.*")
for gac in avhrr_gac_files:
    print(gac)

    path_gac = Path(gac)
    filename = path_gac.stem

    scn = Scene(filenames=[gac], reader="avhrr_l1b_gaclac",
                reader_kwargs={"tle_dir": "C:/Users/Administrator/Downloads/",
                               "tle_name": "TLE_%(satname)s.txt"})
    scn.load(["solar_zenith_angle"])
    sza = scn["solar_zenith_angle"].values
    row, col = np.unravel_index(np.nanargmax(sza), sza.shape)
    # row, col = sza.shape
    #
    # part_height = 500
    # overlap = 80
    # step = part_height - overlap
    # parts = max(1, math.ceil((row - part_height) / step) + 1)
    # print(parts)

    # world_area = AreaDefinition(area_id="cn_disk", proj_id="ortho", description="cn disk",
    #                             projection="+proj=ortho +lon_0=105 +datum=WGS84 +ellps=WGS84 +units=m +no_defs",
    #                             area_extent=(-8000000, -8000000, 8000000, 8000000), width=4000, height=4000)
    world_area = AreaDefinition(area_id="cn_disk", proj_id="ortho", description="cn disk",
                                projection="EPSG:4326",
                                area_extent=(-180, -90, 180, 90), width=10000, height=5000)

    overlap = 100
    for part in range(1, 3):
        if part == 1:
            start_line = None
            end_line = row + overlap
        else:
            start_line = row - overlap
            end_line = None
        # start_line = (part - 1) * step
        # end_line = min(start_line + part_height, row)
        print(start_line, end_line)

        part_scn = Scene(filenames=[gac], reader="avhrr_l1b_gaclac",
                         reader_kwargs={"tle_dir": "C:/Users/Administrator/Downloads/",
                                        "tle_name": "TLE_%(satname)s.txt",
                                        "start_line": start_line,
                                        "end_line": end_line
                                        })
        product_name = "overview_day"
        part_scn.load([product_name])
        part_scn_resample = part_scn.resample(world_area, resampler="gdal", method=gdal.GRA_NearestNeighbour)
        part_scn_resample.save_dataset(product_name,
                                       filename=f"{part_scn[product_name].attrs["platform_name"]}_{filename}_part{part}_{product_name}_{part_scn[product_name].start_time.strftime("%y%m%d_%H%M%S")}_{part_scn[product_name].end_time.strftime("%y%m%d_%H%M%S")}.tif",
                                       fill_value=0)

#     scn = Scene(filenames=[gac], reader="avhrr_l1b_gaclac")
#     print(scn.available_composite_names())

