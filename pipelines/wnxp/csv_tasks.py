import config
import json
import luigi
from datetime import datetime
from pipelines import create_id, BaseConvertDayJsonToCsv
from pipelines.wnxp.json_tasks import SaveDayJsonToLocal


class ConvertDayJsonToCsv(BaseConvertDayJsonToCsv):
    """Parse the articles from the JSON for the given day."""
    date = luigi.DateParameter()

    def __init__(self, *args, **kwargs):
        super(ConvertDayJsonToCsv, self).__init__(*args, **kwargs)
        self.config = config.WNXP

    def requires(self):
        """Requires."""
        yield SaveDayJsonToLocal(self.date)

    def get_rows(self, input):
        """TuneGenie v2 returns a plain list; v1 wrapped it in {"response": [...]}.

        Rows carry the station's own UTC offset in played_at, so keep only the ones
        that fall on the day being processed (the request window is padded for DST).
        Album is not in the payload - it costs a second request per song - and v2 has
        no duration at all.
        """
        for s in json.load(input):
            played_at_dt = datetime.fromisoformat(s["played_at"])
            if played_at_dt.date() != self.date:
                continue
            iso_year, iso_week, iso_weekday = played_at_dt.isocalendar()
            yield [create_id(s["played_at"], s["artist"], s["song"], config.WNXP.SERVICE_ID),
                    s["artist"],
                    s["song"],
                    '',  # album
                    s["played_at"],
                    '',  # Duration
                    config.WNXP.SERVICE_ID,  # Service ID
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    iso_year,
                    played_at_dt.strftime("%m"),
                    played_at_dt.strftime("%d"),
                    played_at_dt.strftime("%A"),
                    iso_week,
                    played_at_dt.strftime("%H")]
