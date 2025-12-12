# nfl_app.py — NFL Next Gen Receiving Player Dashboard (2025-focused)
# - All stats (targets, rec, yards, TD, cushion, separation, catch %, YAC, etc.)
#   from nfl_data_py.import_ngs_data("receiving")
# - Player names, teams, positions, HEADSHOTS from nfl_data_py.import_rosters()
# - Team logos via ESPN logo URLs

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import nfl_data_py as nfl


# =============== PAGE CONFIG =============== #

st.set_page_config(
    page_title="NFL Next Gen Receiving Dashboard",
    layout="wide"
)

st.title("NFL Next Gen Stats – Receiving Player Dashboard")

st.caption(
    "Data from "
    "[NFL Next Gen Stats](https://nextgenstats.nfl.com/stats/receiving) "
    "via nfl_data_py (avg cushion, separation, catch %, YAC, targets, receptions, "
    "yards, TD, etc.), with 2025 rosters used for names, teams, and headshots."
)


# =============== TEAM LOGO MAP =============== #

TEAM_LOGOS = {
    "ARI": "https://a.espncdn.com/i/teamlogos/nfl/500/ari.png",
    "ATL": "https://a.espncdn.com/i/teamlogos/nfl/500/atl.png",
    "BAL": "https://a.espncdn.com/i/teamlogos/nfl/500/bal.png",
    "BUF": "https://a.espncdn.com/i/teamlogos/nfl/500/buf.png",
    "CAR": "https://a.espncdn.com/i/teamlogos/nfl/500/car.png",
    "CHI": "https://a.espncdn.com/i/teamlogos/nfl/500/chi.png",
    "CIN": "https://a.espncdn.com/i/teamlogos/nfl/500/cin.png",
    "CLE": "https://a.espncdn.com/i/teamlogos/nfl/500/cle.png",
    "DAL": "https://a.espncdn.com/i/teamlogos/nfl/500/dal.png",
    "DEN": "https://a.espncdn.com/i/teamlogos/nfl/500/den.png",
    "DET": "https://a.espncdn.com/i/teamlogos/nfl/500/det.png",
    "GB":  "https://a.espncdn.com/i/teamlogos/nfl/500/gb.png",
    "HOU": "https://a.espncdn.com/i/teamlogos/nfl/500/hou.png",
    "IND": "https://a.espncdn.com/i/teamlogos/nfl/500/ind.png",
    "JAX": "https://a.espncdn.com/i/teamlogos/nfl/500/jax.png",
    "KC":  "https://a.espncdn.com/i/teamlogos/nfl/500/kc.png",
    "LAC": "https://a.espncdn.com/i/teamlogos/nfl/500/lac.png",
    "LAR": "https://a.espncdn.com/i/teamlogos/nfl/500/lar.png",
    "LV":  "https://a.espncdn.com/i/teamlogos/nfl/500/lv.png",
    "MIA": "https://a.espncdn.com/i/teamlogos/nfl/500/mia.png",
    "MIN": "https://a.espncdn.com/i/teamlogos/nfl/500/min.png",
    "NE":  "https://a.espncdn.com/i/teamlogos/nfl/500/ne.png",
    "NO":  "https://a.espncdn.com/i/teamlogos/nfl/500/no.png",
    "NYG": "https://a.espncdn.com/i/teamlogos/nfl/500/nyg.png",
    "NYJ": "https://a.espncdn.com/i/teamlogos/nfl/500/nyj.png",
    "PHI": "https://a.espncdn.com/i/teamlogos/nfl/500/phi.png",
    "PIT": "https://a.espncdn.com/i/teamlogos/nfl/500/pit.png",
    "SEA": "https://a.espncdn.com/i/teamlogos/nfl/500/sea.png",
    "SF":  "https://a.espncdn.com/i/teamlogos/nfl/500/sf.png",
    "TB":  "https://a.espncdn.com/i/teamlogos/nfl/500/tb.png",
    "TEN": "https://a.espncdn.com/i/teamlogos/nfl/500/ten.png",
    "WSH": "https://a.espncdn.com/i/teamlogos/nfl/500/wsh.png",
}


# =============== HELPERS =============== #

def find_col(df: pd.DataFrame, candidates):
    """Return first column in df that matches any candidate (case-insensitive)."""
    for c in candidates:
        c_lower = c.lower()
        if c_lower in df.columns:
            return c_lower
    return None


def safe_value(row, col, decimals=2):
    if col is None or col not in row.index:
        return "N/A"
    val = row[col]
    if pd.isna(val):
        return "N/A"
    if isinstance(val, (int, float)):
        return f"{val:.{decimals}f}"
    return str(val)


