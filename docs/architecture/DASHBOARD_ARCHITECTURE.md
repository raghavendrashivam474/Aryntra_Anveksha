\# Dashboard Architecture — BT-105



\*\*Project:\*\* Aryntra Anveksha  

\*\*Milestone:\*\* M5 — Health Dashboard \& Analytics  

\*\*Ticket:\*\* BT-105  

\*\*Status:\*\* Planned



\---



\# Overview



The dashboard architecture introduces an analytics layer that consumes

existing screening data and presents meaningful insights through a

read-only interface.



This milestone does \*\*not\*\* modify the existing domain model,

repository layer, database schema, AI engine, or screening workflow.



Its responsibility is to transform existing data into metrics,

statistics, trends, and chart-ready payloads for frontend

visualization.



\---



\# Layer Architecture



```text

REST API (backend/api/dashboard.py)

&#x20;       │

&#x20;       ▼

DashboardService (backend/analytics/dashboard.py)

&#x20;       │

&#x20;       ├── metrics.py

&#x20;       ├── statistics.py

&#x20;       ├── trends.py

&#x20;       ├── charts.py

&#x20;       └── export.py

&#x20;       │

&#x20;       ▼

Dashboard DTOs (backend/analytics/dto.py)

&#x20;       │

&#x20;       ▼

Repository Layer

&#x20;       │

&#x20;       ▼

SQLite Database

```



\---



\# Module Responsibilities



| Module | Responsibility |

|--------|----------------|

| `dashboard.py` | Coordinates dashboard generation and assembles the final response. |

| `metrics.py` | Computes KPIs such as totals, averages, completion rates, and AI usage. |

| `statistics.py` | Generates categorical distributions including risk, gender, age, and recommendation statistics. |

| `trends.py` | Produces daily time-series analytics for dashboard visualizations. |

| `charts.py` | Converts computed analytics into frontend-friendly chart payloads. |

| `export.py` | Builds structured export models for future CSV, Excel, and PDF generation. |

| `dto.py` | Defines immutable dashboard data transfer objects. |



\---



\# Data Flow



```text

Repositories

&#x20;     │

&#x20;     ▼

DashboardService.get\_dashboard()



&#x20;     ├── compute\_patient\_metrics()

&#x20;     ├── compute\_screening\_metrics()

&#x20;     ├── compute\_risk\_metrics()

&#x20;     ├── compute\_ai\_metrics()

&#x20;     ├── compute\_recommendation\_metrics()

&#x20;     ├── compute\_statistics()

&#x20;     ├── compute\_trends()

&#x20;     └── build\_chart\_data()



&#x20;     │

&#x20;     ▼

DashboardData DTO



&#x20;     │

&#x20;     ▼

REST API



&#x20;     │

&#x20;     ▼

JSON Response

```



\---



\# Dashboard Sections



The completed dashboard exposes the following sections.



\## KPI Summary



\- Total Patients

\- Total Screenings

\- Completed Screenings

\- Average Screening Score

\- Average AI Confidence

\- Average Completion Time

\- Average Responses per Screening

\- Average Recommendations Generated



\---



\## Statistical Insights



\- Risk Distribution

\- Gender Distribution

\- Age Distribution

\- Completion Rate

\- Question Category Distribution

\- Recommendation Frequency

\- AI Usage Percentage



\---



\## Trend Analytics



\- Daily Screenings

\- New Patients

\- Average Risk Trend

\- Average Score Trend

\- AI Usage Trend



\---



\## Chart Payloads



| Chart | Type |

|--------|------|

| Risk Distribution | Pie |

| Gender Distribution | Pie |

| Age Distribution | Bar |

| Daily Screenings | Line |

| Average Score Trend | Line |

| Recommendation Frequency | Bar |

| AI Usage Trend | Line |



The backend returns structured chart data only.

Chart rendering remains the responsibility of the frontend.



\---



\# REST API



| Method | Endpoint | Description |

|---------|----------|-------------|

| GET | `/dashboard/summary` | Returns dashboard KPI summary. |

| GET | `/dashboard/statistics` | Returns statistical distributions. |

| GET | `/dashboard/trends` | Returns trend analytics. |

| GET | `/dashboard/charts` | Returns chart-ready payloads. |

| GET | `/dashboard/export` | Returns structured export models. |



\---



\# Engineering Principles



\- Dashboard is a read-only analytics layer.

\- Repository layer is the single source of data access.

\- SQLAlchemy models are never accessed directly by the dashboard.

\- Business logic remains inside existing services.

\- Analytics functions are deterministic and side-effect free.

\- Dashboard DTOs are immutable dataclasses.

\- Backend provides data only; rendering belongs to the frontend.



\---



\# Future Extension Points



| Future Feature | Planned Extension |

|----------------|-------------------|

| Weekly Trends | Add configurable trend granularity. |

| Monthly Trends | Aggregate analytics by month. |

| CSV Export | Export dashboard datasets as CSV. |

| Excel Export | Generate Excel workbooks. |

| PDF Reports | Produce printable health reports. |

| Dashboard Caching | Cache computed analytics for improved performance. |

| Live Analytics | Introduce scheduled analytics refresh. |



\---



\# End Result



Upon completion of BT-105, Aryntra Anveksha will provide a comprehensive

analytics dashboard capable of presenting health screening insights,

population statistics, AI utilisation metrics, screening trends, and

chart-ready datasets without introducing changes to the existing

business workflow.



The dashboard serves as a visualization layer built entirely on top of

the established domain, repository, service, and AI infrastructure.

