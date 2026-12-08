import os
from dotenv import load_dotenv

load_dotenv()


DEBUG=os.getenv("DEBUG", "false").lower() in ("1", "true", "yes")
LOGGER_NAME=os.getenv("LOGGER_NAME", "root")
DB="thecurrent.sqlite3"

DB_MYSQL_HOST=os.getenv("DB_MYSQL_HOST")
DB_MYSQL_USER=os.getenv("DB_MYSQL_USER")
DB_MYSQL_PASSWD=os.getenv("DB_MYSQL_PASSWD")
DB_PG_HOST=os.getenv("DB_PG_HOST")
DB_PG_USER=os.getenv("DB_PG_USER")
DB_PG_PASSWD=os.getenv("DB_PG_PASSWD")
DB_NAME="thecurrent"
DB_MYSQL_CONN="mysql://{1}:{2}@{0}/{3}".format(DB_MYSQL_HOST, DB_MYSQL_USER, DB_MYSQL_PASSWD, DB_NAME)
DB_PG_CONN="postgresql+psycopg://{1}:{2}@{0}/{3}".format(DB_PG_HOST, DB_PG_USER, DB_PG_PASSWD, DB_NAME)

CSV_HEADER_ROW = ['id', 'artist', 'title', 'album', 'played_at', 'duration', 'service_id', 'song_id', 'play_id', 
                  'composer', 'conductor', 'orch_ensemble', 'soloist_1', 'soloist_2', 'soloist_3', 'soloist_4',
                  'soloist_5', 'soloist_6', 'record_co', 'record_id', 'addl_text', 'broadcast', 'songs_on_album',
                  'songs_by_artist', 'album_mbid', 'art_url', 'year', 'month', 'day', 'day_of_week','week','hour']
CALENDAR_HEADER_ROW= ['year','month', 'day','hour','day_of_week','day_of_week_int', 'week_of_year']
CALENDAR_CSV="output/calendar/calendar.csv"

      
THECURRENT_HOUR_URL="https://www.thecurrent.org/playlist/the-current/{year}-{month:02d}-{day:02d}/{hour:02d}"
THECURRENT_DAY_URL="https://www.thecurrent.org/playlist/the-current/{year}-{month:02d}-{day:02d}/"
THECURRENT_SCHEDULE_DAY_URL="https://www.thecurrent.org/schedule/the-current/{date.year}-{date.month}-{date.day}"
THECURRENT_DAY_CSV="output/thecurrent/csv/{0}/{1}/{2}.csv"
THECURRENT_YEAR_CSV="output/thecurrent/csv/{0}.csv"
THECURRENT_HOUR_HTML="output/thecurrent/html/by_hour/{year}/{month:02d}/{day:02d}/playlist_{year}{month:02d}{day:02d}{hour:02d}.html"
THECURRENT_DAY_HTML="output/thecurrent/html/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.html"
THECURRENT_SCHEDULE_DAY_HTML="output/thecurrent/schedule/html/by_day/{year}/{month:02d}/{year}{month:02d}{day:02d}.html"
THECURRENT_SCHEDULE_DAY_CSV="output/thecurrent/schedule/csv/{0}/{1}/{2}.csv"
THECURRENT_ARTISTS_CSV="output/thecurrent/artists.csv"
THECURRENT_SCHDEULE_YEAR_CSV="output/thecurrent/schedule/csv/{0}.csv"
THECURRENT_SCHEDULE_CSV_HEADER_ROW =['id', 'show_id', 'host_name', 'show_name', 'start_time', 'end_time']

EVERYNOISE_ARTISTS_GENRES_CSV="output/everynoise/artists_genres.csv"
EVERYNOISE_ARTISTS_GENRES_JSON="output/everynoise/artists_genres.json"
EVERYNOISE_URL="https://everynoise.com/lookup.cgi?who={who}&mode=map"
EVERYNOISE_CSV_HEADER_ROW=['artist', 'genre', 'source']

WIKIPEDIA_ARTISTS_JSON="output/wikipedia/artists_wikipedia.json"
WIKIPEDIA_URL="https://en.wikipedia.org/wiki/{artist}"
WIKIPEDIA_BAND_URL="https://en.wikipedia.org/wiki/{artist}_(band)"
WIKIPEDIA_MUSICIAN_URL="https://en.wikipedia.org/wiki/{artist}_(musician)"
WIKIPEDIA_MUSIC_GROUP_URL="https://en.wikipedia.org/wiki/{artist}_(music_group)"

