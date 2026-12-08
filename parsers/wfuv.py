import bs4 as bs
import json
from datetime import datetime, timezone, timedelta
from parsers import BaseParser


class WfuvParser(BaseParser):

    # WFUV rebuilt the on-air-playlist view twice around Aug-Oct 2026: the table moved
    # to a different position in the views/ajax command list (so the old hardcoded
    # index 3 stopped matching) and the time/artist columns were renamed
    # created -> air_time, field-artist -> artist. Local files before 2026-10-26 carry
    # the old markup, later files the new one, so both are accepted here.
    _TIME_COLS = ("views-field-air-time", "views-field-created")
    _ARTIST_COLS = ("views-field-artist", "views-field-field-artist")

    def _cell(self, tr, names):
        for name in names:
            td = tr.select_one("td.{0}".format(name))
            if td is not None:
                return td.text.strip()
        raise ValueError("WFUV row has no {0} column: {1}".format(names[0], tr))

    def get_songs(self, reader, date):
        """Pull the plays out of WFUV's Drupal views/ajax response.

        Raises instead of yielding nothing, so a markup change shows up as a failed
        task rather than a silently empty day (which is how 3.5 months went missing).
        """
        tbody = None
        for cmd in json.load(reader):
            data = cmd.get("data")
            if isinstance(data, str) and "<tbody" in data and "views-field-title" in data:
                tbody = bs.BeautifulSoup(data, "html.parser").select_one("tbody")
                break
        if tbody is None:
            raise ValueError("WFUV playlist table not found in views/ajax response")

        for tr in tbody.select("tr"):
            dte = self._cell(tr, self._TIME_COLS)
            song = tr.select_one("td.views-field-title").text.strip()
            artist = self._cell(tr, self._ARTIST_COLS)
            d = datetime.strptime(dte, "%m/%d, %I:%M%p")
            # a December 31 row queried in January belongs to the year before
            year=int(date.strftime("%Y"))
            if d.month > date.month + 6:
                year -= 1
            played_at=d.replace(year=year, tzinfo = timezone(offset=timedelta(hours=-5)))
            yield {"song": song, "artist": artist, "played_at": played_at}
