import config
import json
import luigi
from datetime import datetime
from pipelines import create_id, BaseConvertDayJsonToCsv
from pipelines.wext.json_tasks import SaveDayJsonToLocal


class ConvertDayJsonToCsv(BaseConvertDayJsonToCsv):
    """Parse songs from the JSON for the given day."""
    date = luigi.DateParameter()

    def __init__(self, *args, **kwargs):
        super(ConvertDayJsonToCsv, self).__init__(*args, **kwargs)
        self.config = config.WEXT

    def requires(self):
        """Requires."""
        yield SaveDayJsonToLocal(self.date)

    def get_rows(self, input):
        """Parse NPR Cadence episodes (this station left Composer on 2026-08-12).

        songs[].artist is a list and start.local is ISO with the station's own offset,
        so unlike the old Composer payload - where this file guessed '-06:00' for an
        Eastern-time station - the timestamp is taken as given.
        """
        for e in json.load(input).get("episodes", []):
            for s in (e.get("episode") or {}).get("songs") or []:
                if not s.get("title") or not s.get("artist"):
                    continue
                artist = ", ".join([a for a in s["artist"] if a])
                played_at = datetime.fromisoformat(s["start"]["local"])
                iso_year, iso_week, iso_weekday = played_at.isocalendar()
                yield [
                    create_id(played_at, artist, s["title"], config.WEXT.SERVICE_ID),
                    artist,
                    s["title"],
                    s.get("album") or '',
                    played_at.isoformat(),
                    s.get("duration") or '',  # Duration, milliseconds
                    config.WEXT.SERVICE_ID,  # Service ID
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
                    played_at.strftime("%m"),
                    played_at.strftime("%d"),
                    played_at.strftime("%A"),
                    iso_week,
                    played_at.strftime("%H")
                ]