WIKIPEDIA_URLS ={
    "bio": WIKIPEDIA_URL, 
    "band": WIKIPEDIA_BAND_URL,
    "musician": WIKIPEDIA_MUSICIAN_URL,
    "music group": WIKIPEDIA_MUSIC_GROUP_URL
}

DISCOGS_URL="https://www.discogs.com/search/ac?searchType=artist&q={artist}&type=a_m_r_13"
DISCOGS_ARTISTS_JSON="output/discogs/artists_discogs.json"

CACHE_DIR = os.getenv("CACHE_DIR", "/tmp/thecurrent_cache")

MUSICBRAINZ_ARTISTS_JSON="output/musicbrainz/artists.json"
MUSICBRAINZ_RELEASEGROUPS_JSON="output/musicbrainz/releasegroups.json"
MUSICBRAINZ_RELEASEGROUPS_CSV_HEADER_ROW=['id', 'artist', 'title', 'first_release_date']
MUSICBRAINZ_RELEASEGROUPS_CSV="output/musicbrainz/releasegroups.csv"
MUSICBRAINZ_RECORDINGS_JSON="output/musicbrainz/recordings.json"

SPOTIFY_ARTISTS_JSON="output/spotify/artists.json"

class SPOTIFY(object):
    """Configuration for Spotify artist enrichment pipeline."""
    SERVICE_NAME = "spotify"
    ARTISTS_JSON_BY_DAY = "output/spotify/artists/json/by_day/{year}/{month:02d}/{date}.json"
    ARTISTS_BACKFILL_JSON = "output/spotify/artists/json/backfill/{timestamp}.json"
    RATE_LIMIT_DELAY = 0.1  # seconds between API calls
    BATCH_SIZE = 100  # max artists per run

class KEXP(object):
    DAY_URL="https://api.kexp.org/v2/plays/?limit=1000&airdate_after={date.year}-{date.month:02d}-{date.day:02d}T00:00:00&airdate_before={date.year}-{date.month:02d}-{date.day:02d}T23:59:59"
    DAY_JSON="output/kexp/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/kexp/csv/{0}/{1}/{2}.csv"
    SERVICE_ID=2
    SERVICE_NAME="kexp"
    SERVICE_DISPLAY_NAME="90.3 KEXP"
    LOGO="/assets/logos/kexp.svg"
    CSS_CLASS="button-style"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    PATH="/" + SERVICE_NAME
    TOP_10_PLAYLIST="https://open.spotify.com/playlist/1oatZdfsBNYNuUhnNTXXnn"


class KUTX(object):
    DAY_URL="https://api.composer.nprstations.org/v1/widget/50ef24ebe1c8a1369593d032/day?date={date.year}-{date.month:02d}-{date.day:02d}&format=json"
    DAY_JSON="output/kutx/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/kutx/csv/{0}/{1}/{2}.csv"
    SERVICE_ID=3
    SERVICE_NAME="kutx"
    SERVICE_DISPLAY_NAME="98.9 KUTX"
    LOGO="/assets/logos/kutx.svg"
    CSS_CLASS="button-style"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    PATH="/" + SERVICE_NAME
    TOP_10_PLAYLIST="https://open.spotify.com/playlist/2Rk9whZHSuQ3NgkNYz1mgZ"

class WXPN(object):
    DAY_URL="https://origin.xpn.org/utils/playlist/json/{date.year}-{date.month:02d}-{date.day:02d}.json"
    DAY_JSON="output/wxpn/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/wxpn/csv/{0}/{1}/{2}.csv"
    SERVICE_ID=4
    SERVICE_NAME="wxpn"
    SERVICE_DISPLAY_NAME="88.5 WXPN"
    LOGO="/assets/logos/wxpn.png"
    CSS_CLASS="button-style"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    PATH="/" + SERVICE_NAME
    TOP_10_PLAYLIST="https://open.spotify.com/playlist/3HGci9o2R4x46L5t0YTNGr"

class THECURRENT(object):
    SERVICE_ID=1
    SERVICE_NAME="kcmp"
    SERVICE_DISPLAY_NAME="89.3 The Current"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    LOGO="/assets/logos/kcmp.svg"
    CSS_CLASS="button-style"
    PATH="/" + SERVICE_NAME
    TOP_10_PLAYLIST="https://open.spotify.com/playlist/0oq9XIzdeGLd90DU2rYxuD"

