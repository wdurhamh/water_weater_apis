"""
Currently, this class only supports look-up of
USGS stream gauages within a given bounding box.

However, all of USGS is migrating to the OGC api, and
eventually, we will want to move other end points over here as well.
"""


class USGSOGC:

	BASE_URL = "https://api.waterdata.usgs.gov/ogcapi/v0/"

	_requester = None

	def set_requester(requester):
		USGSOGC._requester = requester

	def send_request(request):

		assert USGSOGC._requester is not None, "You must give the USGSOGC module a requester by calling 'set_requester' (e.g., the 'requests' module) before a query can be made."

		response = USGSOGC._requester.get(USGSOGC.BASE_URL+request.SUB_URL, params = request.params)
		response.raise_for_status()
	
		return request.parse_response(response.json())


# https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items?f=json&bbox=-112.0,40.0,-111.0,41.0

	"""
	Class representing a request to look up all gauges within
	a geographical bounding box
	"""
	class GaugeSearchRequest:
		"""
		For details on the api, see here
		https://api.waterdata.usgs.gov/ogcapi/v0/openapi?f=html#/monitoring-locations
		"""
		SUB_URL = "collections/monitoring-locations/items"

		def __init__(self, min_lon:float, min_lat:float, max_lon:float, max_lat:float):
			self.params = {
				"f": "json",
				"bbox" : f"{min_lon:.5f},{min_lat:.5f},{max_lon:.5f},{max_lat:.5f}",
				"limit": 100# I will eventually need to support pagination
			}

			self.response = None

		def parse_response(self, json):
			self.response = json
			return self.response
