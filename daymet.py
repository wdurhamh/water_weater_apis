

class Daymet:

	BASE_URL = "https://daymet.ornl.gov/single-pixel/api/data?lat=45.0&lon=-97.0&measuredParams=swe&year=2012,2013,2014,2024"


	_requester = None

	def set_requester(requester):
		Daymet._requester = requester

	def send_request(request):
		assert Daymet._requester is not None, "You must give the Daymet module a requester by calling 'set_requester' (e.g., the 'requests' module) before a query can be made."
		r = Daymet._requester.get(Daymet.BASE_URL, params=request.params)
		r.raise_for_status()
		return request.parse_response(r.text)



	class Request:

		def __init__(self, lat, lon, params, years):
			self.params = {
							"lat": lat,
							"lon": lon,
							"measuredParams":params,
							"year": ",".join(years)
							}
			self.response = None

		def parse_response(self, text):
			self.response = text
			return self.response

	class SWERequestByYear(Request):
		"""
		Note that Daymet only has data through the last complete year. So if you're still in 
		the year 2025, no data from the year 2025 is available.
		"""

		def __init__(self, lat, lon, years):
			super().__init__(lat, lon, "swe", years)

		def parse_response(self, text):
			string_entries = text.split("\n")[6:]
			#this gives us a list of of entries like "year, day, swe"
			self.response = [entry.split(",") for entry in string_entries if len(entry)>1]
			return self.response