class WFUV(object):
    SERVICE_ID=5
    SERVICE_NAME="wfuv"
    SERVICE_DISPLAY_NAME="90.7 WFUV"
    DAY_JSON="output/wfuv/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    URL="https://wfuv.org/views/ajax?created[min]={date}&created[max]={date}&view_name=on_air_playlist&view_display_id=block_wfuv_on_air_playlist"
    DAY_CSV="output/wfuv/csv/{0}/{1}/{2}.csv"
    LOGO="/assets/logos/wfuv.png"
    CSS_CLASS="button-style-wfuv"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    PATH="/" + SERVICE_NAME
    TOP_10_PLAYLIST="https://open.spotify.com/playlist/1SZMsixhwCY0iAyp4FBYHK"

class KCRW(object):
    SERVICE_ID=6
    SERVICE_NAME="kcrw"
    SERVICE_DISPLAY_NAME="89.9 KCRW"
    DAY_JSON="output/kcrw/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    # 2000 is rejected outright since Aug 2026 (400 "page_size may not exceed 500"),
    # which silently zeroed KCRW's day files. A KCRW day is ~90 plays, so 500 fits.
    DAY_URL="https://tracklist-api.kcrw.com/Simulcast/date/{date.year}/{date.month:02d}/{date.day:02d}?page_size=500"
    DAY_CSV="output/kcrw/csv/{0}/{1}/{2}.csv"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    LOGO="/assets/logos/KCRW_Logo_White.png"
    CSS_CLASS="button-style"
    PATH="/" + SERVICE_NAME
    TOP_10_PLAYLIST="https://open.spotify.com/playlist/35d08JaVDjHG8aZMSQx6FE"

class KUOM(object):
    SERVICE_ID=7
    SERVICE_NAME="kuom"
    SERVICE_DISPLAY_NAME="770AM KUOM"
    DAY_JSON="output/kuom/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_URL="https://radiok.org/playlist-group/{date.year}-{date.month:02d}-{date.day:02d}T{hour:02d}:00:01/{date.year}-{date.month:02d}-{date.day:02d}T{hour:02d}:59?_wrapper_format=drupal_ajax"
    DAY_CSV="output/kuom/csv/{0}/{1}/{2}.csv"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    LOGO="/assets/logos/radiok.svg"
    CSS_CLASS="button-style"
    PATH="/" + SERVICE_NAME
    TOP_10_PLAYLIST="https://open.spotify.com/playlist/3E8BsxdRjfe25XHo51ss2P"

class KKXT(object):
    # v1 (https://kkxt.tunegenie.com/api/v1/...) is retired: the whole S.tunegenie.com
    # host 404s with "you need a software update". The API moved to api.tunegenie.com/v2
    # with the brand in a param and a required apiid. Data available for a rolling ~90 days.
    DAY_URL="https://api.tunegenie.com/v2/brand/nowplaying/"
    DAY_JSON="output/kkxt/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/kkxt/csv/{0}/{1}/{2}.csv"
    SERVICE_ID=8
    SERVICE_NAME="kkxt"
    SERVICE_DISPLAY_NAME="91.7 KKXT"
    LOGO="/assets/logos/kxt.png"
    CSS_CLASS="button-style"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"

class WEHM(object):
    # dead upstream, not here: TuneGenie's last published WEHM track is 2026-10-22 and
    # every window returns []. Kept running as a canary for when they resume.
    DAY_URL="https://api.tunegenie.com/v2/brand/nowplaying/"
    DAY_JSON="output/wehm/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/wehm/csv/{0}/{1}/{2}.csv"
    SERVICE_ID=9
    SERVICE_NAME="wehm"
    SERVICE_DISPLAY_NAME="92.9 & 96.9 WEHM"
    LOGO="/assets/logos/wehm.png"
    CSS_CLASS="button-style"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"

class WNXP(object):
    DAY_URL="https://api.tunegenie.com/v2/brand/nowplaying/"
    DAY_JSON="output/wnxp/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/wnxp/csv/{0}/{1}/{2}.csv"
    SERVICE_ID=10
    SERVICE_NAME="wnxp"
    SERVICE_DISPLAY_NAME="91.1 WNXP"
    LOGO="/assets/logos/wnxp.png"
    CSS_CLASS="button-style"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"

