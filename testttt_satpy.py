import glob

from satpy import Scene
import numpy as np
from pyresample import AreaDefinition
from osgeo import gdal_array, gdal

avhrr_gac_files = glob.glob("C:/Users/Administrator/Downloads/*GHRR*.*")
# for gac in avhrr_gac_files:
#     print(gac)
#     scn = Scene(filenames=[gac], reader="avhrr_l1b_gaclac")
#     print(scn.available_composite_names())

scn = Scene(filenames=[avhrr_gac_files[0]], reader="avhrr_l1b_gaclac",
            reader_kwargs={"tle_dir": "C:/Users/Administrator/Downloads/",
                           "tle_name": "TLE_%(satname)s.txt"})
scn.load(["solar_zenith_angle"])
sza = scn["solar_zenith_angle"].values
row, col = np.unravel_index(np.nanargmax(sza), sza.shape)
del scn
part1_scn = Scene(filenames=[avhrr_gac_files[0]], reader="avhrr_l1b_gaclac",
            reader_kwargs={"tle_dir": "C:/Users/Administrator/Downloads/",
                           "tle_name": "TLE_%(satname)s.txt",
                           "start_line": 0,
                           "end_line": row + 100})
part1_scn.load(["overview"])

overview_arrays = part1_scn.values()
ds = gdal_array.OpenArray(overview_arrays)

# world_area = AreaDefinition(area_id="latlon", proj_id="latlon", description="world",projection="EPSG:4326",
#                             area_extent=(-180, -90, 180, 90), width=2000, height=1000)
# part1_scn_resample = part1_scn.resample(world_area, resampler="bilinear")
# part1_scn_resample.show("overview")