# Internal API surface

This server-rendered application uses secured internal routes rather than a public API.

| Route | Purpose |
|---|---|
| `GET /dashboard` | Command overview |
| `GET /operations/<entity>` | Filterable command ledger |
| `GET,POST /operations/<entity>/new` | Create an operational record |
| `GET,POST /operations/<entity>/<id>/edit` | Update an operational record |
| `POST /operations/<entity>/<id>/delete` | Retire a record (CSRF protected) |
| `GET /operations/report/daily` | Download PDF situation report |

Allowed entities: incidents, resources, teams, shelters, victims, vehicles, hospitals, notices. All routes require a role permission.
