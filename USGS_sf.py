"""
Simple USGS Streamflow API
"""
class USGSStreamFlows:

	#####################
	#The modenized api is still under development.
	# As of 9/23/2025, daily historical values can be found
	# https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items?f=json&properties=time,value,unit_of_measure&datetime=2025-09-01%2F2025-09-12&monitoring_location_id=USGS-10149400&parameter_code=00060
	# (note that %2F in the string above is the URL-encoded translation of "/"")
	# Details on the new api are found here: https://api.waterdata.usgs.gov/ogcapi/v0/openapi?f=html#/daily/getDailyFeatures
	#
	#However, instantaneous values, including the latest readings, are not yet available
	# and details on the migration are found here: https://api.waterdata.usgs.gov/docs/ogcapi/migration/?utm_source=chatgpt.com
	
	#####################
	BASE_URL = "https://waterservices.usgs.gov/nwis/"
	######

	IV_ENDPOINT = "iv/"#endpoint for instantaneous values
	DV_ENDPOINT = "dv/"#endpoint for daily values
	CFS_CODE = "00060"
	JSON = "json"

	_requester = None


	def set_requester(requester):
		USGSStreamFlows._requester = requester

	def send_request(usgs_request):
		"""
		send_request
		=============
		Send a complete request to the USGS end point

		Params
		======
		 - usgs_request: wrapper around dictionary of query keys and parameters to appear in the request

		Returns
		=======
		 - records: the requested data
		 - superset of recrods, containing metadata about the station, data, etc....
		"""
		assert USGSStreamFlows._requester is not None, "You must give the USGSStreamFlows module a requester by calling 'set_requester' (e.g., the 'requests' module) before a query can be made."

		end_pt = USGSStreamFlows.IV_ENDPOINT if usgs_request.instantaneous else USGSStreamFlows.DV_ENDPOINT
		response = USGSStreamFlows._requester.get(USGSStreamFlows.BASE_URL+end_pt, params = usgs_request.params)
		response.raise_for_status()
	
		return usgs_request.parse_response(response.json())



	class Request:

		def __init__(self, site_id, instantaneous = False):
			self.params = {"sites": site_id}
			self.params["parameterCd"] = USGSStreamFlows.CFS_CODE
			self.params["format"]= USGSStreamFlows.JSON
			self.instantaneous = instantaneous

			self.response = None

		def with_dates(self, start_date, end_date):
			self.params["startDT"] = start_date
			self.params["endDT"] = end_date

		def parse_response(self, json):
			self.full_response = json
			try:
				self.response = json["value"]["timeSeries"][0]["values"][0]["value"]
			except (KeyError, IndexError):
				raise RuntimeError("Could not parse streamflow data.")
		
			return self.response


