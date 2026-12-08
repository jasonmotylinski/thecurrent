import config
import requests
from pipelines import BaseSaveDayJsonToLocal


class SaveDayJsonToLocal(BaseSaveDayJsonToLocal):
    def __init__(self, *args, **kwargs):
        super(SaveDayJsonToLocal, self).__init__(*args, **kwargs)
        self.config = config.WEXT

    def get_json(self):
        """One day of NPR Cadence episodes.

        No auth, no cookie. includeSongs is what makes a dated query actually carry
        tracks, and an empty episode list means the feed broke again - raise rather
        than write a day of nothing, which is how four months went unnoticed.
        """
        day = self.date.strftime("%Y-%m-%d")
        r = requests.post(
            self.config.DAY_URL,
            headers={"Accept": "application/json"},
            timeout=60,
            json={
                "channelId": self.config.CHANNEL_ID,
                "startDate": day,
                "endDate": day,
                "from": 0,
                "size": 1000,
                "includeProgramDetails": True,
                "includeSongs": True,
            },
        )
        r.raise_for_status()
        payload = r.json()
        if not payload.get("episodes"):
            raise ValueError("Cadence returned no episodes for {0} on {1}".format(self.config.SERVICE_NAME, day))
        return payload
