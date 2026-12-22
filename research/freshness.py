import pandas as pd
import exchange_calendars as xcals

def validate_close(close, now):
    """Conservative daily-bar policy: use only prior NY calendar dates."""
    now = pd.Timestamp(now)
    if now.tzinfo is None:
        raise ValueError('Timezone-aware clock required')
    today = pd.Timestamp(now.tz_convert('America/New_York').date())
    cutoff = today - pd.Timedelta(days=1)
    close = close.copy()
    close.index = pd.DatetimeIndex(close.index).tz_localize(None).normalize()
    close = close.loc[close.index <= cutoff].sort_index()
    if close.empty or close.index.has_duplicates:
        raise ValueError('Empty or duplicate daily bars')
    cal = xcals.get_calendar('XNYS', start=min(close.index[0], cutoff-pd.Timedelta(days=14)), end=today+pd.Timedelta(days=7))
    expected = cal.sessions_in_range(close.index[0], cutoff)
    if not close.index.equals(expected):
        raise ValueError('Stale data or missing/unexpected trading sessions')
    if close.isna().any() or not ((close > 0) & (close < float('inf'))).all():
        raise ValueError('Invalid closing price')
    return close
