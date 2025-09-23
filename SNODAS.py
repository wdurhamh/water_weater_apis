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


	#Product keys
	PK_SWE = "1034"
	PK_RUNOFF = "1044"

	#vertical intigration codes
	_vics = {
				PK_RUNOFF: 	"bS__",
				PK_SWE: 		"tS__"
			}

	#time integration codes
	_tics = {
				PK_RUNOFF: 	"T0024",
				PK_SWE:		"T0001"
			}

	#time interval
	_ti = {
				PK_RUNOFF: 	"D",
				PK_SWE:		"H"
			}
	#offset code
	_osc = {
				PK_RUNOFF: 	"P000",
				PK_SWE:		"P001"
			}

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
		is_cached = SNODAS.prep_for_download(request)
		if not is_cached:
			url = SNODAS.construct_url(request)
			#send the request		
			r = SNODAS._requester.get(url, stream=True)
			#if the response is not a 200 response (400, 500), raise an Exception
			r.raise_for_status()

			#now we have the data back. Let's save it so we can work with it

			#first, make sure the target directory exists, and if not, create it
			file_names = SNODAS.unpack_tar(r, request)
		else:
			print("using cached data")
			cache_dir = f"{SNODAS._extract_dir}/{request.year}/{request.month}/{request.day}"	
			file_names = [f for f in os.listdir(cache_dir) if os.path.isfile(os.path.join(cache_dir, f))]
		return request.parse_response(file_names)
		


	def unpack_tar(response, request):
		extract_dir = f"{SNODAS._extract_dir}/{request.year}/{request.month}/{request.day}"
		file_like = io.BytesIO(response.content)
		with tarfile.open(fileobj = file_like, mode = 'r') as tar:
			tar.extractall(path=extract_dir)
			members = tar.getnames()

		return members

	def prep_for_download(request):
		cached = False
		if not os.path.exists(SNODAS._extract_dir):
			print(f"Creating download directory at {SNODAS._extract_dir}")
			os.makedirs(SNODAS._extract_dir)

		if not os.path.exists(f"{SNODAS._extract_dir}/{request.year}"):
			os.makedirs(f"{SNODAS._extract_dir}/{request.year}")

		if not os.path.exists(f"{SNODAS._extract_dir}/{request.year}/{request.month}"):
			os.makedirs(f"{SNODAS._extract_dir}/{request.year}/{request.month}")

		if not os.path.exists(f"{SNODAS._extract_dir}/{request.year}/{request.month}/{request.day}"):
			os.makedirs(f"{SNODAS._extract_dir}/{request.year}/{request.month}/{request.day}")
		else:
			cached = True
		return cached


	def construct_url(request):
		mask_string = "masked" if request.masked else "unmasked"
		year_string = str(request.year) 
		month_string = SNODAS._month_keys[request.month]
		filename = f"SNODAS_{year_string}{month_string[:2]}{request.day:02d}"
		return f"{SNODAS.BASE_URL}/{mask_string}/{request.year}/{month_string}/{filename}.tar"


	class Request:

		def __init__(self, year, month, day, product_keys, masked = True):
			self.year = year
			self.month = month
			self.day = day
			self.masked = masked
			self.product_keys = product_keys

			self.response = None#not yet set

			#see documentation on expected number of rows/columns
			self.n_rows = 3351 if self.masked else 4096
			self.n_cols = 6935 if self.masked else 8192

		def parse_response(self, file_names):
			#for now, just pull the SWE data, this may need to be broken out into a separate subclass latter

			found = {pkey :False for pkey in self.product_keys}
			self.response = {pkey: None for pkey in self.product_keys}

			file_names = self._build_file_names()

			for pkey, file_name in zip(self.product_keys, file_names):
				data = self._extract_from_gz(file_name)
				self.response[pkey] = data.reshape((self.n_rows, self.n_cols))

			#we might be able to speed this up by manually constructing the file name
			# based on documentation, but the documentation is a little unclear on some 
			# aspects, so for now, implementing as dobule for loop
			# for file_name in file_names:
			# 	for pkey in self.product_keys:
			# 		if (not found[pkey]) and (pkey in file_name) and (".gz" in file_name):

			# 			""" FINISH HANDLING THE POSSIBILITY THAT WE'VE ALREDY UNZIPPED"""
			# 			file_name = file_name[:-7]#cut off .dat.gz or .txt.gz
			# 			data = self._extract_from_gz(file_name)
			# 			self.response[pkey] = data.reshape((self.n_rows, self.n_cols))
			# 			found[pkey] = True

			return self.response

		def _build_file_names(self):
			file_names = []
			rr = "us" if self.masked else "zz"
			mmm = "ssm"#simple snow model. It appears this is used for all

			#ff - indicates whether the product is an input to or an output from
			# the model. with v0 -> input and v1 -> output
			#this may need to be dynamically set if we want to support all types
			ff = "v1"
			S = ""#see documentation

			for key in self.product_keys:
				vvvv = SNODAS._vics[key]
				Ttttt = SNODAS._tics[key]
				hh = "05" #it appears this could technically be something else....
				I = SNODAS._ti[key]
				P00Z = SNODAS._osc[key]
				file_names.append(f"{rr}_{mmm}{ff}{key}{S}{vvvv}{Ttttt}TTNATS{self.year}{self.month:02d}{self.day:02d}{hh}{I}{P00Z}")
			return file_names

		def _extract_from_gz(self, file_name):
			extract_dir = f"{SNODAS._extract_dir}/{self.year}/{self.month}/{self.day}"

			if not os.path.isfile(os.path.join(extract_dir, f"{file_name}.dat")):
				with gzip.open(f"{extract_dir}/{file_name}.dat.gz") as f_in:
					with open(f"{extract_dir}/{file_name}.dat", 'wb') as f_out:
						f_out.write(f_in.read())

			#would be nice to do this without numpy to avoid an extra dependency
			return np.fromfile(f"{extract_dir}/{file_name}.dat", dtype='>i2')#DATA IS 16-bit BIG ENDIAN
			


