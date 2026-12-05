import glob

from satpy import Scene
import numpy as np
from pyresample import AreaDefinition
from osgeo import gdal_array, gdal, osr

gdal.UseExceptions()

gdal.SetConfigOption(
    "GDAL_GEOLOC_INVERSE_METHOD", "BACKMAP"
)

gdal.SetConfigOption(
    "GDAL_GEOLOC_USE_MAX_ACCURACY", "YES"
)
gdal.SetConfigOption(
    "CHECK_WITH_INVERT_PROJ", "YES"
)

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