class WYEP(object):
    # NPR Composer still answers, but WYEP stopped writing playlists into it on
    # 2026-06-22 (playlist: null). Its playlist now lives in NPR Cadence, which the
    # station embeds on wyep.org. Verified same station: 51 of the 55 plays in the DB
    # for 2026-06-21 are returned by this channel for that date.
    DAY_URL="https://cadence.nprstations.org/api/cadence/widget/"
    CHANNEL_ID="d969d497-6e65-4dba-9da9-637bb8006c44"
    DAY_JSON="output/wyep/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/wyep/csv/{0}/{1}/{2}.csv"
    SERVICE_ID=11
    SERVICE_NAME="wyep"
    SERVICE_DISPLAY_NAME="91.3 WYEP"
    LOGO="/assets/logos/wyep.png"
    CSS_CLASS="button-style"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"

class WFMU(object):
    SERVICE_ID=12
    SERVICE_NAME="wfmu"
    SERVICE_DISPLAY_NAME="91.1 WFMU"
    DAY_JSON="output/wfmu/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/wfmu/csv/{0}/{1}/{2}.csv"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    LOGO="/assets/logos/wfmu.png"
    CSS_CLASS="button-style"
    PATH="/" + SERVICE_NAME
    TOP_10_PLAYLIST="https://open.spotify.com/playlist/1oatZdfsBNYNuUhnNTXXnn"  # placeholder

class KSBR(object):
    SERVICE_ID=13
    SERVICE_NAME="ksbr"
    SERVICE_DISPLAY_NAME="88.5 KSBR"
    DAY_URL="https://www.thesocalsound.org/on-the-socal-sound/playlist/?date={date.month:02d}%2F{date.day:02d}%2F{date.year}&host=&action_doPlayListSearch=search"
    DAY_JSON="output/ksbr/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/ksbr/csv/{0}/{1}/{2}.csv"
    LOGO="/assets/logos/ksbr.png"
    CSS_CLASS="button-style"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    PATH="/ksbr"
    TOP_10_PLAYLIST=""  # to be determined

class KWSS(object):
    SERVICE_ID=14
    SERVICE_NAME="kwss"
    SERVICE_DISPLAY_NAME="KWSS 93.9 FM"
    DAY_JSON="output/kwss/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/kwss/csv/{0}/{1}/{2}.csv"
    LOGO="/assets/logos/kwss.png"
    CSS_CLASS="button-style"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    PATH="/kwss"
    TOP_10_PLAYLIST=""  # to be determined

class WEXT(object):
    # moved to NPR Cadence for the same reason as WYEP (Composer playlist: null since
    # 2026-08-12). This channel's schedule (Chris Wienk, Dave Michaels, Laura Grant,
    # The Latin Alternative, station_wext_460) matches the old widget 5182cfc4e1c891fe553a5b52.
    # SERVICE_DISPLAY_NAME says 90.1 WEXT, but both feeds are "The Exit 97.7" (Keene NY).
    DAY_URL="https://cadence.nprstations.org/api/cadence/widget/"
    CHANNEL_ID="40a54b80-8f93-418b-8141-44ad19daf42e"
    DAY_JSON="output/wext/json/by_day/{year}/{month:02d}/playlist_{year}{month:02d}{day:02d}.json"
    DAY_CSV="output/wext/csv/{0}/{1}/{2}.csv"
    SERVICE_ID=15
    SERVICE_NAME="wext"
    SERVICE_DISPLAY_NAME="90.1 WEXT"
    LOGO="/assets/logos/wext.png"
    CSS_CLASS="button-style-wfuv"
    TITLE=SERVICE_DISPLAY_NAME + " Trends"
    PATH="/" + SERVICE_NAME
    TOP_10_PLAYLIST=""  # to be determined

SERVICES={
    "kexp": KEXP,
    "kutx": KUTX,
    "wxpn": WXPN,
    "kcmp": THECURRENT,
    "wfuv": WFUV,
    "kcrw": KCRW,
    "kuom": KUOM,
    "kkxt": KKXT,
    "wehm": WEHM,
    "wnxp": WNXP,
    "wyep": WYEP,
    "wfmu": WFMU,
    "ksbr": KSBR,
    "kwss": KWSS,
    "wext": WEXT
}