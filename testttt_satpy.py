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

data = part1_scn["overview"].values
swath = part1_scn["overview"].attrs["area"]
lon, lat = swath.get_lonlats()
lon = np.asarray(lon, dtype=np.float64)
lat = np.asarray(lat, dtype=np.float64)

if data.ndim == 2:
    data = data[np.newaxis, ...]
if data.ndim != 3 or data.shape[1:] != lon.shape \
            or lon.shape != lat.shape:
        raise ValueError("Invalid data or geolocation shape")
n_bands = data.shape[0]
arr = np.concatenate(
        (data, lon[None, ...], lat[None, ...]),
        axis=0,
    )

srs = osr.SpatialReference()
srs.ImportFromEPSG(4326)

src = gdal_array.OpenArray(arr)
src.SetMetadata({"SRS": srs.ExportToWkt(),
                "X_BAND": str(n_bands + 1),
                "Y_BAND": str(n_bands + 2),
                "PIXEL_OFFSET": "0",
                "LINE_OFFSET": "0",
                "PIXEL_STEP": "1",
                "LINE_STEP": "1",
                "GEOREFERENCING_CONVENTION": "PIXEL_CENTER", }, "GEOLOCATION")

dst = gdal.Warp(
        "",
        src,
        format="MEM",
        geoloc=True,
        srcBands=list(range(1, src.RasterCount - 1)),
        srcAlpha=False,
        dstSRS="EPSG:4326",
        outputBounds=[-180, -90, 180, 90],
        width=2000,
        height=1000,
        targetAlignedPixels=False,
        resampleAlg=gdal.GRA_Lanczos,
        srcNodata=float("nan"),
        dstNodata=float("nan"),
        workingType=gdal.GDT_Float64,
        outputType=gdal.GDT_Float64,
        errorThreshold=0,
        copyMetadata=False,
        transformerOptions=["GEOLOC_USE_TEMP_DATASETS=NO",
                            "GEOLOC_BACKMAP_OVERSAMPLE_FACTOR=2.0",
                            "ALLOW_BALLPARK=NO",
                            "ONLY_BEST=YES",],
        warpOptions=["SRC_COORD_PRECISION=0",
                     "SAMPLE_GRID=YES",
                     "SAMPLE_STEPS=ALL",
                     "SOURCE_EXTRA=8",
                     "UNIFIED_SRC_NODATA=PARTIAL",
                     "OPTIMIZE_SIZE=FALSE",],
        warpMemoryLimit=1024,)
result = dst.ReadAsArray()
print(result.shape)
print(np.nanmax(result[0]))
out = gdal.Translate(
    "overview.tif",
    dst,
    format="GTiff",
    outputType=gdal.GDT_Byte,
    scaleParams=[[0, 110, 0, 255]],
    exponents=[1.0],
    noData=0,
    creationOptions=[
        "COMPRESS=DEFLATE",
        "PREDICTOR=2",
        "ZLEVEL=6",
    ],
)



# world_area = AreaDefinition(area_id="latlon", proj_id="latlon", description="world",projection="EPSG:4326",
#                             area_extent=(-180, -90, 180, 90), width=2000, height=1000)
# part1_scn_resample = part1_scn.resample(world_area, resampler="bilinear")
# part1_scn_resample.show("overview")