def build_comparison_chart(player_row, league_df, metric_cols, labels):
    player_vals = []
    league_vals = []
    final_labels = []

    for metric, label in zip(metric_cols, labels):
        if metric is None or metric not in league_df.columns:
            continue
        league_mean = league_df[metric].mean()
        if pd.isna(league_mean):
            continue
        val = player_row[metric]
        if pd.isna(val):
            continue

        final_labels.append(label)
        player_vals.append(float(val))
        league_vals.append(float(league_mean))

    if not final_labels:
        return None

    fig = go.Figure()
    fig.add_bar(x=final_labels, y=player_vals, name="Player")
    fig.add_bar(x=final_labels, y=league_vals, name="League Avg", opacity=0.6)
    fig.update_layout(
        barmode="group",
        xaxis_title="Metric",
        yaxis_title="Value",
        legend_title="",
        height=400,
        margin=dict(l=20, r=20, t=40, b=40),
    )
    return fig


# =============== DATA LOADERS =============== #

@st.cache_data(show_spinner=True)
def load_receiving_with_roster(season: int) -> pd.DataFrame:
    """
    Load Next Gen receiving data and merge with same-season roster
    to get display names, teams, positions, and headshot URLs.
    """
    # 1) Next Gen receiving metrics
    rec_df = nfl.import_ngs_data("receiving", [season])

    # 2) Roster (same season) for names / team / position / headshot
    try:
        ros = nfl.import_rosters([season])
        keep_cols = [
            c
            for c in [
                "player_id",
                "gsis_id",
                "full_name",
                "position",
                "team",
                "headshot_url",
            ]
            if c in ros.columns
        ]
        ros = ros[keep_cols]

        join_left = join_right = None
        if "player_id" in rec_df.columns and "player_id" in ros.columns:
            join_left, join_right = "player_id", "player_id"
        elif "player_id" in rec_df.columns and "gsis_id" in ros.columns:
            join_left, join_right = "player_id", "gsis_id"
        elif "gsis_id" in rec_df.columns and "gsis_id" in ros.columns:
            join_left, join_right = "gsis_id", "gsis_id"

        if join_left is not None:
            rec_df = rec_df.merge(
                ros,
                left_on=join_left,
                right_on=join_right,
                how="left",
                suffixes=("", "_roster"),
            )
    except Exception:
        pass

    # DISPLAY NAME
    if "full_name" in rec_df.columns:
        rec_df["display_name"] = rec_df["full_name"]
    elif "player_display_name" in rec_df.columns:
        rec_df["display_name"] = rec_df["player_display_name"]
    elif "player_name" in rec_df.columns:
        rec_df["display_name"] = rec_df["player_name"]
    elif "receiver" in rec_df.columns:
        rec_df["display_name"] = rec_df["receiver"]
    else:
        rec_df["display_name"] = "Unknown Player"

    # TEAM
    if "team" not in rec_df.columns:
        for cand in ["recent_team", "team_abbr", "posteam"]:
            if cand in rec_df.columns:
                rec_df.rename(columns={cand: "team"}, inplace=True)
                break

    # POSITION
    if "position" not in rec_df.columns:
        for cand in ["position_group", "pos"]:
            if cand in rec_df.columns:
                rec_df.rename(columns={cand: "position"}, inplace=True)
                break

    # lower-case column names for easy matching
    rec_df.columns = [c.lower() for c in rec_df.columns]

    return rec_df


# =============== SIDEBAR + FILTERING =============== #

st.sidebar.header("Filters")

# You can still allow other seasons, but 2025 is first in the list
season = st.sidebar.selectbox(
    "Season",
    options=[2025, 2024, 2023, 2022, 2021],
    index=0,
)

df = load_receiving_with_roster(season)

# Identify stat columns (all lower-case now)
targets_col = find_col(df, ["targets", "tar", "tgts"])
rec_col = find_col(df, ["receptions", "rec"])
yards_col = find_col(df, ["receiving_yards", "rec_yards", "yards", "yds"])
td_col = find_col(df, ["receiving_tds", "rec_tds", "td", "tds"])

catch_pct_col = find_col(df, ["catch_percentage", "catch_pct", "ctch_pct"])
cush_col = find_col(df, ["avg_cushion", "average_cushion", "cush"])
sep_col = find_col(df, ["avg_separation", "average_separation", "sep"])
yac_col = find_col(df, ["yac/r", "avg_yac", "yac_per_reception", "yac"])

team_col = "team" if "team" in df.columns else None
pos_col = "position" if "position" in df.columns else None
headshot_col = "headshot_url" if "headshot_url" in df.columns else None

# Minimum targets filter
if targets_col is not None:
    max_tgts = int(df[targets_col].max() or 0)
else:
    max_tgts = 0

min_targets = st.sidebar.slider(
    "Minimum targets",
    min_value=0,
    max_value=max(0, max_tgts),
    value=min(30, max_tgts) if max_tgts > 0 else 0,
)

