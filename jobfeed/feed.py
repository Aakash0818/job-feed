"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re


CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    if city is None:
        return ""
    c = " ".join(str(city).strip().split()).casefold()
    return CITY_ALIASES.get(c, " ".join(str(city).strip().split()).title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove duplicate posts, ignoring case and city aliases."""
    seen, out = set(), []
    for j in jobs:
        company = str(j.get("company", "")).strip().casefold()
        title = str(j.get("title", "")).strip().casefold()
        city = normalize_city(j.get("city", "")).casefold()
        k = (company, title, city)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def sort_newest(jobs):
    return sorted(jobs, key=lambda j: str(j.get("posted_on", "")), reverse=True)


def fresher_feed(jobs):
    cleaned = [dict(j, city=normalize_city(j.get("city", "")))
               for j in dedupe(jobs) if is_fresher(j)]
    return sort_newest(cleaned)


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role; optionally limit to fresher-friendly posts."""
    results = jobs
    if fresher_only:
        results = fresher_feed(results)
    else:
        results = [dict(j, city=normalize_city(j.get("city", "")))
                   for j in dedupe(results)]

    if city:
        wanted = normalize_city(city).casefold()
        results = [j for j in results if normalize_city(j.get("city", "")).casefold() == wanted]

    if role_contains:
        needle = str(role_contains).strip().casefold()
        if needle:
            results = [j for j in results
                       if needle in str(j.get("title", "")).casefold()]

    return sort_newest(results)
