# Event Readiness Desk

A small tool for a customer success person at a company that sells badge printers and check-in software to event organisers. The job, as I understand it, is to make sure every event is set up and tested days before the doors open, to answer the phone when something breaks, and to send the renewal quote early enough. This tool puts those three jobs into one weekly plan.

Everything in `data/` is made up (four fictional organisers and a handful of events).

    python -m erd.report data/portfolio.json 2026-12-21
    python -m pytest

## What it does

- **Badge list check** (`erd/badges.py`). Before anything is printed it looks for blank names, missing or duplicate check-in codes, names too long for the template, and odd characters. Findings come as block, fix or note, because a flat list of 40 warnings is the thing people stop reading.
- **Printer check** (`erd/printers.py`). Roll width against badge width, firmware, a passed test print, a spare, and whether the number of printers can handle the first rush at the door.
- **Event readiness** (`erd/readiness.py`). Each event gets a setup deadline of five working days before doors and a red, amber or green status. It also gives the share of events that are on track, to compare with a 90 percent target.
- **Support desk** (`erd/desk.py`). A complaint like "printer says offline again" is matched to a known fix with steps. Anything unknown comes back with a list of what to collect before calling a developer. Escalations where the customer has heard nothing for more than two days, and tickets with no owner, are listed so nothing gets left behind.
- **Customer records** (`erd/crm.py`). A small CRM style log: who we spoke to and when, the next action we promised, and who is overdue. It also lists customers that have gone quiet with nothing planned, and returns the person we last spoke to so support does not write to the wrong contact.
- **Renewals and growth** (`erd/renewals.py`). Renewal quotes should go out more than 30 days before the contract ends. It lists the late and nearly late ones, first events that still need a feedback meeting within 7 days, and plain reasons to call a customer (a queue at the door, more events than last year, a question about lead retrieval).

## What worked and what didn't

I count deadlines in working days, not calendar days, because a setup deadline that lands on a weekend is not a real deadline. There is a test for it.

The printer check looks at the first part of the doors being open, when most people arrive, and not at the total number of attendees, so one printer is not called fine for 400 people. There is also a spare printer rule.

I chose a red, amber or green status with a list of open steps and not one readiness score, because a number like 72 does not tell anyone what to do on Monday morning.

One of my own tests was wrong. It expected the Nordlys renewal to be "late", but by the dates in the data it was only "soon". I fixed the test and added a separate Aurora Summits contract that really is late, so both cases are covered.

What it does not do: it never talks to a real printer or ticketing system, it is all files. The width a name takes on a badge is an estimate from the font size, so the test print step is still needed. The runbook matches keywords, so an unusual phrasing falls through to "collect these things and escalate". The thresholds (5 days, 2 days quiet, 30 days for quotes, 240 badges per printer per hour) are my guesses and are constants at the top of each file so they are easy to change.

## Layout

    erd/badges.py     attendee list checks
    erd/printers.py   printer fleet checks
    erd/readiness.py  event status
    erd/desk.py       triage and quiet escalations
    erd/crm.py        contact log and promised follow-ups
    erd/renewals.py   quotes, growth signals, feedback meetings
    erd/report.py     the weekly plan
    data/             made up portfolio and the runbook
    tests/            22 tests