filtered = df.copy()
if targets_col is not None and max_tgts > 0:
    filtered = filtered[filtered[targets_col] >= min_targets]

# Position filter (WR/TE default)
if pos_col is not None:
    positions = sorted(filtered[pos_col].dropna().unique().tolist())
    default_pos = [p for p in positions if p in ["WR", "TE"]] or positions
    pos_selected = st.sidebar.multiselect(
        "Positions",
        options=positions,
        default=default_pos,
    )
    if pos_selected:
        filtered = filtered[filtered[pos_col].isin(pos_selected)]

# Team filter
if team_col is not None:
    teams = sorted(filtered[team_col].dropna().unique().tolist())
    teams_with_all = ["All teams"] + teams
    team_selected = st.sidebar.selectbox("Team", teams_with_all, index=0)
    if team_selected != "All teams":
        filtered = filtered[filtered[team_col] == team_selected]

# Player dropdown
player_names = sorted(filtered["display_name"].dropna().unique().tolist())

if not player_names:
    st.error("No players match your filters. Try lowering min targets or removing filters.")
    st.stop()

player_name = st.sidebar.selectbox("Player", player_names, index=0)
player_df = filtered[filtered["display_name"] == player_name]
player_row = player_df.iloc[0]


# =============== MAIN LAYOUT =============== #

left, right = st.columns([1.3, 1.7])

with left:
    # Logo + headshot row
    team_abbr = str(player_row[team_col]) if team_col else None
    logo_url = TEAM_LOGOS.get(team_abbr)

    logo_col, head_col = st.columns([1, 1.2])

    with logo_col:
        if logo_url:
            st.image(logo_url, width=90)

    with head_col:
        if headshot_col and isinstance(player_row.get(headshot_col), str):
            if player_row[headshot_col]:
                st.image(player_row[headshot_col], width=150)

    st.subheader(player_name)

    info_lines = []
    if team_col is not None:
        info_lines.append(f"**Team:** {team_abbr}")
    if pos_col is not None:
        info_lines.append(f"**Position:** {player_row[pos_col]}")
    st.markdown("<br>".join(info_lines), unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Basic Receiving Line")

    cols_basic = st.columns(4)
    with cols_basic[0]:
        st.metric("Targets", safe_value(player_row, targets_col, 0))
    with cols_basic[1]:
        st.metric("Receptions", safe_value(player_row, rec_col, 0))
    with cols_basic[2]:
        st.metric("Yards", safe_value(player_row, yards_col, 0))
    with cols_basic[3]:
        st.metric("TD", safe_value(player_row, td_col, 0))

    st.markdown("### Efficiency")

    cols_eff = st.columns(3)
    with cols_eff[0]:
        st.metric("Catch %", safe_value(player_row, catch_pct_col, 1))
    with cols_eff[1]:
        st.metric("Avg Cushion", safe_value(player_row, cush_col, 2))
    with cols_eff[2]:
        st.metric("Avg Separation", safe_value(player_row, sep_col, 2))

    st.markdown("### YAC Profile")
    st.metric("YAC / Rec", safe_value(player_row, yac_col, 2))

    with st.expander("See raw columns for this player (debug)", expanded=False):
        st.write(player_row.to_frame())


with right:
    st.subheader("Player vs League Average")

    metric_cols = [catch_pct_col, cush_col, sep_col, yac_col]
    metric_labels = ["Catch %", "Avg Cushion", "Avg Separation", "YAC / Rec"]

    chart = build_comparison_chart(player_row, filtered, metric_cols, metric_labels)

    if chart is not None:
        st.plotly_chart(chart, use_container_width=True)
    else:
        st.info("Not enough numeric metrics to build comparison chart for this player.")

    st.markdown("---")
    st.subheader(f"Leaderboard – {season} Receiving (filtered)")

    leaderboard_cols = ["display_name"]
    if team_col:
        leaderboard_cols.append(team_col)
    if pos_col:
        leaderboard_cols.append(pos_col)
    for c in [targets_col, rec_col, yards_col, td_col, catch_pct_col]:
        if c and c not in leaderboard_cols:
            leaderboard_cols.append(c)

    leaderboard_cols = [c for c in leaderboard_cols if c in filtered.columns]

    leaderboard = (
        filtered[leaderboard_cols]
        .sort_values(by=[yards_col or rec_col or targets_col], ascending=False)
        .reset_index(drop=True)
        .rename(
            columns={
                "display_name": "Player",
                team_col or "team": "Team",
                pos_col or "position": "Pos",
                targets_col or "": "Targets",
                rec_col or "": "Rec",
                yards_col or "": "Yds",
                td_col or "": "TD",
                catch_pct_col or "": "Catch%",
            }
        )
    )

    st.dataframe(
        leaderboard,
        use_container_width=True,
        height=400,
    )
