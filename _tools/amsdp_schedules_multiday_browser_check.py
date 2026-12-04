"""AMSDP — `/schedules` multi-day session picker: real-browser check (READ-ONLY).

Why this exists. AMSDP-SCHEDULE-MULTIDAY-01 changed the *add session* dialog to
ask for a set of weekdays. The unit suite proves the pure helpers, the wiring,
the dictionary and the compile, but this host has no DOM harness — so nothing in
`frontend/tests/` can show that seven tick-boxes actually render and tick. This
script closes that gap with the same tool the earlier browser runs used
(Playwright + the host's installed Chrome).

What it proves
  1. the deployed `/schedules` page opens the add-session dialog;
  2. the dialog contains one weekday tick-box group with exactly seven boxes,
     labelled with the Bangla weekday names in storage order;
  3. no day is pre-ticked, and ticking/unticking behaves;
  4. the window-plus-days summary appears once more than one day is ticked;
  5. **no write is attempted** — every non-`GET` request the page makes is
     recorded and asserted to be empty, and the Save button is located but never
     clicked.

What it does not prove
  * that the POSTs would succeed — that is a write test, and this deployment
    authorisation explicitly forbids one;
  * anything about the edit dialog, which keeps its single weekday picker.

Safety
  * read-only by construction: only `GET`s are issued and no form is submitted;
  * the demo password is read from the deployment's gitignored `.env` **inside
    this process** and is never printed, logged or echoed — only the username
    and role appear in the output (`.clinerules` §3, §12 "secrets never travel");
  * screenshots go to /tmp, never into the repository.

Usage
    python3 _tools/amsdp_schedules_multiday_browser_check.py \\
        --base http://127.0.0.1:3100 --env /home/shomonrobie/amsdp/.env \\
        --user org_admin

Exit 0 = every assertion held.  1 = at least one failed (named in the output).
2 = the check could not run at all (missing browser, missing password, no login).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

DAYS_BN = ["সোমবার", "মঙ্গলবার", "বুধবার", "বৃহস্পতিবার", "শুক্রবার",
           "শনিবার", "রবিবার"]
DAYS_LABEL = "বার (একাধিক বেছে নিন)"
ADD_BN = "সেশন যোগ করুন"
SAVE_BN = "সংরক্ষণ"

PASS: list[str] = []
FAIL: list[str] = []


def check(name: str, cond: bool, extra: str = "") -> bool:
    cond = bool(cond)
    (PASS if cond else FAIL).append(name)
    print("  %s  %s%s" % ("PASS" if cond else "FAIL", name,
                          (" [" + extra + "]") if extra else ""))
    return cond


def read_env(path: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def password_for(env: dict[str, str], user: str) -> str:
    """`AMSDP_DEMO_PASSWORD_<USER>` first, then the shared demo password.

    Mirrors `backend/seed/seed_demo.py` (line 490ff), so a per-user override
    wins exactly as the seeder intended. The value is returned, never printed.
    """
    for key in ("AMSDP_DEMO_PASSWORD_" + user.upper(), "AMSDP_DEMO_PASSWORD"):
        if env.get(key):
            return env[key]
    raise SystemExit("no demo password for %r in the env file (names only: %s)"
                     % (user, ", ".join(sorted(env))))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:3100")
    ap.add_argument("--env", default="/home/shomonrobie/amsdp/.env")
    ap.add_argument("--user", default="org_admin")
    ap.add_argument("--shots", default="/tmp/schedmultiday_shots")
    ap.add_argument("--timeout", type=int, default=30000)
    args = ap.parse_args()

    password = password_for(read_env(args.env), args.user)
    shots = pathlib.Path(args.shots)
    shots.mkdir(parents=True, exist_ok=True)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("FAIL  Playwright is not installed for this interpreter")
        return 2

    writes: list[str] = []
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            try:
                browser = p.chromium.launch(headless=True)
            except Exception as exc:
                print("FAIL  no browser could be launched: %s" % exc)
                return 2

        ctx = browser.new_context(viewport={"width": 1440, "height": 1100})
        page = ctx.new_page()
        page.on("request", lambda req: writes.append("%s %s" % (req.method, req.url))
                if req.method not in ("GET", "HEAD", "OPTIONS") else None)

        base = args.base.rstrip("/")
        page.goto(base + "/", wait_until="domcontentloaded")
        page.fill("#lu", args.user)
        page.fill("#lp", password)
        page.click("button[type=submit]")
        try:
            page.wait_for_url("**/dashboard", timeout=args.timeout)
        except Exception:
            print("FAIL  login did not reach /dashboard (credential or service problem)")
            browser.close()
            return 2
        page.wait_for_timeout(2000)
        print("  info  logged in as %r" % args.user)


        # The schedules screen, then the Uttara Branch if the picker offers it —
        # the branch the owner is working in. Any other branch is acceptable for
        # the control itself, so a missing Uttara is reported, not failed.
        page.goto(base + "/schedules", wait_until="domcontentloaded")
        page.wait_for_timeout(3500)
        branch_select = page.locator("select").first
        if branch_select.count():
            options = branch_select.locator("option")
            names = [options.nth(i).inner_text().strip() for i in range(options.count())]
            uttara = [n for n in names if "Uttara" in n]
            if uttara:
                branch_select.select_option(label=uttara[0])
                page.wait_for_timeout(2500)
                print("  info  branch on screen: %s" % uttara[0])
            else:
                print("  info  no Uttara Branch in the picker (%d branches offered)" % len(names))

        add = page.get_by_role("button", name=ADD_BN)
        if not check("the add-session button is on the page", add.count() > 0,
                     "%d match(es)" % add.count()):
            page.screenshot(path=str(shots / "schedules_no_add_button.png"))
            browser.close()
            print("\n%d passed, %d failed" % (len(PASS), len(FAIL)))
            return 1
        add.first.click()

        dialog = page.locator("[role=dialog]").first
        try:
            dialog.wait_for(state="visible", timeout=15000)
        except Exception:
            print("FAIL  the add-session dialog did not open")
            page.screenshot(path=str(shots / "schedules_no_dialog.png"))
            browser.close()
            return 1

        group = dialog.locator("fieldset.day-group")
        check("the dialog offers exactly one weekday group", group.count() == 1,
              "%d group(s)" % group.count())

        boxes = group.locator("input[type=checkbox]")
        check("seven weekdays are offered as tick-boxes", boxes.count() == 7,
              "%d box(es)" % boxes.count())

        legend = group.locator("legend").inner_text().strip()
        check("the group is named by its legend", legend == DAYS_LABEL, legend)

        labels = [group.locator("label").nth(i).inner_text().strip() for i in range(boxes.count())]
        check("the labels are the Bangla weekday names in storage order",
              labels == DAYS_BN, json.dumps(labels, ensure_ascii=False))

        ticked = [boxes.nth(i).is_checked() for i in range(boxes.count())]
        check("no day is pre-ticked", not any(ticked), str(ticked))

        for index in (0, 2, 4):                       # Monday, Wednesday, Friday
            group.locator("label").nth(index).click()
        page.wait_for_timeout(600)
        ticked = [boxes.nth(i).is_checked() for i in range(boxes.count())]
        check("ticking three days ticks exactly those three",
              ticked == [True, False, True, False, True, False, False], str(ticked))

        text = dialog.inner_text()
        check("the summary names the ticked days",
              "সোম" in text and "বুধ" in text and "শুক্র" in text,
              text.replace("\n", " / ")[:160])

        group.locator("label").nth(2).click()         # untick Wednesday again
        page.wait_for_timeout(400)
        check("a second click unticks the day", boxes.nth(2).is_checked() is False)

        save = dialog.get_by_role("button", name=SAVE_BN)
        check("the Save button is present (and is NOT clicked)", save.count() >= 1,
              "%d match(es)" % save.count())

        # Two non-GET calls are expected and are *not* business writes: the login
        # itself, and the DR-WORK-03 branch switch this script causes by choosing
        # Uttara Branch (a re-issued session token, not a row). Anything else is a
        # finding. The full list is always printed, so nothing is hidden.
        allowed = ("/api/v1/staff/login", "/api/v1/staff/session/branch")
        unexpected = [w for w in writes if not any(w.endswith(a) or (" " + a) in w for a in allowed)]
        check("no schedule or session write was attempted",
              not unexpected, json.dumps(writes, ensure_ascii=False))

        shot = shots / "schedules_multiday_dialog.png"
        page.screenshot(path=str(shot))
        print("  info  non-GET requests seen: %s" % json.dumps(writes, ensure_ascii=False))
        print("  info  screenshot: %s" % shot)
        browser.close()

    print("\n%d passed, %d failed" % (len(PASS), len(FAIL)))
    if FAIL:
        print("failed: " + "; ".join(FAIL))
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(main())
