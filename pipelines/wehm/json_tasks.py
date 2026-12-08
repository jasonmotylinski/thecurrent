import config
import requests
from datetime import datetime, timedelta, timezone
from pipelines import BaseSaveDayJsonToLocal


class SaveDayJsonToLocal(BaseSaveDayJsonToLocal):
    def __init__(self, *args, **kwargs):
        super(SaveDayJsonToLocal, self).__init__(*args, **kwargs)
        self.config = config.WEHM

    def get_json(self):
        """TuneGenie v2 nowplaying for one station-day.

        v1 (https://wehm.tunegenie.com/api/v1/brand/nowplaying/) is gone - the whole
        S.tunegenie.com host now answers "you need a software update". v2 needs an
        explicit apiid (without it: 403) and puts the brand in a param.

        The window is expressed in UTC with an hour of slack at each end, because these
        stations change offset with DST and the old hardcoded '-05:00' silently dropped
        an hour of plays for half the year. ConvertDayJsonToCsv filters the slack out.
        v2 keeps only ~90 days, and a date outside that window returns [] instead of an
        error - so raise on empty rather than write a day of nothing.
        """
        start = datetime(self.date.year, self.date.month, self.date.day, 4, 0, tzinfo=timezone.utc)
        r = requests.get(
            self.config.DAY_URL,
            params={
                "apiid": "m2g_bar",
                "b": self.config.SERVICE_NAME,
                "since": start.strftime("%Y-%m-%dT%H:%M:%S+00:00"),
                "until": (start + timedelta(hours=25)).strftime("%Y-%m-%dT%H:%M:%S+00:00"),
            },
            timeout=60,
        )
        r.raise_for_status()
        rows = r.json()
        if not rows:
            raise ValueError("TuneGenie returned no plays for {0} on {1}".format(self.config.SERVICE_NAME, self.date))
        return rows
