"""
Code for accessing USGS stream stats
"""

class USGSStreamStats:

	BASE_URL = f"https://test.streamstats.usgs.gov/streamstatsservices/watershed.geojson?rcode=UT&xlocation=-111.382638888889&ylocation=40.0762777777778&crs=4326&includeparameters=false&includeflowtypes=false&includefeatures=true&simplify=true"

	_requester = None

	def set_requester(requester):
		USGSStreamStats._requester = requester

	def send_request(request):
		assert USGSStreamStats._requester is not None, "You must give the USGSStreamStats module a requester by calling 'set_requester' (e.g., the 'requests' module) before a query can be made."
		r = USGSStreamStats._requester.get(USGSStreamStats.BASE_URL, params=request.params)
		r.raise_for_status()
		return request.parse_response(r.json())



	class Request:

		def __init__(self, state_code, lat, lon, include_params, include_flow_types, include_features, simplify):
			self.params = {
							"rcode":state_code,
							"xlocation":lon,
							"ylocation":lat,
							"crs":4326,
							"includeparameters":False,
							"includeflowtypes":False,
							"includefeatures":True,
							"simplify":True
						}
			self.response = None

		def parse_response(self, json):
			return json

	class WatershedBoundaryRequest(Request):

		def __init__(self, state_code, lat, lon):
			super().__init__(state_code, lat, lon, False, False, True, True)


		def parse_response(self, json):
			self.response = json['featurecollection'][1]["feature"]["features"][0]["geometry"]["coordinates"][0]
			return self.response