\# Domain Model — AI Health Screening System



\*\*Milestone:\*\* M2 — Domain Foundation  

\*\*Ticket:\*\* BT-102  

\*\*Status:\*\* Planned



\---



\# Overview



The Domain Model defines the core healthcare concepts used throughout the AI Health Screening System.



Its responsibility is to model the application's business entities independently of:



\- Database implementation

\- REST APIs

\- AI inference

\- Frontend

\- Infrastructure



Every future milestone builds upon this layer.



\---



\# Entity Relationship Diagram



```text

Patient

│

├── id

├── full\_name

├── age

├── gender

├── phone\_number

├── email

├── created\_at

└── updated\_at

&#x20;       │

&#x20;       │ 1

&#x20;       │

&#x20;       ▼

ScreeningSession

├── id

├── patient\_id

├── started\_at

├── completed\_at

├── status

├── overall\_score

└── risk\_level

&#x20;       │

&#x20;       ├──────────────────────────────┐

&#x20;       │                              │

&#x20;       ▼                              ▼

PatientResponse                 RiskAssessment

├── id                          ├── id

├── session\_id                  ├── session\_id

├── question\_id                 ├── total\_score

├── answer                      ├── risk\_level

└── score                       └── generated\_at

&#x20;       ▲                              │

&#x20;       │                              │

&#x20;       │                              ▼

ScreeningQuestion              Recommendation

├── id                         ├── id

├── question                   ├── assessment\_id

├── category                   ├── title

├── answer\_type                ├── description

├── weight                     └── priority

├── required

└── order

```



\---



\# Entity Responsibilities



\## Patient



Represents an individual undergoing health screening.



Responsibilities:



\- Identity

\- Demographic information

\- Owns screening sessions



\---



\## Screening Session



Represents one complete screening attempt.



Responsibilities:



\- Links patient to responses

\- Tracks screening lifecycle

\- Stores aggregate score

\- Stores current risk level



\---



\## Screening Question



Represents a single health screening question.



Responsibilities:



\- Question text

\- Category

\- Weight

\- Ordering

\- Required status



Question content is placeholder during M2.



\---



\## Patient Response



Represents a patient's answer to a question.



Responsibilities:



\- Store answer

\- Store deterministic score

\- Link session to question



\---



\## Risk Assessment



Represents the deterministic outcome of a completed screening.



Responsibilities:



\- Total score

\- Risk classification

\- Timestamp



No AI inference occurs during M2.



\---



\## Recommendation



Represents advice generated from the screening result.



Responsibilities:



\- Title

\- Description

\- Priority



Recommendations are static placeholders in this milestone.



\---



\# Risk Classification



Initial deterministic thresholds:



| Score | Risk |

|-------:|------|

| 0–25 | LOW |

| 26–60 | MEDIUM |

| 61+ | HIGH |



These thresholds are engineering placeholders.



Clinical validation will occur later.



The AI engine introduced in BT-104 may augment or replace this logic.



\---



\# Design Decisions



\## Pure Domain Layer



The domain must not depend on:



\- FastAPI

\- SQLAlchemy

\- Pydantic

\- AI providers

\- Database implementation



It represents business concepts only.



\---



\## Strong Typing



Every entity should expose explicit type annotations.



Enums should be used wherever a finite set of values exists.



\---



\## Validation



Each entity is responsible for validating its own construction.



Invalid objects should never exist.



Construction failures should raise meaningful exceptions.



\---



\## Separation of Concerns



Domain entities contain business concepts.



API schemas belong elsewhere.



Database models belong elsewhere.



No serialization logic should exist in the domain layer.



\---



\# Future Extension Points



| Milestone | Extension |

|-----------|-----------|

| BT-103 | Repository layer |

| BT-103 | Database persistence |

| BT-103 | REST API |

| BT-103 | Screening workflow |

| BT-104 | AI decision engine |

| BT-104 | Intelligent recommendations |

| BT-105 | Dashboard |

| BT-106 | Reports |



\---



\# Assumptions



1\. IDs are UUID strings generated outside the domain.

2\. All timestamps are stored in UTC.

3\. Question content is placeholder during M2.

4\. Risk thresholds are temporary engineering values.

5\. AI is intentionally excluded from this milestone.



\---



\# End State



Upon completion of BT-102, the project will possess a complete healthcare domain model consisting of:



\- Patient

\- Screening Session

\- Screening Question

\- Patient Response

\- Risk Assessment

\- Recommendation



This domain layer becomes the foundation for all future application logic while remaining independent of infrastructure concerns.

