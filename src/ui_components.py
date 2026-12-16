import pandas as pd
import requests


def fetch_github_traffic(token: str, owner: str, repo_list: list[str]) -> pd.DataFrame:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }
    rows = []

    for repo in repo_list:
        repo = repo.strip()
        if not repo:
            continue

        info_res = requests.get(f"https://github.com{owner}/{repo}", headers=headers, timeout=10)
        if info_res.status_code != 200:
            continue
        visibility = "Private" if info_res.json().get("private") else "Public"

        views_res = requests.get(f"https://github.com{owner}/{repo}/traffic/views", headers=headers, timeout=10)
        clones_res = requests.get(f"https://github.com{owner}/{repo}/traffic/clones", headers=headers, timeout=10)

        views_map = {
            v["timestamp"][:10]: (v["count"], v["uniques"])
            for v in views_res.json().get("views", [])
        } if views_res.status_code == 200 else {}

        clones_map = {
            c["timestamp"][:10]: (c["count"], c["uniques"])
            for c in clones_res.json().get("clones", [])
        } if clones_res.status_code == 200 else {}

        all_dates = sorted(set(views_map.keys()) | set(clones_map.keys()))
        for dt in all_dates:
            t_views, u_views = views_map.get(dt, (0, 0))
            t_clones, u_clones = clones_map.get(dt, (0, 0))
            est_other = max(0, u_views - 1) if u_views > 0 else 0

            rows.append({
                "Date": dt,
                "Repository": repo,
                "Visibility": visibility,
                "Total Views": t_views,
                "Unique Visitors": u_views,
                "Est. Other Visitors": est_other,
                "Total Clones": t_clones,
                "Unique Cloners": u_clones,
            })

    return pd.DataFrame(rows)
