
class OpenMeteo:

	#Daily Variables that can be querried from Open Meteo
	MAX_TEMP = "temperature_2m_max"
	TOTAL_PRECIP = "precipitation_sum"
	TOTAL_RAIN = "rain_sum"
	TOTAL_SNOW = "snowfall_sum"

	BASE_URL = "https://archive-api.open-meteo.com/v1/era5"

	_requester = None

	def set_requester(requester):
		OpenMeteo._requester = requester


	def send_request(request):
	    assert OpenMeteo._requester is not None, "You must give the OpenMeteo module a requester by calling 'set_requester' (e.g., the 'requests' module) before a query can be made."
	    r = OpenMeteo._requester.get(OpenMeteo.BASE_URL, params=request.params)
	    r.raise_for_status()
	    return request.parse_response(r.json())



	class Request:

		def __init__(self, lat, lon, start_date, end_date, w_vars, tz = "America/Denver"):
			self.params = {
						"latitude": lat,
						"longitude": lon,
						"start_date": start_date,
						"end_date": end_date,
						"daily": ",".join(w_vars),
						"timezone": tz
						}

			self.response = None

		def parse_response(self, json):
			self.response = json
			return self.response

