import io
import os
import tarfile
import gzip
import numpy as np

"""
See https://nsidc.org/sites/default/files/g02158-v001-userguide_2_1.pdf
and https://nsidc.org/data/g02158/versions/1
"""

class SNODAS:

	BASE_URL = f"https://noaadata.apps.nsidc.org/NOAA/G02158"

	_extract_dir = "./SNODAS"

	_requester = None

	_month_keys = {
					1:"01_Jan",
					2:"02_Feb",
					3:"03_Mar",
					4:"04_Apr",
					5:"05_May",
					6:"06_Jun",
					7:"07_Jul",
					8:"08_Aug",
					9:"09_Sep",
					10:"10_Oct",
					11:"11_Nov",
					12:"12_Dec",
				}

	def set_requester(requester):
		SNODAS._requester = requester

	def send_request(request):
		assert SNODAS._requester is not None, "You must give the SNODAS module a requester by calling 'set_requester' (e.g., the 'requests' module) before a query can be made."

		#construct the URL from the request
		url = SNODAS.construct_url(request)
		#send the request		
		r = SNODAS._requester.get(url, stream=True)
		#if the response is not a 200 response (400, 500), raise an Exception
		r.raise_for_status()

		#now we have the data back. Let's save it so we can work with it

		#first, make sure the target directory exists, and if not, create it
		SNODAS.prep_for_download()
		file_names = SNODAS.unpack_tar(r)
		return request.parse_response(file_names)
		


	def unpack_tar(response):
		file_like = io.BytesIO(response.content)
		with tarfile.open(fileobj = file_like, mode = 'r') as tar:
			extract_dir = SNODAS._extract_dir
			tar.extractall(path=extract_dir)
			members = tar.getnames()

		return members

	def prep_for_download():
		if not os.path.exists(SNODAS._extract_dir):
			os.makedirs(SNODAS._extract_dir)

	def construct_url(request):
		mask_string = "masked" if request.masked else "unmasked"
		year_string = str(request.year) 
		month_string = SNODAS._month_keys[request.month]
		filename = f"SNODAS_{year_string}{month_string[:2]}{request.day:02d}"
		return f"{SNODAS.BASE_URL}/{mask_string}/{request.year}/{month_string}/{filename}.tar"


	class Request:

		def __init__(self, year, month, day, masked = True):
			self.year = year
			self.month = month
			self.day = day
			self.masked = masked

			self.response = None#not yet set

		def parse_response(self, file_names):
			#for now, just pull the SWE data, this may need to be broken out into a separate subclass latter

			SWE_product_key = "1034"
			swe_file_name = ""
			for file_name in file_names:
				if SWE_product_key in file_name:
					swe_file_name = file_name[:-7]#cut off .dat.gz or .txt.gz
					break

			with gzip.open(f"{SNODAS._extract_dir}/{swe_file_name}.dat.gz") as f_in:
				with open(f"{SNODAS._extract_dir}/{swe_file_name}.dat", 'wb') as f_out:
					f_out.write(f_in.read())

			#would be nice to this without numpy to avoid an extra dependency
			data = np.fromfile(f"{SNODAS._extract_dir}/{swe_file_name}.dat", dtype='>i2')#DATA IS 16-bit BIG ENDIAN

			#see documentation on expected number of rows/columns
			n_rows = 3351 if self.masked else 4096
			n_cols = 6935 if self.masked else 8192

			self.response = data.reshape((n_rows, n_cols))

			return self.response

			


