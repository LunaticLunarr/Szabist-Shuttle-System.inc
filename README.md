# SZABIST Shuttle Manager — CSCL 1108 Group 8
Syed Okasha · Zain Rustama · Syed Razi · Taha Khan

University Transport & Shuttle Route Manager: 8 routes, 52 stops and 9 vans.

| Brief requirement | Where |
| --- | --- |
| Landing page, Detailed Stop Timings, Pass Request (HTML5, CSS3, Bootstrap) | `index.html`, `timing.html`, `pass-request.html`, `site/css/style.css` |
| MySQL tables Buses, Routes, Student_Passes (+ Stops, Drivers) with PK & FK | `database/creation.sql`, `database/data.sql` |
| Complete database in one file: tables, sample data and queries | `database/szabist_shuttle.sql` |
| COUNT() + GROUP BY passenger counts | `database/report-query.sql`, portal option 5 |
| Python portal: SELECT, INSERT, UPDATE, DELETE | `python/portal.py` |
| Office options: add, show and remove routes, stops, buses and drivers | `python/portal.py`, options 7 to 12 |
| Matplotlib bar chart: students per route | `python/route-chart.py`, dataset `database/data.sql` |
| MS Word report with automatic contents, ERD and screenshots | `report/Project_Report.docx` |

## Run it
1. In MySQL Workbench, open and run `database/szabist_shuttle.sql`. It is `creation.sql`, `data.sql` and the queries together.
   If you already have an older `szabist_shuttle` database, first run `DROP DATABASE szabist_shuttle;` (this deletes its data).
2. In the VS Code terminal:
```
python -m pip install mysql-connector-python matplotlib
python python/portal.py
python python/route-chart.py
```
The portal and the chart ask for your MySQL password. It shows on the screen while you type.

Website: open `index.html`, or publish with GitHub Pages (Settings → Pages → Branch `main`, folder `/ (root)`).
The pass form does not save to MySQL; passes are saved in the portal.
A new route or stop added in the portal does not show on the website; the HTML pages must be edited too.

Stop names are real Karachi landmarks taken from IBA and Habib University's published bus routes.
The times, buses, drivers and students are sample data.
